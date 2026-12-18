# Kirana10 Analytics Challenge 2026 — Round 1

Reproducible analysis for Hack4Hack Analytics Challenge 2026 (Kirana10 case).
AI assistance was used; the author can explain every step.

## Run
Place the six provided CSVs in `data/raw/` (dataset not included in this repo), then:
```bash
pip install pandas numpy matplotlib
python3 src/analysis.py --input data/raw --out outputs
python3 src/make_pdf.py
```
`src/analysis.py` prints Part A answers A1–A10 and writes `outputs/part_a.json`.
`src/make_pdf.py` builds the submission PDF (answer sheet + board report).

## Method
Clean = exact duplicates removed, QA accounts + store S000 removed,
Pune P01–P03 amounts from 2026-09-15 IST converted paise→rupees,
UTC→IST months, delivered orders only unless stated.
Contribution margin uses the problem-statement cost model exactly.
