-- Load synthetic_events.csv into your SQL editor as cargo_events.
SELECT event_name, COUNT(*) AS events, COUNT(DISTINCT user_id) AS users,
COUNT(DISTINCT session_id) AS sessions
FROM `your_project.your_dataset.cargo_events`
GROUP BY event_name ORDER BY events DESC;

WITH session_flags AS (
 SELECT session_id,
 MAX(IF(event_name='quote_start',1,0)) AS started,
 MAX(IF(event_name='quote_step_complete' AND step_number=1,1,0)) AS step1,
 MAX(IF(event_name='quote_step_complete' AND step_number=2,1,0)) AS step2,
 MAX(IF(event_name='quote_submit',1,0)) AS submitted
 FROM `your_project.your_dataset.cargo_events` GROUP BY session_id
)
SELECT SUM(started) AS starts,SUM(step1) AS step1_sessions,SUM(step2) AS step2_sessions,
SUM(submitted) AS submissions,SAFE_DIVIDE(SUM(submitted),SUM(started)) AS conversion
FROM session_flags;

SELECT origin_country,destination_country,COUNT(*) AS submissions
FROM `your_project.your_dataset.cargo_events`
WHERE event_name='quote_submit'
GROUP BY origin_country,destination_country ORDER BY submissions DESC;
