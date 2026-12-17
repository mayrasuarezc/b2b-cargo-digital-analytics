from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

FILES = {
    "events": DATA / "synthetic_events.csv",
    "quotes": DATA / "synthetic_quotes.csv",
    "shipments": DATA / "synthetic_shipments.csv",
}

for name, path in FILES.items():
    if not path.exists():
        raise SystemExit(f"Missing file: {path}")

events = pd.read_csv(FILES["events"])
quotes = pd.read_csv(FILES["quotes"])
shipments = pd.read_csv(FILES["shipments"])

# ---------------------------------------------------------
# 1. DIGITAL EVENT ANALYSIS
# ---------------------------------------------------------

events["event_timestamp"] = pd.to_datetime(
    events["event_timestamp"], errors="coerce", utc=True
)

event_counts = (
    events.groupby("event_name")
    .agg(
        events=("event_name", "size"),
        users=("user_id", "nunique"),
        sessions=("session_id", "nunique")
    )
    .reset_index()
    .sort_values("events", ascending=False)
)
event_counts.to_csv(OUT / "event_summary.csv", index=False)

# ---------------------------------------------------------
# 2. CHRONOLOGICAL QUOTE FUNNEL
# ---------------------------------------------------------

funnel_stages = [
    ("quote_start", None, "Quote started"),
    ("quote_step_complete", 1, "Step 1 completed"),
    ("quote_step_complete", 2, "Step 2 completed"),
    ("quote_submit", None, "Quote submitted"),
]

session_rows = []

for session_id, group in events.groupby("session_id"):
    group = group.sort_values("event_timestamp")
    timestamps = group["event_timestamp"]

    previous_time = None
    stage_flags = []

    for event_name, step_number, label in funnel_stages:
        mask = group["event_name"].eq(event_name)

        if step_number is not None:
            mask &= pd.to_numeric(
                group["step_number"], errors="coerce"
            ).eq(step_number)

        candidates = timestamps[mask]

        if previous_time is not None:
            candidates = candidates[candidates > previous_time]

        if candidates.empty:
            stage_flags.append(False)
        else:
            previous_time = candidates.iloc[0]
            stage_flags.append(True)

    session_rows.append({
        "session_id": session_id,
        **{
            label: flag
            for (_, _, label), flag in zip(funnel_stages, stage_flags)
        }
    })

session_funnel = pd.DataFrame(session_rows)

funnel_rows = []
previous_count = None

for _, _, label in funnel_stages:
    count = int(session_funnel[label].sum())

    funnel_rows.append({
        "stage": label,
        "sessions": count,
        "conversion_from_previous_stage": (
            count / previous_count if previous_count else 0
        ),
        "abandoned_after_stage": (
            previous_count - count if previous_count is not None else 0
        )
    })
    previous_count = count

funnel = pd.DataFrame(funnel_rows)
starts = int(session_funnel["Quote started"].sum())
submissions = int(session_funnel["Quote submitted"].sum())

funnel["conversion_from_quote_start"] = (
    funnel["sessions"] / starts if starts else 0
)
funnel.to_csv(OUT / "funnel_summary.csv", index=False)

# ---------------------------------------------------------
# 3. DIGITAL PERFORMANCE BY SOURCE AND DEVICE
# ---------------------------------------------------------

digital_segments = (
    events.groupby(["traffic_source", "device_category"])
    .agg(
        events=("event_name", "size"),
        users=("user_id", "nunique"),
        sessions=("session_id", "nunique")
    )
    .reset_index()
)
digital_segments.to_csv(OUT / "digital_segments.csv", index=False)

daily_metrics = (
    events.dropna(subset=["event_timestamp"])
    .assign(event_date=lambda df: df["event_timestamp"].dt.date)
    .groupby(["event_date", "event_name"])
    .size()
    .reset_index(name="event_count")
)
daily_metrics.to_csv(OUT / "daily_metrics.csv", index=False)

# ---------------------------------------------------------
# 4. COMMERCIAL PERFORMANCE
# ---------------------------------------------------------

quotes["quoted_revenue_eur"] = pd.to_numeric(
    quotes["quoted_revenue_eur"], errors="coerce"
)
quotes["weight_kg"] = pd.to_numeric(
    quotes["weight_kg"], errors="coerce"
)

accepted = quotes[quotes["quote_status"] == "accepted"].copy()

commercial_summary = pd.DataFrame([{
    "total_quotes": len(quotes),
    "accepted_quotes": len(accepted),
    "declined_quotes": int((quotes["quote_status"] == "declined").sum()),
    "acceptance_rate": len(accepted) / len(quotes) if len(quotes) else 0,
    "total_quoted_value_eur": quotes["quoted_revenue_eur"].sum(),
    "accepted_quoted_value_eur": accepted["quoted_revenue_eur"].sum(),
    "average_quote_value_eur": quotes["quoted_revenue_eur"].mean(),
    "accepted_average_quote_value_eur": accepted["quoted_revenue_eur"].mean()
}])
commercial_summary.to_csv(
    OUT / "commercial_summary.csv", index=False
)

route_performance = (
    quotes.groupby(["origin_country", "destination_country"])
    .agg(
        quotes=("quote_id", "nunique"),
        accepted_quotes=("quote_status", lambda x: (x == "accepted").sum()),
        quoted_value_eur=("quoted_revenue_eur", "sum")
    )
    .reset_index()
)
route_performance["acceptance_rate"] = (
    route_performance["accepted_quotes"] / route_performance["quotes"]
)
route_performance.to_csv(
    OUT / "commercial_by_route.csv", index=False
)

