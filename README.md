# Olist E-commerce Analysis (SQL)

Business analysis of 96,203 delivered orders from Olist, a Brazilian online marketplace, from January 2017 to August 2018. Every number comes from SQL queries run with DuckDB. Results are shown in an interactive HTML, CSS and JavaScript dashboard.

**Main finding:** late delivery is the biggest controllable problem. Only 6.8% of orders arrive late, but those orders are **3.5 to 8.6 times as likely** to get a 1 or 2 star review. Just 5% of sellers account for 59% of all late orders.

![Late orders get far more bad reviews](images/late_vs_reviews.png)

## Key results

| Question | Answer |
|---|---|
| Size | 96,203 orders, 93,096 customers, R$ 15.4 million revenue |
| Average order value | R$ 160 (median R$ 105) |
| Growth | Revenue rose about 9 times from Jan to Nov 2017, then stayed near R$ 1 million a month in 2018 |
| Top categories | Health and beauty 9.3%, watches and gifts 8.8%, bed, bath and table 7.8% of revenue |
| Late deliveries | 6.8% overall; 21.5% in Alagoas, 17.5% in Maranhão |
| Late vs reviews | Bad reviews: 9% on time, 32% at 1-3 days late, 79% at over 7 days late |
| Payments | Credit cards carry 78.5% of value; 21% of card orders use 4-6 instalments and 16% use 7 or more |
| Repeat customers | Only 3.0% ever order again, bringing 5.6% of revenue |
| Retention | Under 1% of any month's new customers order again in a later month |
| Sellers | The worst 5% of sellers cause 59% of late orders |

![Monthly revenue](images/monthly_revenue.png)

## Recommendations

1. **Work with the sellers behind most late orders.** 5% of sellers cause 59% of late orders. Tighter dispatch rules or warnings for these sellers would reach most of the problem with little effort.
2. **Set honest delivery dates in the north-east.** Alagoas, Maranhão, Sergipe and Piauí are late 14-22% of the time. Promising a later date there costs nothing and turns many "late" orders into "on time".
3. **Build a reason to come back.** With 97% of customers buying only once, a post-delivery voucher or loyalty offer is worth testing with an A/B test before rolling it out.
4. **Plan for November.** Black Friday month brought 53% more revenue than October 2017. Stock and delivery capacity should be ready ahead of it.

These are suggestions from observational data. Recommendations 1 and 3 should be tested before a full rollout.

![Cohort retention](images/cohort_retention.png)

## How the analysis was done

| Step | File |
|---|---|
| Load the CSVs and build clean tables | `sql/00_build_tables.sql` |
| Data quality checks | `sql/01_data_quality.sql` |
| Monthly trend, KPIs, categories | `sql/02` to `sql/04` |
| Delivery by state, late vs reviews | `sql/05`, `sql/06` |
| Payments and instalments | `sql/07`, `sql/08` |
| Repeat customers and cohort retention | `sql/09`, `sql/10` |
| Seller performance | `sql/11`, `sql/12` |

SQL used: joins, CTEs, `GROUP BY` with `HAVING`, `CASE`, window functions (`SUM() OVER`, `ROW_NUMBER`, `NTILE`), date functions and medians.

### Decisions and pitfalls handled

- **Real customers:** `customer_id` changes with every order, so customers are counted with `customer_unique_id`. Using the wrong one would make the repeat rate 0%.
- **No double counting:** items and payments are totalled per order before joining. A test checks that revenue matches the raw items table.
- **Complete months only:** Sep-Dec 2016 and Sep-Oct 2018 have very few orders and are excluded from trends.
- **Late** means delivered on a later calendar day than the date promised at purchase.
- **Fair seller comparisons:** only sellers with at least 50 delivered orders are ranked.

## Run it yourself

Run `python app.py` from the project folder and open http://127.0.0.1:8501. The dashboard uses the included CSVs and only needs Python 3.

To rebuild the data and run the checks, use these commands.

```
git clone <this repo>
cd olist-ecommerce-analysis
python -m pip install -r requirements.txt
python scripts/download_data.py     # about 120 MB
python scripts/run_analysis.py      # builds the database, writes results/ and images/
python -m pytest -q                 # data and dashboard checks
```

## Project structure

```
sql/        13 SQL files, run in order
scripts/    download, run all queries, draw charts
results/    one CSV per query (used by the dashboard)
images/     charts for this README
tests/      data checks
app.py      Local HTTP server and JSON endpoint
web/        Dashboard HTML, CSS and JavaScript
```

## Limitations

- Revenue means item prices plus freight on delivered orders; it is not Olist's profit.
- The data is a sample released by Olist and ends in August 2018, so recent cohorts have little time to return.
- The link between late delivery and reviews is a correlation. A late order may also differ in other ways, such as distance or product type.

## Data

[Brazilian E-commerce Public Dataset by Olist](https://github.com/olist/work-at-olist-data), MIT licence. The raw CSV files are not stored in this repository.
