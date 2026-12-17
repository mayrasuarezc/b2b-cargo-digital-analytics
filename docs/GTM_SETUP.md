# Google Tag Manager setup

1. Visit https://tagmanager.google.com and sign in.
2. Create Account: `B2B Cargo Digital Analytics`; choose your country.
3. Create Container: `NorthStar Cargo Demo Website`; platform **Web**.
4. Accept terms and copy the ID `GTM-XXXXXXX`.
5. In `config.js`, set `GTM_ID: "GTM-XXXXXXX"`. Save and refresh the local website.

Official account/container guide: https://support.google.com/tagmanager/answer/14842164

## Add the Google tag
In GTM: **Tags > New > Google tag**. Enter the GA4 Measurement ID (`G-XXXXXXXXXX`) from your GA4 web stream. Use an all-pages initialization trigger. Save.

Current Google guide: https://support.google.com/tagmanager/answer/9442095

## Create Data Layer Variables
Create Variables > New > Data Layer Variable (Version 2) for the values used in your events:
`page_type`, `page_name`, `cta_name`, `cta_location`, `service_type`, `origin_country`, `destination_country`, `cargo_category`, `weight_band`, `step_number`, `form_name`, `form_step`, `error_type`, `tracking_result`, `reference_provided`, `quote_status`, `site_environment`.

## Create Custom Event triggers and GA4 Event tags
Create a Custom Event trigger for each event name:
`page_context`, `cta_click`, `select_service`, `login`, `shipment_track`, `quote_start`, `quote_step_complete`, `quote_submit`, `form_error`.

For each event create a GA4 Event tag:
- Select your Google tag.
- Event name: exact matching event name.
- Add relevant event parameters using the Data Layer Variables above.
- Attach the matching Custom Event trigger.

Example `quote_submit` parameters: `origin_country`, `destination_country`, `service_type`, `cargo_category`, `weight_band`, `quote_status`, `site_environment`.

Avoid duplicate page_view tags if automatic page views are enabled. Do not send PII or raw shipment references.

## Test
1. Start local server: `py -m http.server 8000`.
2. In GTM click **Preview**, enter `http://localhost:8000`, connect Tag Assistant.
3. Click service links, CTA buttons, track a demo shipment and submit a quote.
4. Check each event and tag firing in Tag Assistant.
5. Check GA4 Realtime and DebugView.
6. Only publish after QA. Optional version name: `Initial cargo demo GA4 tracking`.

GTM installation guide: https://support.google.com/tagmanager/answer/14847097