service_performance = (
    quotes.groupby("service_type")
    .agg(
        quotes=("quote_id", "nunique"),
        accepted_quotes=("quote_status", lambda x: (x == "accepted").sum()),
        quoted_value_eur=("quoted_revenue_eur", "sum")
    )
    .reset_index()
)
service_performance["acceptance_rate"] = (
    service_performance["accepted_quotes"] / service_performance["quotes"]
)
service_performance.to_csv(
    OUT / "commercial_by_service.csv", index=False
)

# ---------------------------------------------------------
# 5. OPERATIONAL PERFORMANCE
# ---------------------------------------------------------

shipments["actual_transit_hours"] = pd.to_numeric(
    shipments["actual_transit_hours"], errors="coerce"
)
shipments["planned_transit_hours"] = pd.to_numeric(
    shipments["planned_transit_hours"], errors="coerce"
)
shipments["revenue_eur"] = pd.to_numeric(
    shipments["revenue_eur"], errors="coerce"
)

shipments["on_time"] = (
    shipments["on_time"].astype(str).str.lower().map({
        "true": True, "false": False,
        "1": True, "0": False
    })
)

operational_summary = pd.DataFrame([{
    "shipments": len(shipments),
    "on_time_shipments": int(shipments["on_time"].sum()),
    "on_time_delivery_rate": shipments["on_time"].mean(),
    "delayed_shipments": int((shipments["on_time"] == False).sum()),
    "delay_rate": (shipments["on_time"] == False).mean(),
    "average_actual_transit_hours": shipments["actual_transit_hours"].mean(),
    "average_planned_transit_hours": shipments["planned_transit_hours"].mean(),
    "total_shipment_revenue_eur": shipments["revenue_eur"].sum()
}])
operational_summary.to_csv(
    OUT / "operational_summary.csv", index=False
)

delay_reasons = (
    shipments[shipments["on_time"] == False]
    .groupby("delay_reason")
    .size()
    .reset_index(name="delayed_shipments")
    .sort_values("delayed_shipments", ascending=False)
)
delay_reasons.to_csv(OUT / "delay_reasons.csv", index=False)

operational_by_route = (
    shipments.groupby(["origin_country", "destination_country"])
    .agg(
        shipments=("shipment_id", "nunique"),
        on_time_rate=("on_time", "mean"),
        average_transit_hours=("actual_transit_hours", "mean"),
        revenue_eur=("revenue_eur", "sum")
    )
    .reset_index()
)
operational_by_route.to_csv(
    OUT / "operational_by_route.csv", index=False
)

# ---------------------------------------------------------
# 6. DATA QUALITY CHECKS
# ---------------------------------------------------------

accepted_quote_ids = set(accepted["quote_id"])
all_quote_ids = set(quotes["quote_id"])
shipment_quote_ids = set(shipments["quote_id"])

checks = [
    ("duplicate_event_rows", int(events.duplicated().sum())),
    ("missing_event_timestamp", int(events["event_timestamp"].isna().sum())),
    ("missing_event_name", int(events["event_name"].isna().sum())),
    ("missing_user_id", int(events["user_id"].isna().sum())),
    ("missing_session_id", int(events["session_id"].isna().sum())),
    ("duplicate_quote_ids", int(quotes["quote_id"].duplicated().sum())),
    ("duplicate_shipment_ids", int(shipments["shipment_id"].duplicated().sum())),
    ("shipment_without_quote", int((~shipments["quote_id"].isin(all_quote_ids)).sum())),
    ("shipment_linked_to_unaccepted_quote",
     int((~shipments["quote_id"].isin(accepted_quote_ids)).sum())),
    ("invalid_quote_status",
     int((~quotes["quote_status"].isin(["accepted", "declined"])).sum())),
    ("invalid_service_type",
     int((~quotes["service_type"].isin([
         "standard", "priority", "temperature_control"
     ])).sum())),
    ("non_positive_quote_weight",
     int((quotes["weight_kg"] <= 0).sum())),
    ("non_positive_shipment_revenue",
     int((shipments["revenue_eur"] <= 0).sum())),
    ("missing_shipment_on_time",
     int(shipments["on_time"].isna().sum()))
]

quality = pd.DataFrame(checks, columns=["check", "issue_count"])
quality.to_csv(OUT / "data_quality_checks.csv", index=False)

# ---------------------------------------------------------
# 7. CONSOLE REPORT
# ---------------------------------------------------------

print("\n========== DATASET OVERVIEW ==========")
print(f"Events: {len(events):,}")
print(f"Users: {events['user_id'].nunique():,}")
print(f"Sessions: {events['session_id'].nunique():,}")
print(f"Quotes: {len(quotes):,}")
print(f"Shipments: {len(shipments):,}")

print("\n========== SEQUENTIAL DIGITAL FUNNEL ==========")
print(funnel.to_string(index=False))

print("\n========== COMMERCIAL SUMMARY ==========")
print(commercial_summary.to_string(index=False))

print("\n========== OPERATIONAL SUMMARY ==========")
print(operational_summary.to_string(index=False))

print("\n========== DATA QUALITY ==========")
print(quality.to_string(index=False))

print("\nOutputs generated in:", OUT)
