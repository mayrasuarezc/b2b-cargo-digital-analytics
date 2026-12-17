# Power BI dashboard guide

Run the generator and analysis scripts, then import `data/synthetic_events.csv` or files in `outputs/`.

Suggested pages:
1. Executive Overview: total events, users, sessions, quote starts/submissions and conversion.
2. Quote Funnel: starts, step 1, step 2, submissions and drop-off.
3. Customer Journey: events, service interest, route and source.
4. Tracking Quality: missing parameters, duplicate candidates and form errors.

Example DAX (table name `Events`):
```dax
Total Events = COUNTROWS(Events)
Unique Users = DISTINCTCOUNT(Events[user_id])
Quote Starts = CALCULATE(COUNTROWS(Events), Events[event_name] = "quote_start")
Quote Submissions = CALCULATE(COUNTROWS(Events), Events[event_name] = "quote_submit")
Quote Conversion Rate = DIVIDE([Quote Submissions], [Quote Starts], 0)
Form Errors = CALCULATE(COUNTROWS(Events), Events[event_name] = "form_error")
```
Label all charts **Synthetic demo data**. Explain the business meaning of each KPI and add recommendations.
