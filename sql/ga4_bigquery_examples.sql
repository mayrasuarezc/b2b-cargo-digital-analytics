-- Optional: replace project and property ID with your GA4 export path.
SELECT PARSE_DATE('%Y%m%d',event_date) AS event_day,event_name,
COUNT(*) AS event_count,COUNT(DISTINCT user_pseudo_id) AS users
FROM `your_project.analytics_PROPERTY_ID.events_*`
WHERE _TABLE_SUFFIX BETWEEN '20260101' AND '20261231'
GROUP BY event_day,event_name ORDER BY event_day;

SELECT event_date,event_name,user_pseudo_id,
(SELECT value.string_value FROM UNNEST(event_params) WHERE key='service_type') AS service_type,
(SELECT value.string_value FROM UNNEST(event_params) WHERE key='quote_status') AS quote_status
FROM `your_project.analytics_PROPERTY_ID.events_*`
WHERE event_name IN ('quote_start','quote_step_complete','quote_submit');
