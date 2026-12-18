"""Reproduce Part A answers + board insights from raw Kirana10 CSVs.
Usage: python3 src/analysis.py --input data/raw --out outputs
Clean = exact duplicates removed, QA accounts + S000 removed, Pune P01-P03
amounts from 2026-09-15 IST converted paise->rupees, IST months, delivered only
unless stated. Margin per problem statement cost model.
"""
import argparse, json, os
import numpy as np, pandas as pd

def ist(s): return pd.to_datetime(s, utc=True).dt.tz_convert('Asia/Kolkata').dt.tz_localize(None)

def load(inp):
    o=pd.read_csv(f'{inp}/orders.csv',low_memory=False); c=pd.read_csv(f'{inp}/customers.csv')
    r=pd.read_csv(f'{inp}/refunds.csv'); st=pd.read_csv(f'{inp}/stores.csv')
    m=pd.read_csv(f'{inp}/marketing_spend.csv'); a=pd.read_csv(f'{inp}/app_sessions_daily.csv')
    o['ist']=ist(o.order_ts_utc); o['month']=o.ist.dt.to_period('M').astype(str)
    raw=o.copy()
    # dashboard-equivalent: paise corrected but nothing else removed
    paise=o.store_id.isin(['P01','P02','P03'])&(o.ist>='2026-09-15')
    for col in ['gmv','discount','delivery_fee']:
        o.loc[paise,col]=o.loc[paise,col]/100.0
    dash=o.groupby('month').agg(orders=('order_id','count'),gmv=('gmv','sum')).reset_index()
    o=o.drop_duplicates().copy()
    o=o[~o.customer_id.str.startswith('QA')&(o.store_id!='S000')].copy()
    ref=r.groupby('order_id').amount_inr.sum().rename('refund_amount')
    o=o.merge(ref,on='order_id',how='left'); o['refund_amount']=o.refund_amount.fillna(0)
    o=o.merge(st[['store_id','city']],on='store_id',how='left')
    o['net_revenue']=o.gmv-o.discount+o.delivery_fee
    o['late']=o.delivered_minutes>o.promised_minutes+5
    d=o[o.status=='delivered'].copy()
    d['cm']=d.net_revenue-0.76*d.gmv-(32+1.5*d.delivered_minutes)-6-np.where(d.payment_method.str.upper().isin(['UPI','CARD']),0.018*d.net_revenue,0)-d.refund_amount
    c['signup_ist']=ist(c.signup_ts_utc)
    return raw,dash,o,d,c,r,st,m,a

