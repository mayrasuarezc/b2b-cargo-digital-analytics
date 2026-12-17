import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

SEED = 42
random.seed(SEED)

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

EVENTS_FILE = DATA_DIR / "synthetic_events.csv"
QUOTES_FILE = DATA_DIR / "synthetic_quotes.csv"
SHIPMENTS_FILE = DATA_DIR / "synthetic_shipments.csv"

ORIGINS = ["Netherlands", "France", "Spain", "Germany", "United Kingdom"]
DESTINATIONS = ["United States", "Peru", "Singapore", "Japan", "Brazil"]
SERVICES = ["standard", "priority", "temperature_control"]
CARGOES = ["general", "perishable", "pharmaceutical", "electronics"]
SOURCES = ["organic_search", "direct", "paid_search", "referral", "email"]
DEVICES = ["desktop", "mobile", "tablet"]
WEIGHT_BANDS = ["under_100kg", "100_999kg", "1000kg_plus"]

event_fields = [
    "event_timestamp", "event_date", "event_name", "user_id",
    "session_id", "device_category", "traffic_source", "page_type",
    "origin_country", "destination_country", "service_type",
    "cargo_category", "weight_band", "step_number", "error_type",
    "site_environment"
]

quote_fields = [
    "quote_id", "session_id", "user_id", "quote_date",
    "origin_country", "destination_country", "service_type",
    "cargo_category", "weight_kg", "weight_band",
    "quoted_revenue_eur", "quote_status"
]

shipment_fields = [
    "shipment_id", "quote_id", "shipment_date",
    "origin_country", "destination_country", "service_type",
    "cargo_category", "weight_kg", "revenue_eur",
    "planned_transit_hours", "actual_transit_hours",
    "planned_delivery_date", "actual_delivery_date",
    "on_time", "delay_reason"
]

events = []
quotes = []
shipments = []

base = datetime.now(timezone.utc) - timedelta(days=29)

def add_event(ts, event, user, session, device, source, **kwargs):
    events.append({
        "event_timestamp": ts.isoformat(),
        "event_date": ts.date().isoformat(),
        "event_name": event,
        "user_id": user,
        "session_id": session,
        "device_category": device,
        "traffic_source": source,
        "page_type": kwargs.get("page_type", "home"),
        "origin_country": kwargs.get("origin_country", ""),
        "destination_country": kwargs.get("destination_country", ""),
        "service_type": kwargs.get("service_type", ""),
        "cargo_category": kwargs.get("cargo_category", ""),
        "weight_band": kwargs.get("weight_band", ""),
        "step_number": kwargs.get("step_number", ""),
        "error_type": kwargs.get("error_type", ""),
        "site_environment": "synthetic_dataset"
    })

def weight_band(weight):
    if weight < 100:
        return "under_100kg"
    if weight < 1000:
        return "100_999kg"
    return "1000kg_plus"

def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

quote_number = 0
shipment_number = 0

