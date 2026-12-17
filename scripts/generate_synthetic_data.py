import csv, random
from datetime import datetime, timedelta, timezone
from pathlib import Path
random.seed(42)
root=Path(__file__).resolve().parents[1]
out=root/"data"/"synthetic_events.csv"; out.parent.mkdir(exist_ok=True)
fields=["event_timestamp","event_date","event_name","user_id","session_id","device_category","traffic_source","page_type","origin_country","destination_country","service_type","cargo_category","weight_band","step_number","error_type","site_environment"]
origins=["Netherlands","France","Spain","Germany","United Kingdom"]
destinations=["United States","Peru","Singapore","Japan","Brazil"]
services=["standard","priority","temperature_control"]
cargoes=["general","perishable","pharmaceutical","electronics"]
sources=["organic_search","direct","paid_search","referral","email"]
devices=["desktop","mobile","tablet"]
rows=[]; base=datetime.now(timezone.utc)-timedelta(days=29)
def add(ts,event,user,sess,device,source,**kw):
    rows.append({"event_timestamp":ts.isoformat(),"event_date":ts.date().isoformat(),"event_name":event,"user_id":user,"session_id":sess,"device_category":device,"traffic_source":source,"page_type":kw.get("page_type","home"),"origin_country":kw.get("origin_country",""),"destination_country":kw.get("destination_country",""),"service_type":kw.get("service_type",""),"cargo_category":kw.get("cargo_category",""),"weight_band":kw.get("weight_band",""),"step_number":kw.get("step_number",""),"error_type":kw.get("error_type",""),"site_environment":"synthetic_dataset"})
for n in range(1,501):
    user=f"user_{n:04d}"; device=random.choices(devices,[.62,.32,.06])[0]; source=random.choice(sources)
    for sn in range(1,random.choices([2,3,4],[.68,.25,.07])[0]):
        ts=base+timedelta(days=random.randint(0,29),hours=random.randint(0,23),minutes=random.randint(0,59)); sess=f"{user}_session_{sn}"
        add(ts,"page_view",user,sess,device,source)
        if random.random()<.48:add(ts+timedelta(minutes=1),"cta_click",user,sess,device,source)
        if random.random()<.22:add(ts+timedelta(minutes=2),"select_service",user,sess,device,source,service_type=random.choice(services))
        if random.random()<.14:add(ts+timedelta(minutes=3),"shipment_track",user,sess,device,source)
        if random.random()<.32:
            origin,dest,service=random.choice(origins),random.choice(destinations),random.choice(services); cat=random.choice(cargoes); band=random.choice(["under_100kg","100_999kg","1000kg_plus"])
            add(ts+timedelta(minutes=4),"quote_start",user,sess,device,source,origin_country=origin,destination_country=dest,service_type=service)
            add(ts+timedelta(minutes=5),"quote_step_complete",user,sess,device,source,step_number=1,origin_country=origin,destination_country=dest,service_type=service)
            if random.random()<.82:
                add(ts+timedelta(minutes=6),"quote_step_complete",user,sess,device,source,step_number=2,cargo_category=cat,weight_band=band)
                if random.random()<.72:add(ts+timedelta(minutes=7),"quote_submit",user,sess,device,source,origin_country=origin,destination_country=dest,service_type=service,cargo_category=cat,weight_band=band)
            elif random.random()<.25:add(ts+timedelta(minutes=5,seconds=30),"form_error",user,sess,device,source,error_type="validation_error")
rows.sort(key=lambda x:x["event_timestamp"])
with out.open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
print(f"Created {len(rows):,} synthetic events: {out}")
