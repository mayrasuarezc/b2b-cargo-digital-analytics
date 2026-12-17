from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parents[1]; data=root/"data"/"synthetic_events.csv"; out=root/"outputs"; out.mkdir(exist_ok=True)
if not data.exists(): raise SystemExit("Run py scripts/generate_synthetic_data.py first.")
df=pd.read_csv(data)
print("\nDATA QUALITY")
print("Rows:",len(df),"Exact duplicate rows:",int(df.duplicated().sum()))
for c in ["event_timestamp","event_name","user_id","session_id","site_environment"]: print("Missing",c,int(df[c].isna().sum()))
print("\nEVENT COUNTS\n",df.event_name.value_counts().to_string())
sets=df.groupby("session_id").event_name.agg(set)
funnel=[]
for ev in ["quote_start","quote_step_complete","quote_submit"]:
    funnel.append({"funnel_event":ev,"sessions":int(sets.apply(lambda s:ev in s).sum())})
f=pd.DataFrame(funnel); starts=f.loc[f.funnel_event=="quote_start","sessions"].iloc[0]; f["conversion_from_quote_start"]=f.sessions/starts if starts else 0
f.to_csv(out/"funnel_summary.csv",index=False)
df.groupby(["event_date","event_name"]).size().reset_index(name="event_count").to_csv(out/"daily_metrics.csv",index=False)
pd.DataFrame([{"check":"exact_duplicate_rows","issue_count":int(df.duplicated().sum())},{"check":"missing_event_name","issue_count":int(df.event_name.isna().sum())},{"check":"missing_user_id","issue_count":int(df.user_id.isna().sum())},{"check":"missing_session_id","issue_count":int(df.session_id.isna().sum())}]).to_csv(out/"event_quality_checks.csv",index=False)
print("\nSESSION FUNNEL\n",f.to_string(index=False)); print("\nOutputs:",out)
