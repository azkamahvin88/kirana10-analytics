import json, textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

D=json.load(open('outputs/part_a.json')); A=D['answers']; I=D['insights']
TEAM='Helmi Syaftika'; CODE='https://github.com/azkamahvin88/kirana10-analytics'
def page(pdf,title,body,figs=None):
    fig=plt.figure(figsize=(8.27,11.69)); fig.patch.set_facecolor('white')
    fig.text(.07,.95,title,fontsize=17,weight='bold',va='top',color='#12355b')
    y=.905
    for para in body:
        if para.startswith('## '):
            fig.text(.07,y,para[3:],fontsize=12.5,weight='bold',va='top',color='#12355b'); y-=.028
        elif para.startswith('- '):
            t='\n'.join(textwrap.wrap(para[2:],92))
            fig.text(.09,y,'• '+t,fontsize=10,va='top'); y-=.022*(t.count('\n')+1)+.008
        else:
            t='\n'.join(textwrap.wrap(para,96))
            fig.text(.07,y,t,fontsize=10.5,va='top'); y-=.022*(t.count('\n')+1)+.010
    fig.text(.07,.035,'Kirana10 Analytics Challenge 2026 · Round 1 · fictional data',fontsize=8,color='#666')
    pdf.savefig(fig); plt.close(fig)

