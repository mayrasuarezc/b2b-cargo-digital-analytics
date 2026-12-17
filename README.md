# B2B Cargo Digital Analytics
**Portfolio project | GA4 · Google Tag Manager · Data Layer · SQL · Python · Power BI**

A fictional B2B air-cargo website for demonstrating digital analytics implementation, event tracking, data quality, funnel analysis and reporting.

> The website, company, customers and shipment examples are fictional. GA4/GTM connection is optional and requires your own Google accounts. Never enter real customer data.

## Architecture
```text
Demo website -> dataLayer -> Google Tag Manager -> GA4 -> optional BigQuery
Synthetic CSV -> SQL + Python -> Power BI dashboard
```

## Run locally
Requirements: Python 3 and a browser. In PowerShell, from this folder:
```powershell
py -m http.server 8000
```
Open http://localhost:8000. Website interactions work even before connecting GTM; events are visible in the browser console.

## Configure GTM and GA4
1. Follow `docs/GTM_SETUP.md` to create a GTM account and Web container.
2. Follow `docs/GA4_SETUP.md` to create a GA4 property and Web data stream.
3. Put your `GTM-XXXXXXX` container ID in `config.js`. Do not put your GA4 Measurement ID there.
4. In GTM, create a Google tag using your `G-XXXXXXXXXX` Measurement ID and create GA4 Event tags using `docs/EVENT_TRACKING_PLAN.md`.
5. Use GTM Preview / Tag Assistant and GA4 Realtime/DebugView to validate.

## Generate and analyze synthetic data
```powershell
py scripts/generate_synthetic_data.py
py -m pip install -r requirements.txt
py scripts/analyze_events.py
```
Creates `data/synthetic_events.csv` and `outputs/` CSV summaries. Synthetic data is clearly labelled and separate from your GA4 property.
<img width="808" height="485" alt="image" src="https://github.com/user-attachments/assets/e152b704-c622-40f9-ba25-72ff8936dc40" />

## SQL and Power BI
- SQL examples: `sql/`
- Power BI dashboard instructions and DAX: `docs/POWER_BI_GUIDE.md`
- GTM testing checklist: `docs/QA_CHECKLIST.md`

## GitHub
Create an empty GitHub repository called `b2b-cargo-digital-analytics`, then:
```powershell
git init
git add .
git status
git commit -m "Initial commit: B2B cargo digital analytics project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/b2b-cargo-digital-analytics.git
git push -u origin main
```
Replace `YOUR-USERNAME`. For later changes:
```powershell
git add .
git commit -m "Add GA4 tracking and funnel analysis"
git push
```
Do not commit passwords, tokens, private data or credentials. `config.js` contains only a public GTM container ID placeholder.

## Portfolio evidence
Capture your own screenshots of the website, GTM tags/triggers, Tag Assistant Preview, GA4 Realtime/DebugView, Python outputs and Power BI dashboard. Only claim live GA4/GTM implementation after configuring and testing your own accounts.

## Privacy
The demo avoids collecting names, emails, phone numbers and raw shipment references. Do not send PII or confidential data to GA4. A real public website needs an appropriate consent/privacy implementation; this learning demo is not a production consent platform.
