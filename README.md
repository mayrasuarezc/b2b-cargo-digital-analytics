# NorthStar Cargo | B2B Digital & Cargo Analytics

**Portfolio project · Digital Analytics · Customer Journey · Commercial Performance · Operational Analytics**

An end-to-end analytics project built around a fictional B2B air-cargo company. It combines website event tracking, conversion funnel analysis, commercial performance and shipment operations to demonstrate how digital and business data can support decision-making.

The project is designed around analytics challenges relevant to the air-cargo industry, including digital customer journeys, quote conversion, route performance and delivery reliability.

> **Data disclaimer:** NorthStar Cargo is fictional. All users, events, quotes, shipments and financial figures are synthetically generated for educational and portfolio purposes. They do not represent real company or airline performance.

---

## Project objectives

- Design a structured event-tracking plan for a B2B cargo website.
- Analyse user behaviour and identify friction in the online quotation journey.
- Connect digital sessions with commercial quotation outcomes.
- Analyse quoted value, quote acceptance and performance by route and service.
- Evaluate shipment delivery performance and investigate delay drivers.
- Validate data consistency using Python and SQL.

## Project architecture

```text
                  DIGITAL EXPERIENCE
                         |
                  NorthStar Cargo
                    Demo website
                         |
                  Event tracking plan
                         |
                   dataLayer / GTM
                         |
                  GA4 (optional setup)
                         |
              Digital analytics dataset
                         |
                         v
                  PYTHON + DUCKDB
                         |
              Data validation & analysis
                         |
              +----------+----------+
              |          |          |
           Events      Quotes    Shipments
              |          |          |
              +----------+----------+
                         |
                  BUSINESS ANALYSIS
                         |
              +----------+----------+
              |                     |
        Looker Studio            Power BI
        Digital analytics     Commercial & operations
          (in progress)          (in progress)
```

GA4 and GTM require configuration with personal Google accounts. The synthetic datasets can be analysed independently without a live GA4 connection.
<img width="1221" height="684" alt="image" src="https://github.com/user-attachments/assets/f1c5cc99-4128-4f1b-924c-6fb7e49772e3" />


## Datasets

The project uses three related synthetic datasets:

| Dataset | Description | Main purpose |
|---|---|---|
| `synthetic_events.csv` | Website interactions and session events | Digital behaviour and conversion funnel |
| `synthetic_quotes.csv` | Customer quotation requests and outcomes | Commercial performance |
| `synthetic_shipments.csv` | Shipments linked to accepted quotes | Operational performance |

### Data model

```text
Events                         Quotes                     Shipments
------                         ------                     ---------
session_id  ---------------->  session_id
                               quote_id  ----------------> quote_id
                               user_id                    shipment_id
                               quote_status               revenue_eur
                               quoted_revenue_eur         actual_transit_hours
                                                          on_time
```

- One session can generate multiple events.
- A session can generate a quotation.
- Accepted quotations generate shipments in the synthetic data.
- Declined quotations do not generate shipments.

## Digital analytics

The website is designed to simulate a B2B cargo customer journey, from initial website interaction to quotation submission.

### Event tracking

The tracking plan covers interactions such as:

- Page views and page context.
- Call-to-action clicks.
- Service selection.
- Shipment tracking interactions.
- Quote initiation.
- Quote form progression.
- Quote submission.

The event specification is documented in [`docs/EVENT_TRACKING_PLAN.md`](docs/EVENT_TRACKING_PLAN.md).

### Conversion funnel

The synthetic dataset currently contains the following results:

| Funnel stage | Sessions | Conversion from start |
|---|---:|---:|
| Quote started | 364 | 100.0% |
| Step 1 completed | 364 | 100.0% |
| Step 2 completed | 308 | 84.6% |
| Quote submitted | 219 | 60.2% |

The largest observed drop-off occurs between the second form step and quotation submission. This provides a starting point for investigating potential friction in the quotation journey.

These figures are generated from synthetic data and should be interpreted as demonstration results, not real customer behaviour.

## Commercial analytics

The quotation dataset supports analysis of quotation volume, acceptance and quoted value.

| KPI | Synthetic result |
|---|---:|
| Total quotations | 219 |
| Accepted quotations | 148 |
| Declined quotations | 71 |
| Quote acceptance rate | 67.58% |
| Total quoted value | €1,703,498.38 |
| Accepted quoted value | €1,074,344.68 |
| Average quotation value | €7,778.53 |

Potential analytical dimensions include:

- Origin and destination countries.
- Cargo category.
- Service type.
- Weight bands.
- Quotation status.
- Quoted value.

## Operational analytics

The shipment dataset enables an analysis of delivery reliability and transit-time performance.

| KPI | Synthetic result |
|---|---:|
| Total shipments | 148 |
| On-time shipments | 62 |
| Delayed shipments | 86 |
| On-time delivery rate | 41.89% |
| Average planned transit time | 60.65 hours |
| Average actual transit time | 62.22 hours |

### Delay reasons

