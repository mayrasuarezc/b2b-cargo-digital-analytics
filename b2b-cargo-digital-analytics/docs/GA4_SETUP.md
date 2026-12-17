# Google Analytics 4 setup

1. Visit https://analytics.google.com and sign in.
2. Select **Start measuring**, or Admin > Create > Property.
3. Property name: `B2B Cargo Digital Analytics`.
4. Choose reporting time zone and currency.
5. In Admin > Data Streams > Add stream > Web, create `NorthStar Cargo Demo`.
6. Use `http://localhost:8000` if accepted. If the interface requires a public URL, deploy the demo to GitHub Pages first and use that URL.
7. Copy the Measurement ID beginning `G-`.
8. Put that ID in the Google tag inside GTM (not in `config.js`).
9. Validate with GTM Preview/Tag Assistant and GA4 Realtime/DebugView.

Official setup guide: https://support.google.com/analytics/answer/14183469

## Optional BigQuery export
BigQuery is not required for this portfolio. If you choose to extend:
- Create/select a Google Cloud project and enable BigQuery.
- GA4 Admin > Product links > BigQuery links > Link.
- Choose project, data location and export options.
- Wait for `analytics_<property_id>` dataset tables to appear.

Guide: https://support.google.com/analytics/answer/9823238
Review current sandbox limits and billing before enabling paid services. Do not enable billing unless you understand the costs.