for user_number in range(1, 501):
    user_id = f"user_{user_number:04d}"
    device = random.choices(DEVICES, weights=[62, 32, 6])[0]
    source = random.choice(SOURCES)
    session_count = random.choices([2, 3, 4], weights=[68, 25, 7])[0]

    for session_number in range(1, session_count + 1):
        session_id = f"{user_id}_session_{session_number}"
        session_start = base + timedelta(
            days=random.randint(0, 29),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )

        add_event(session_start, "page_view", user_id, session_id, device, source)

        if random.random() < 0.48:
            add_event(session_start + timedelta(minutes=1),
                      "cta_click", user_id, session_id, device, source)

        if random.random() < 0.22:
            add_event(session_start + timedelta(minutes=2),
                      "select_service", user_id, session_id, device, source,
                      service_type=random.choice(SERVICES))

        if random.random() < 0.14:
            add_event(session_start + timedelta(minutes=3),
                      "shipment_track", user_id, session_id, device, source,
                      tracking_result="demo_result")

        if random.random() >= 0.32:
            continue

        origin = random.choice(ORIGINS)
        destination = random.choice(DESTINATIONS)
        service = random.choice(SERVICES)
        cargo = random.choice(CARGOES)
        weight = random.choice([45, 80, 150, 350, 750, 1200, 2500, 5000])
        band = weight_band(weight)

        start_time = session_start + timedelta(minutes=4)
        add_event(start_time, "quote_start", user_id, session_id, device, source,
                  origin_country=origin, destination_country=destination,
                  service_type=service)

        add_event(start_time + timedelta(minutes=1), "quote_step_complete",
                  user_id, session_id, device, source, step_number=1,
                  origin_country=origin, destination_country=destination,
                  service_type=service)

        if random.random() >= 0.82:
            if random.random() < 0.25:
                add_event(start_time + timedelta(minutes=2),
                          "form_error", user_id, session_id, device, source,
                          error_type="validation_error")
            continue

        add_event(start_time + timedelta(minutes=2), "quote_step_complete",
                  user_id, session_id, device, source, step_number=2,
                  cargo_category=cargo, weight_band=band)

        if random.random() >= 0.72:
            continue

        submit_time = start_time + timedelta(minutes=3)
        add_event(submit_time, "quote_submit", user_id, session_id, device,
                  source, origin_country=origin,
                  destination_country=destination, service_type=service,
                  cargo_category=cargo, weight_band=band)

        quote_number += 1
        quote_id = f"Q-{quote_number:05d}"

        # Simulated commercial value, not a real market tariff.
        rate_per_kg = random.uniform(2.5, 8.5)
        quoted_revenue = round(max(weight * rate_per_kg, 180), 2)
        quote_status = random.choices(
            ["accepted", "declined"],
            weights=[65, 35]
        )[0]

        quotes.append({
            "quote_id": quote_id,
            "session_id": session_id,
            "user_id": user_id,
            "quote_date": submit_time.date().isoformat(),
            "origin_country": origin,
            "destination_country": destination,
            "service_type": service,
            "cargo_category": cargo,
            "weight_kg": weight,
            "weight_band": band,
            "quoted_revenue_eur": quoted_revenue,
            "quote_status": quote_status
        })

        if quote_status != "accepted":
            continue

        shipment_number += 1
        shipment_id = f"S-{shipment_number:05d}"
        planned_hours = random.choice([24, 36, 48, 72, 96])
        actual_hours = max(
            8, round(random.gauss(planned_hours * 1.03, planned_hours * 0.16), 1)
        )
        on_time = actual_hours <= planned_hours

        delay_reason = ""
        if not on_time:
            delay_reason = random.choice([
                "weather", "capacity_constraint",
                "handling_delay", "customs"
            ])

        shipment_date = submit_time.date()
        planned_delivery = shipment_date + timedelta(
            hours=planned_hours
        )
        actual_delivery = submit_time + timedelta(hours=actual_hours)

        shipments.append({
            "shipment_id": shipment_id,
            "quote_id": quote_id,
            "shipment_date": shipment_date.isoformat(),
            "origin_country": origin,
            "destination_country": destination,
            "service_type": service,
            "cargo_category": cargo,
            "weight_kg": weight,
            "revenue_eur": quoted_revenue,
            "planned_transit_hours": planned_hours,
            "actual_transit_hours": actual_hours,
            "planned_delivery_date": planned_delivery.isoformat(),
            "actual_delivery_date": actual_delivery.isoformat(),
            "on_time": on_time,
            "delay_reason": delay_reason
        })

events.sort(key=lambda row: row["event_timestamp"])
quotes.sort(key=lambda row: row["quote_date"])
shipments.sort(key=lambda row: row["shipment_date"])

write_csv(EVENTS_FILE, event_fields, events)
write_csv(QUOTES_FILE, quote_fields, quotes)
write_csv(SHIPMENTS_FILE, shipment_fields, shipments)

print("Synthetic data generation completed.")
print(f"Events: {len(events):,} -> {EVENTS_FILE}")
print(f"Quotes: {len(quotes):,} -> {QUOTES_FILE}")
print(f"Shipments: {len(shipments):,} -> {SHIPMENTS_FILE}")
print("All generated data is fictional and intended for portfolio analysis.")
