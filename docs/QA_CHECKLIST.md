# Tracking QA checklist

| Test | Expected |
|---|---|
| Website with empty GTM ID | Website still works |
| Website with GTM ID | Container loads |
| Service card click | `select_service` includes `service_type` |
| Hero CTA | `cta_click` includes CTA name/location |
| Tracking submit | `shipment_track`; raw reference not sent |
| Invalid quote step | `form_error`; no `quote_start` |
| Valid step 1 | `quote_start` once and step 1 completion |
| Valid step 2 | Step 2 completion and `quote_submit` once |
| Parameters | Correct controlled values |
| Privacy | No PII or raw shipment reference |
| GA4 Realtime | Test events arrive |

Record defects with date, event, expected, actual, severity and resolution.
