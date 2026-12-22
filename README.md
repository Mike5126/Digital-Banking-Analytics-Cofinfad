# Digital banking retention in Colombia

**Should a fintech send reminders to frequent customers who have gone quiet?** In November 2023, 90.47% of the flagged customers transacted again. That looks strong against the 79.11% rate for everyone else. Among similarly frequent customers with a shorter gap, however, 95.34% returned. The choice of comparison group changes the decision.

![Monthly return rates across eight evaluation months](assets/return-rates.png)

**Recommendation** — Test a low-cost reminder before offering discounts. The flagged group trailed its frequent peers in all eight evaluation months. These observational differences cannot establish whether a reminder works.

[Validation data](reports/validation.csv) · [45 SQL queries](sql/03_business.sql) · [Methods and controls](docs/methods.md) · [Offline dashboard](reports/dashboard.html)

Download the HTML file and open it in a browser to explore monthly activity, product adoption, service experience and RFM segments. All figures are embedded. The public repository includes aggregate outputs only.

## November decision table

| Group on November 1 | Eligible | Active in November | Return rate |
|---|---:|---:|---:|
| Frequent, gap over 15 days | 2,990 | 2,705 | 90.47% |
| Frequent, gap at most 15 days | 15,909 | 15,168 | 95.34% |
| Everyone outside the flagged group | 45,733 | 36,180 | 79.11% |

Frequent means more than 19 transactions by October 31 for this cutoff. The second row is included in the third. Both thresholds were recalculated using only prior transactions at each cutoff. Gaps are measured in calendar days since the last transaction. The flagged group trailed frequent peers by **4.87 percentage points** in November. The two groups can still differ in tenure and frequency within the band.

## Additional findings

- **Concentration.** The highest-volume 4,873 customers accounted for 77.49% of gross value. Track medians alongside totals to avoid treating a large account as typical. [Q18](reports/sql_results/18.csv)
- **Product research.** 12,808 savings account holders had no credit card. This defines a research audience. Credit eligibility and marketing consent are unknown. [Q29](reports/sql_results/29.csv)
- **Monthly retention.** Of 39,434 October transactors, 32,235 also transacted in November (81.74%). This denominator excludes earlier customers who skipped October. [Q31](reports/sql_results/31.csv)

## Reproduce

Python 3.11 · pandas · SQLite · Matplotlib. For a quick check, run the tests against the committed CSVs with the Python standard library.

~~~sh
python -m unittest discover -s tests -v
~~~

For the full build, use a clean Python 3.11 environment at the repository root. The first command below installs dependencies. The download script validates the two source files against the publisher's SHA-256 metadata. If the mirror is unavailable, extract both CSVs from Mendeley into data/raw/ and rerun the script.

~~~sh
python -m pip install -r requirements.txt
python scripts/download.py
python scripts/prepare.py
python scripts/practice_sql.py
python scripts/render.py
python -m unittest discover -s tests -v
~~~

The pipeline processes 3,159,157 rows in memory. Allow several minutes and space for a temporary SQLite database. The SQL runner exports Q01–Q45 to matching numbered CSVs. The dashboard commentary applies to v1 only.

## Scope and attribution

This educational case study uses an anonymized sample of 48,723 customers from one Colombian fintech, January 4–December 29, 2023. January and December have partial coverage. Transaction activity is a proxy for engagement. The data cannot establish account closure, revenue or incremental campaign impact.

Luis Eduardo Muñoz Guerrero, Yony Fernando Ceballos and Luis David Trejos Rojas (2025), [COFINFAD, Mendeley Data v1](https://doi.org/10.17632/mhb4zn3258.1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Author mirror](https://huggingface.co/datasets/luisdavidtrejosrojas/cofinfad). Derived tables, segmentation, validation and visualizations were prepared for this analysis. Code and documentation were developed with AI assistance.
