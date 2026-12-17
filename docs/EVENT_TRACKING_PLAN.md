# Event tracking plan

| Event | Trigger | Parameters |
|---|---|---|
| `page_context` | Initial page | `page_type`, `page_name` |
| `cta_click` | Hero CTA | `cta_name`, `cta_location` |
| `select_service` | Service card | `service_type`, `placement` |
| `login` | Demo login button | `method`, `login_status` |
| `shipment_track` | Tracking form submit | `tracking_result`, `reference_provided` |
| `quote_start` | Valid first-step continue | `origin_country`, `destination_country`, `service_type` |
| `quote_step_complete` | Each quote step | `form_name`, `step_number`, relevant non-identifying context |
| `quote_submit` | Valid quote submission | route, service, cargo category, weight band, status |
| `form_error` | Validation error | `form_name`, `form_step`, `error_type` |

## Data layer contract
```javascript
dataLayer.push({
  event: "quote_submit",
  origin_country: "Netherlands",
  destination_country: "United States",
  service_type: "priority",
  cargo_category: "electronics",
  weight_band: "100_999kg",
  quote_status: "submitted_demo",
  site_environment: "portfolio_demo"
});
```
Use lowercase `snake_case`; stable controlled values; never send names, emails, phone numbers, account IDs, raw shipment references or confidential values.

## Funnel
1. `quote_start`
2. `quote_step_complete` with `step_number=1`
3. `quote_step_complete` with `step_number=2`
4. `quote_submit`

Define conversion consistently by users or sessions; do not mix counts and denominators.