def repeat(d,c,start,end):
    first=d.sort_values('ist').groupby('customer_id').first().reset_index()
    signup=c.set_index('customer_id').signup_ist
    first['signup']=first.customer_id.map(signup)
    cohort=first[(first.signup>='2026-04-01')&(first.ist>=start)&(first.ist<end)].copy()
    # next delivered order time
    dd=d.sort_values(['customer_id','ist']); dd['next_ist']=dd.groupby('customer_id').ist.shift(-1)
    nxt=dd.drop_duplicates('customer_id').set_index('customer_id').next_ist
    cohort['next']=cohort.customer_id.map(nxt)
    cohort['repeat30']=(cohort.next-cohort.ist)<=pd.Timedelta(hours=720)
    return cohort

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input',default='data/raw'); ap.add_argument('--out',default='outputs'); args=ap.parse_args()
    raw,dash,o,d,c,r,st,m,a=load(args.input); os.makedirs(args.out,exist_ok=True)
    A={}
    A['A1']=int(len(d[(d.ist>='2026-04-01')&(d.ist<'2026-12-01')]))
    A['A2']=round(float(d[d.month=='2026-10'].net_revenue.sum()))
    A['A3']={mm:round(float(d[d.month==mm].cm.mean()),2) for mm in ['2026-09','2026-11']}
    coh=repeat(d,c,'2026-07-01','2026-08-01'); A['A4']={'cohort':int(len(coh)),'pct':round(100*coh.repeat30.mean(),2)}
    coh5=repeat(d,c,'2026-04-01','2026-09-01')
    A['A5']={'late_pct':round(100*coh5[coh5.late].repeat30.mean(),2),'ontime_pct':round(100*coh5[~coh5.late].repeat30.mean(),2),
             'late_n':int(coh5.late.sum()),'ontime_n':int((~coh5.late).sum())}
    nov=d[d.month=='2026-11'].groupby('store_id').agg(n=('order_id','count'),late=('late','mean')).sort_values('late',ascending=False)
    store=nov.index[0]; sd=d[d.store_id==store].copy(); sd['monday']=(sd.ist.dt.normalize()-pd.to_timedelta(sd.ist.dt.weekday,unit='D'))
    wk=sd.groupby('monday').agg(n=('order_id','count'),late=('late','mean')).reset_index()
    first_week=wk[wk.late>0.25].monday.min()
    A['A6']={'store':store,'nov_late_pct':round(100*float(nov.iloc[0].late),2),'first_week_monday':str(first_week.date())}
    # A7 fraud ring: riders with extreme item_missing refunds; accounts with >=2 such refunds from them
    j=r.merge(o[['order_id','customer_id','rider_id','store_id']],on='order_id',how='left')
    im=j[j.reason=='item_missing'].groupby('rider_id').agg(n=('refund_id','count'),amt=('amount_inr','sum')).sort_values('n',ascending=False)
    riders=sorted(im[im.n>300].index.tolist())
    g=j[j.rider_id.isin(riders)&(j.reason=='item_missing')]
    counts=g.groupby('customer_id').size(); accounts=counts[counts>=2].index
    A['A7']={'riders':riders,'accounts':int(len(accounts)),'refunded_total':round(float(j[j.customer_id.isin(accounts)].amount_inr.sum()))}
    # A8 app conversion Sep-Nov, Simpson check
    aa=a[(a.date_ist>='2026-09-01')&(a.date_ist<='2026-11-30')].copy(); aa['app_version']=aa.app_version.astype(str)
    tot=aa.groupby('app_version').agg(s=('sessions','sum'),o=('orders_placed','sum')); tot['conv']=100*tot.o/tot.s
    city=aa.groupby(['city','app_version']).agg(s=('sessions','sum'),o=('orders_placed','sum')).reset_index(); city['conv']=100*city.o/city.s
    piv=city.pivot(index='city',columns='app_version',values='conv'); sess=city[city.app_version=='5.0'].set_index('city').s
    diff=float(((piv['5.0']-piv['4.9'])*sess).sum()/sess.sum())
    A['A8']={'v49_pct':round(float(tot.loc['4.9','conv']),3),'v50_pct':round(float(tot.loc['5.0','conv']),3),
             'within_city_diff_pp':round(diff,3),'verdict':'better' if diff>0 else 'worse',
             'city_conv':{k:{kk:round(float(vv),3) for kk,vv in v.items()} for k,v in piv.to_dict('index').items()},
             'sessions':{k:int(v) for k,v in tot.s.items()}}
    # A9 FEST50 existing customers
    fest=d[d.coupon_code=='FEST50']; existing=set(d[d.ist<'2026-10-01'].customer_id)
    ex=fest[fest.customer_id.isin(existing)]; cust=set(ex.customer_id)
    augsep=d[d.customer_id.isin(cust)&d.month.isin(['2026-08','2026-09'])]
    octnov=d[d.customer_id.isin(cust)&d.month.isin(['2026-10','2026-11'])]
    A['A9']={'pct_existing':round(100*len(ex)/len(fest),2),'avg_gmv_aug_sep':round(float(augsep.gmv.mean()),2),
             'avg_gmv_oct_nov':round(float(octnov.gmv.mean()),2),'fest_orders':int(len(fest)),'existing_customers':int(len(cust))}
    # A10 CAC Oct
    spend=m[(m.date_ist>='2026-10-01')&(m.date_ist<='2026-10-31')].groupby('channel').spend_inr.sum()
    sign=c[(c.signup_ist>='2026-10-01')&(c.signup_ist<'2026-11-01')&(~c.customer_id.str.startswith('QA'))].groupby('acquisition_channel').size()
    cac={ch:round(float(spend[ch]/sign[ch]),2) for ch in ['google_ads','meta_ads','referral','influencer']}
    A['A10']={'cac':cac,'cheapest':min(cac,key=cac.get),'most_expensive':max(cac,key=cac.get),
              'spend':{k:round(float(v),2) for k,v in spend.items() if k in cac},'signups':{k:int(sign[k]) for k in cac}}
    # Insights
    monthly=d.groupby('month').agg(orders=('order_id','count'),gmv=('gmv','sum'),net=('net_revenue','sum'),cm=('cm','sum'),discount=('discount','sum'),refunds=('refund_amount','sum')).reset_index()
    monthly['cm_per_order']=monthly.cm/monthly.orders; monthly['aov']=monthly.gmv/monthly.orders
    bridge={}
    s=d[d.month=='2026-09']; n=d[d.month=='2026-11']
    def comp(x):
        return {'gmv':x.gmv.mean(),'discount':-x.discount.mean(),'delivery_fee':x.delivery_fee.mean(),'cogs':-0.76*x.gmv.mean(),
        'rider':-(32+1.5*x.delivered_minutes).mean(),'packaging':-6.0,
        'gateway':-np.where(x.payment_method.str.upper().isin(['UPI','CARD']),0.018*x.net_revenue,0).mean(),'refunds':-x.refund_amount.mean()}
    cs,cn=comp(s),comp(n); bridge={k:round(float(cn[k]-cs[k]),2) for k in cs}
    # coupon verdicts Oct-Nov vs Sep baseline, customer repeat etc
    coupon=d[d.month.isin(['2026-10','2026-11'])].groupby(d.coupon_code.fillna('(none)')).agg(orders=('order_id','count'),gmv=('gmv','mean'),discount=('discount','mean'),cm=('cm','mean'),cm_total=('cm','sum')).round(2)
    citym=d.groupby('city').agg(orders=('order_id','count'),cm=('cm','mean'),refund_rate=('refund_amount',lambda x:100*(x>0).mean()),refunds=('refund_amount','sum')).round(2)
    stores=d.groupby(['store_id','city']).agg(orders=('order_id','count'),cm=('cm','mean'),late=('late',lambda x:100*x.mean()),refund_rate=('refund_amount',lambda x:100*(x>0).mean())).round(2).sort_values('cm')
    # marketing value: Oct cohort orders/cm through Nov by channel
    octc=c[(c.signup_ist>='2026-10-01')&(c.signup_ist<'2026-11-01')]
    dd=d.merge(c[['customer_id','acquisition_channel']],on='customer_id',how='left')
    chan=dd[dd.customer_id.isin(set(octc.customer_id))].groupby('acquisition_channel').agg(customers=('customer_id','nunique'),orders=('order_id','count'),cm=('cm','sum')).round(2)
    insights={'dashboard':dash.to_dict('records'),'monthly':monthly.round(2).to_dict('records'),'bridge_sep_nov':bridge,
      'bridge_delta':round(float(n.cm.mean()-s.cm.mean()),2),'coupon_oct_nov':coupon.reset_index().to_dict('records'),
      'city':citym.reset_index().to_dict('records'),'stores_worst':stores.head(8).reset_index().to_dict('records'),
      'stores_best':stores.tail(5).reset_index().to_dict('records'),'oct_cohort_value':chan.reset_index().to_dict('records'),
      'fraud':{'riders':riders,'accounts':int(len(accounts)),'refunds':A['A7']['refunded_total'],
               'devices':int(c[c.customer_id.isin(accounts)].device_id.nunique()),
               'pincodes':c[c.customer_id.isin(accounts)].pincode.value_counts().to_dict()},
      'late_store_weekly':wk.assign(monday=wk.monday.astype(str),late=lambda x:(100*x.late).round(2)).to_dict('records'),
      'nov_late_by_store':nov.assign(late=lambda x:(100*x.late).round(2)).reset_index().to_dict('records')}
    json.dump({'answers':A,'insights':insights},open(f'{args.out}/part_a.json','w'),indent=2,default=str)
    print(json.dumps(A,indent=2)); print('bridge',bridge,insights['bridge_delta'])
    print(monthly.to_string()); print(coupon); print(citym); print(stores.head(10)); print(chan)

if __name__=='__main__': main()