| Delay reason | Shipments | Share of delayed shipments |
|---|---:|---:|
| Customs | 26 | 30.23% |
| Weather | 24 | 27.91% |
| Handling delay | 19 | 22.09% |
| Capacity constraint | 17 | 19.77% |

Customs is the most frequent delay category in this synthetic sample. The results can be used to demonstrate root-cause analysis and operational reporting.

**Important:** shipment revenue is generated from the accepted quotation value in this simulation. It is not an independently modelled accounting or recognised-revenue measure.

## Data quality and validation

Data quality checks are implemented in Python and SQL.

The current validation results include:

- No duplicate quotation IDs.
- No duplicate shipment IDs.
- No shipments without a corresponding quotation.
- No shipments linked to declined quotations.
- No missing required event identifiers or timestamps.
- No non-positive quotation weights or values.

Python and DuckDB analysis outputs are generated in the `outputs/` directory.


<img width="425" height="320" alt="image" src="https://github.com/user-attachments/assets/3d862ba6-b6b1-42cd-990a-e844ce30e09b" />

## Technology stack

| Area | Technologies |
|---|---|
| Website | HTML, CSS, JavaScript |
| Digital analytics | Event tracking plan, dataLayer, Google Tag Manager, GA4 (optional configuration) |
| Data generation and analysis | Python, pandas |
| SQL analytics | DuckDB, SQL |
| Digital reporting | Looker Studio (in development) |
| Commercial and operational reporting | Power BI, DAX (in development) |
| Version control | Git, GitHub |

## Repository structure

```text
b2b-cargo-digital-analytics/
│
├── index.html
├── app.js
├── config.js
├── styles.css
│
├── data/
│   ├── synthetic_events.csv
│   ├── synthetic_quotes.csv
│   └── synthetic_shipments.csv
│
├── docs/
│   ├── EVENT_TRACKING_PLAN.md
│   ├── GA4_SETUP.md
│   ├── GTM_SETUP.md
│   ├── POWER_BI_GUIDE.md
│   └── QA_CHECKLIST.md
│
├── outputs/
│   └── Generated analytical CSV files
│
├── scripts/
│   ├── generate_synthetic_data.py
│   └── analyze_events.py
│
├── sql/
│   ├── cargo_analytics_duckdb.sql
│   └── Other SQL analysis examples
│
├── requirements.txt
└── README.md
```

## Run the project locally

### 1. Clone the repository

```powershell
git clone https://github.com/mayrasuarezc/b2b-cargo-digital-analytics.git

cd b2b-cargo-digital-analytics
```

### 2. Run the website

Python 3 is required.

```powershell
py -m http.server 8000
```

Open:

```text
http://localhost:8000
```

### 3. Install Python dependencies

```powershell
py -m pip install -r requirements.txt
```

### 4. Generate synthetic datasets

```powershell
py scripts/generate_synthetic_data.py
```

### 5. Run the Python analysis

```powershell
py scripts/analyze_events.py
```

### 6. Run the SQL analysis

```powershell
py -c "import duckdb; con=duckdb.connect(); con.execute(open('sql/cargo_analytics_duckdb.sql', encoding='utf-8-sig').read()); print('SQL EXECUTED SUCCESSFULLY')"
```

The analytical CSV outputs are saved in the `outputs/` directory.

## Google Analytics and Google Tag Manager setup

The project includes documentation for configuring optional GA4 and GTM tracking.

1. Create a Google Tag Manager web container.
2. Configure a GA4 property and web data stream.
3. Add your GTM container ID to `config.js`.
4. Configure the relevant tags, triggers and variables in GTM.
5. Validate events using Tag Assistant Preview and GA4 DebugView.

See:

- [`docs/GTM_SETUP.md`](docs/GTM_SETUP.md)
- [`docs/GA4_SETUP.md`](docs/GA4_SETUP.md)
- [`docs/QA_CHECKLIST.md`](docs/QA_CHECKLIST.md)

A live GA4/GTM integration should only be considered implemented after the configuration and event validation have been completed.

## Project status

| Component | Status |
|---|---|
| Fictional B2B cargo website | Implemented |
| Event tracking specification | Documented |
| Synthetic events, quotes and shipments | Generated |
| Python analysis | Executed |
| DuckDB SQL analysis | Executed and validated |
| Data quality checks | Executed |
| Looker Studio digital dashboard | In development |
| Power BI commercial and operational dashboard | In development |
| Live GA4/GTM integration | Optional; configuration and validation pending |

## Portfolio focus

This project demonstrates practical skills in:

- Digital analytics and event tracking.
- Customer journey and conversion funnel analysis.
- Data modelling and relational data validation.
- Python-based data preparation and analysis.
- SQL querying and analytical reporting.
- Commercial KPI analysis.
- Operational performance and root-cause analysis.
- Dashboard development and data storytelling.

**Disclaimer:** NorthStar Cargo is an independent fictional portfolio project. It is not affiliated with KLM, Air France or any other airline.