with PdfPages('report/HelmiSyaftika_Round1.pdf') as pdf:
    # Page 1 answer sheet
    rows=[
    ('A1','Clean delivered orders',f"{A['A1']:,}"),
    ('A2','October 2026 net revenue',f"Rs. {A['A2']:,}"),
    ('A3','CM/order Sep · Nov',f"Rs. {A['A3']['2026-09']:.2f} · Rs. {A['A3']['2026-11']:.2f}"),
    ('A4','July cohort · 30-day repeat',f"{A['A4']['cohort']:,} · {A['A4']['pct']:.2f}%"),
    ('A5','Repeat late · on-time',f"{A['A5']['late_pct']:.2f}% · {A['A5']['ontime_pct']:.2f}%"),
    ('A6','Store · first week >25% late',f"{A['A6']['store']} · {A['A6']['first_week_monday']}"),
    ('A7','Riders · accounts · refunded',f"{', '.join(A['A7']['riders'])} · {A['A7']['accounts']} · Rs. {A['A7']['refunded_total']:,}"),
    ('A8','Conv v4.9 · v5.0 · diff · verdict',f"{A['A8']['v49_pct']:.3f}% · {A['A8']['v50_pct']:.3f}% · +{A['A8']['within_city_diff_pp']:.3f} pp · {A['A8']['verdict']}"),
    ('A9','FEST50 existing · GMV Aug-Sep · Oct-Nov',f"{A['A9']['pct_existing']:.2f}% · Rs. {A['A9']['avg_gmv_aug_sep']:.2f} · Rs. {A['A9']['avg_gmv_oct_nov']:.2f}"),
    ('A10','CAC google · meta · referral · influencer',f"Rs. {A['A10']['cac']['google_ads']:.2f} · Rs. {A['A10']['cac']['meta_ads']:.2f} · Rs. {A['A10']['cac']['referral']:.2f} · Rs. {A['A10']['cac']['influencer']:.2f}; cheapest referral, most expensive influencer"),
    ]
    fig,ax=plt.subplots(figsize=(8.27,11.69)); ax.axis('off')
    ax.text(.05,.96,'Part A — Answer Sheet',fontsize=20,weight='bold',transform=ax.transAxes,color='#12355b')
    ax.text(.05,.925,f'Team: {TEAM}   Team code: helmie9eu\nCode: {CODE}',fontsize=10,transform=ax.transAxes,va='top')
    tbl=ax.table(cellText=[[r[0],r[1],r[2]] for r in rows],colLabels=['Q','What to give','Your answer'],loc='upper center',bbox=[.03,.18,.94,.68])
    tbl.auto_set_font_size(False); tbl.set_fontsize(9)
    for (r,c),cell in tbl.get_celld().items():
        cell.set_edgecolor('#b8c6d6')
        if r==0: cell.set_facecolor('#12355b'); cell.set_text_props(color='white',weight='bold')
        elif r%2: cell.set_facecolor('#eef4fa')
    ax.text(.05,.12,'Clean = exact duplicates, QA accounts and store S000 removed; Pune P01–P03 amounts from 15 Sep 2026 IST converted paise→rupees; IST months; delivered orders only unless stated. Margin uses the stated cost model.',fontsize=9,transform=ax.transAxes,wrap=True,va='top')
    pdf.savefig(fig); plt.close(fig)

    page(pdf,'Board report: growth is real, profit is not',[
    '## Executive verdict',
    'Kirana10 really did grow: clean delivered GMV rose 81.6%, from Rs. 1.94 crore in April to Rs. 3.53 crore in November, on 95.4% more delivered orders. But contribution margin fell from +Rs. 29.78 per order in April and +Rs. 18.13 in September to −Rs. 69.92 in November. November therefore lost about Rs. 62.25 lakh at contribution level before fixed costs.',
    'The cause is not mysterious and it is not mainly operations. FEST50 discounting explains most of the collapse. A second, separate problem is a Hyderabad refund-abuse ring. A third is one broken Bengaluru store, B03. The new app v5.0 is not the culprit: within every city it converts better than v4.9; the headline conversion fall is a city-mix (Simpson) effect.',
    '## The five numbers the board should remember',
    '- −Rs. 88.05/order: September→November margin bridge. Discount alone contributes −Rs. 81.23.',
    '- Rs. 150/order: average FEST50 discount, versus Rs. 422 GMV; FEST50 orders lose Rs. 120.51 each.',
    '- 67.31% of FEST50 orders came from customers who already ordered before October — largely subsidising existing demand.',
    '- Rs. 20.64 lakh refunded to 126 linked accounts served by four riders in Hyderabad.',
    '- +0.736 percentage points: v5.0 conversion advantage within cities, despite the misleading overall comparison.',
    'Recommendation in one line: stop blanket FEST50 now, freeze the refund ring today, fix B03 staffing/capacity this week, keep v5.0, and move marketing money from influencer to referral/meta only after order economics are positive again.'])
    page(pdf,'1. Can we trust the dashboard?',[
    '## Short answer: direction yes, levels no',
    'The dashboard figures quoted by the CEO — Rs. 2.04 crore in April and Rs. 3.70 crore in November — reconcile almost exactly to all order rows after correcting Pune paise, but before removing exact duplicates, QA/lab activity and cancelled orders. Clean delivered GMV is Rs. 1.94 crore and Rs. 3.53 crore respectively.',
    'November gap: dashboard Rs. 3,70,21,190 minus clean delivered Rs. 3,52,66,176 = Rs. 17,55,014 overstated (5.0%). Of that gap, cancelled orders are Rs. 14,68,123, exact duplicates Rs. 1,98,343, and QA/S000 Rs. 88,549. April gap is Rs. 9,84,199 on the same basis.',
    '## Hidden unit trap',
    'From 15 September IST, Pune stores P01–P03 record gmv, discount and delivery_fee in paise (median GMV jumps from about Rs. 390 to about Rs. 39,000), while refunds stay in rupees. Uncorrected, November GMV appears as Rs. 39.94 crore. Every amount in this report converts those rows back to rupees.',
    '## Other cleaning',
    '- 498,666 raw order rows → 473,660 clean delivered orders.',
    '- 2,886 exact duplicate rows removed (ingestion retries).',
    '- QA accounts and lab store S000 removed; cancelled orders excluded from revenue and margin.',
    '- All timestamps converted UTC→IST; weeks start Monday.',
    'Confidence: high. The reconciliation is exact to the rupee and the paise break is a clean 100× step on one date in three stores. Fix ingestion with idempotent order_id, typed money with currency-unit metadata, and a delivered-only KPI definition; publish the reconciliation monthly.'])
    # chart page monthly
    months=[r['month'] for r in I['monthly']]; gmv=[r['gmv']/1e7 for r in I['monthly']]; cm=[r['cm_per_order'] for r in I['monthly']]
    fig,ax=plt.subplots(figsize=(8.27,11.69)); fig.suptitle('Clean growth, collapsing margin',fontsize=17,weight='bold',color='#12355b')
    ax2=fig.add_axes([.1,.55,.82,.32]); ax2.bar(months,gmv,color='#7fb3d5'); ax2.set_ylabel('GMV (Rs.  crore)'); ax2.tick_params(axis='x',rotation=30)
    ax3=fig.add_axes([.1,.15,.82,.32]); ax3.plot(months,cm,marker='o',color='#c0392b',lw=2.5); ax3.axhline(0,color='grey'); ax3.set_ylabel('CM / order (Rs. )'); ax3.tick_params(axis='x',rotation=30)
    for a_ in [ax2,ax3]: a_.grid(axis='y',alpha=.25)
    ax.axis('off'); pdf.savefig(fig); plt.close(fig)
    # bridge chart
    b=I['bridge_sep_nov']; labels=list(b); vals=list(b.values())
    fig=plt.figure(figsize=(8.27,11.69)); fig.text(.07,.95,'2. Margin bridge: September → November',fontsize=17,weight='bold',color='#12355b',va='top')
    ax=fig.add_axes([.12,.48,.8,.38]); colors=['#27ae60' if v>=0 else '#c0392b' for v in vals]
    ax.bar(labels,vals,color=colors); ax.axhline(0,color='grey'); ax.set_ylabel('Rs.  / order'); ax.tick_params(axis='x',rotation=30); ax.grid(axis='y',alpha=.25)
    for i,v in enumerate(vals): ax.text(i,v+(2 if v>=0 else -4),f'{v:+.2f}',ha='center',fontsize=9)
    txt=('CM/order fell Rs. 18.13 → −Rs. 69.92, a delta of −Rs. 88.05; bars sum to the delta. Discount is −Rs. 81.23 (92% of the fall). '
    'Lower basket GMV is −Rs. 34.44, partly offset by +Rs. 26.17 lower COGS because COGS is 76% of the smaller basket — that is not an efficiency gain. '
    'Rider cost worsens only −Rs. 1.44 despite festive volume; delivery-fee, gateway and refunds are small. In other words, Kirana10 bought smaller baskets with much larger coupons.')
    fig.text(.07,.40,'\n'.join(textwrap.wrap(txt,96)),fontsize=11,va='top')
    fig.text(.07,.24,'\n'.join(textwrap.wrap('At November volume (89,033 orders), each Rs. 1/order is about Rs. 89,000/month. The discount step alone is therefore roughly Rs. 72 lakh/month of margin given away versus September discount intensity.',96)),fontsize=11,va='top')
    pdf.savefig(fig); plt.close(fig)
    page(pdf,'3. Verdict: FEST50 destroyed value',[
    '## Evidence',
    'FEST50 ran on 96,277 clean delivered orders in Oct–Nov. Average GMV Rs. 422.19, average discount exactly Rs. 150.00, contribution margin −Rs. 120.51/order, total −Rs. 1.16 crore. Non-coupon orders in the same months still earned +Rs. 13.77/order. WELCOME100 also lost −Rs. 57.74/order; SAVE30 lost −Rs. 9.91/order.',
    '67.31% of FEST50 orders were from customers with a delivered order before 1 October. For those existing customers, average GMV fell from Rs. 432.09 in Aug–Sep to Rs. 388.13 in Oct–Nov: the coupon did not even buy bigger baskets from the base; it paid them to order smaller baskets more often.',
    'Orders did jump (58,386 in September to 82,858 in October and 89,033 in November), so FEST50 created volume. But volume at −Rs. 120/order is not growth; every incremental FEST50 order needed about nine non-coupon orders at +Rs. 13.77 to break even.',
    '## Verdict and confidence',
    'Kill blanket FEST50. Confidence high: the discount is directly observed, the bridge sums exactly, and existing-customer share/basket data contradict the incrementality story. If festive promotion is strategically required, cap it (e.g. Rs. 50, minimum basket Rs. 599, existing customers excluded or holdout-tested) and judge it on incremental contribution, not GMV.'])
    page(pdf,'4. Verdict: keep app v5.0 — do not roll back',[
    '## Simpson’s paradox',
    'Overall Sep–Nov conversion looks worse for v5.0: 7.731% versus 10.227% for v4.9. But v5.0 sessions are concentrated in lower-converting cities (Jaipur, Lucknow, Pune), while v4.9 dominates high-converting Bengaluru/Mumbai/Delhi/Hyderabad.',
    'Within every one of the seven cities, v5.0 converts better: Bengaluru 11.874% vs 11.165%, Mumbai 11.336% vs 10.598%, Delhi 10.800% vs 10.083%, Hyderabad 10.357% vs 9.611%, Pune 6.852% vs 6.078%, Jaipur 5.560% vs 4.808%, Lucknow 5.010% vs 4.337%. Weighted by v5.0 sessions, the within-city advantage is +0.736 percentage points.',
    '## Verdict and confidence',
    'Do not roll back. Confidence high on direction (7/7 cities agree), medium on exact size because sessions are aggregated daily and rollout timing/city mix may still confound. Complete the rollout city-by-city with a holdout, and report conversion only within city (or mix-adjusted) from now on.'])
    page(pdf,'5. Verdict: Hyderabad refunds are organised abuse',[
    '## Not noise',
    'Hyderabad refund rate is 6.96% of delivered orders versus about 2.8–3.0% elsewhere; H02 and H03 refund Rs. 9.32 and Rs. 9.10 per 100 orders respectively in rate terms, with item_missing dominating. Four riders — RD1598, RD6214, RD8567, RD9255 — each carry 633–723 item_missing refunds; the next rider is below 90 refunds of any kind.',
    '126 customer accounts received at least two item_missing refunds from those riders. Together they were refunded Rs. 20,64,098 over the period, almost all item_missing, from H02/H03 only. The accounts share just 9 device IDs and two pincodes (500032, 500081), signed up Aug–Sep, order large baskets (about Rs. 744 GMV), and about 74% of their delivered orders were refunded.',
    'That pattern — shared devices, two pincodes, four riders, two stores, one refund reason — is a ring with inside help, not service noise. It also explains why Hyderabad CM/order (−Rs. 31.79 overall; H02/H03 about −Rs. 43/−Rs. 42) is far worse than other cities (about −Rs. 6).',
    '## Action',
    'Freeze refunds to the 126 accounts pending review, suspend/rotate the four riders from H02/H03, require photo/weight evidence for item_missing above Rs. 200, and audit picker-rider pairing. Expected saving: the ring ran at roughly Rs. 6–7 lakh/month in Oct–Nov; stopping it is the second-largest lever after FEST50. Confidence high.'])
    page(pdf,'6. Store operations: B03 is broken; late hurts retention',[
    '## B03 Bengaluru',
    'B03 had the highest November late share: 68.60% of deliveries late (delivered > promised + 5). Its weekly late share first exceeded 25% in the week starting Monday 2026-09-07 and never recovered; average delivered time rose from about 10.3 minutes (Apr–Aug) to 15.3 in September and 17.8 in Oct–Nov, while other stores stayed near 10–11 minutes. B03 is also the smallest Bengaluru store (2,800 sq ft, 7 pickers) yet volume stayed high — a capacity/staffing break, not demand.',
    'Mumbai stores show a smaller July-only late bump (about 13–15%), consistent with a temporary disruption; it recovered in August.',
    '## Why late matters in rupees',
    'New customers whose first order was late repeat within 30 days at 58.52%, versus 71.75% if on time — a 13.23-point gap (Apr–Aug first-order cohort). July cohort repeat overall is 71.50% (7,297 customers). Late first delivery therefore taxes every future order, not just rider payout.',
    '## Action',
    'Add pickers/shift cover at B03 or cap its catchment until late share is below 10%; promise 15 minutes honestly there meanwhile. Track late share by store-week with an alert at 15%. Confidence high for B03; medium for causal retention size (late may correlate with distance/weather), but the gap is large.'])
    page(pdf,'7. Marketing: next rupee to referral, none to influencer',[
    '## October CAC (spend ÷ October signups)',
    '- Referral: Rs. 115.74 (Rs. 2,29,638 / 1,984 signups) — cheapest.',
    '- Meta ads: Rs. 181.06 (Rs. 4,31,819 / 2,385).',
    '- Google ads: Rs. 224.82 (Rs. 6,41,183 / 2,852).',
    '- Influencer: Rs. 3,711.42 (Rs. 9,61,258 / 259) — most expensive, 32× referral.',
    'Influencer took 42% of October paid spend for 3.5% of paid signups. Even before margin, that cannot pay back: at September CM of Rs. 18/order and roughly 3–4 orders in the first two months, a customer is worth only about Rs. 60–70 of contribution; every paid channel was underwater in October because FEST50 made orders loss-making.',
    '## Verdict',
    'Pause influencer entirely. Keep referral as the marginal channel, test meta versus google on contribution payback (not signups), and do not scale any paid acquisition until CM/order is sustainably positive. Reallocate October-level influencer spend (about Rs. 9.6 lakh/month) to referral incentives capped below Rs. 115 per activated customer. Confidence high on CAC arithmetic; medium on payback because lifetime beyond November is unobserved.'])
    page(pdf,'8. 90-day plan, ranked by rupees',[
    '## Days 0–7: stop the bleeding',
    '- 1. End blanket FEST50; replace with capped, holdout-tested offers. Impact: up to about Rs. 58 lakh/month if November FEST50 volume converts to non-coupon economics; conservatively Rs. 30–40 lakh/month after volume loss. Measure CM/order and incremental orders vs holdout weekly.',
    '- 2. Freeze the 126-account refund ring and four-rider pairing at H02/H03. Impact: about Rs. 6–7 lakh/month. Measure item_missing refunds/day in Hyderabad; target refund rate back to ~3%.',
    '## Days 8–30: fix capacity and measurement',
    '- 3. B03 recovery: extra pickers, smaller catchment, honest 15-min promise. Impact: rider cost plus retention; protecting first-order repeat (13-point gap) is worth lakhs over a quarter. Measure late share by week; target <10%.',
    '- 4. Dashboard rebuild: delivered-only GMV, idempotent ingestion, paise/unit guards, mix-adjusted app conversion. Impact: prevents repeating a Rs. 17.6 lakh/month reporting overstatement and wrong rollback decisions.',
    '## Days 31–90: grow only what pays',
    '- 5. Marketing reset: zero influencer, referral-first, CAC ceiling tied to 90-day contribution payback. Impact: about Rs. 9.6 lakh/month spend avoided at October levels. Measure CAC and CM per acquired customer by channel.',
    '- 6. Complete v5.0 rollout with city holdouts; keep WELCOME100 only if first-order CM after discount is measured and capped.',
    'Success by day 90: CM/order back above +Rs. 15, Hyderabad refund rate near 3%, B03 late below 10%, and growth reported on clean delivered GMV.'])
    page(pdf,'Appendix: method, assumptions, reproducibility',[
    '## Method',
    'All figures are computed from the six provided CSVs by the linked code (src/analysis.py). Clean data: exact duplicate rows removed; QA accounts and store S000 removed; Pune P01–P03 gmv/discount/delivery_fee from 2026-09-15 IST divided by 100 (paise→rupees); timestamps UTC→IST; delivered orders only unless stated. Contribution margin uses the problem-statement cost model exactly: net revenue − 76% GMV COGS − (Rs. 32 + Rs. 1.50×delivered minutes) − Rs. 6 packaging − 1.8% gateway on UPI/card − refunds summed per order in the order month.',
    '## Key assumptions',
    '- Dashboard reconciliation assumes the CEO figures include cancelled/duplicate/QA rows after paise correction; they match that basis to within rounding (Rs. 2.04cr / Rs. 3.70cr).',
    '- Fraud-ring accounts are defined as ≥2 item_missing refunds from the four outlier riders; the device/pincode sharing supports the grouping. Total refunded is all refunds to those accounts.',
    '- App conversion uses app_sessions_daily only, as instructed; it does not reconcile to orders.csv.',
    '- CAC uses October spend and October IST signups by acquisition_channel, excluding QA, as specified.',
    '## Limitations',
    'No fixed costs, rent or salaries are in CM, so true profit is worse. Lifetime value beyond 30 November is unobserved. Cohort repeat uses delivered orders only. AI assistance was used; all numbers are reproducible from the linked code and the author can explain each step.'])
print('written report/HelmiSyaftika_Round1.pdf')
