"""Opt-in aggregate research history; raw sales and predictions are never stored here."""
import hashlib
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

MODEL_VERSION="monthly-ar4-ses-v1"
CONFIG={"horizon_months":1,"window":"expanding","ma_window":4,"ses_alpha":0.3,
        "ridge_lags":4,"ridge_lambda":0.05,"pooled_role":"post_hoc_diagnostic"}

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)

def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()

def code_digest():
    folder=Path(__file__).resolve().parent
    return digest({name:hashlib.sha256((folder/name).read_bytes()).hexdigest()
                   for name in ("monthly_forecast.py","private_demand_training.py")})

def provenance(rows,initial,report):
    normalized=sorted(rows,key=lambda r:(r["sku"],r["month"]))
    return {"model_version":MODEL_VERSION,"engine_sha256":code_digest(),
            "dataset_sha256":digest(normalized),"config_sha256":digest({**CONFIG,"initial":initial}),
            "result_sha256":digest(report),"configuration":{**CONFIG,"initial":initial},
            "sku_count":len({r["sku"] for r in normalized}),"observation_count":len(normalized),
            "created_at_utc":datetime.now(timezone.utc).isoformat()}

def enabled():
    return os.getenv("MONTHLY_HISTORY_ENABLED","0")=="1"

def install_history_schema(db):
    db.execute("""CREATE TABLE IF NOT EXISTS monthly_research_history (
        run_id TEXT PRIMARY KEY, actor_id INTEGER NOT NULL, created_at TEXT NOT NULL,
        source_ref TEXT NOT NULL, model_version TEXT NOT NULL, engine_sha256 TEXT NOT NULL,
        dataset_sha256 TEXT NOT NULL, config_sha256 TEXT NOT NULL, result_sha256 TEXT NOT NULL,
        sku_count INTEGER NOT NULL, observation_count INTEGER NOT NULL,
        configuration_json TEXT NOT NULL, metrics_json TEXT NOT NULL,
        classification TEXT NOT NULL)""")

def save_history(db,actor_id,source_ref,meta,report):
    run_id=uuid.uuid4().hex
    db.execute("""INSERT INTO monthly_research_history
      (run_id,actor_id,created_at,source_ref,model_version,engine_sha256,dataset_sha256,
       config_sha256,result_sha256,sku_count,observation_count,configuration_json,metrics_json,classification)
      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
      (run_id,actor_id,meta["created_at_utc"],source_ref,meta["model_version"],meta["engine_sha256"],
       meta["dataset_sha256"],meta["config_sha256"],meta["result_sha256"],meta["sku_count"],
       meta["observation_count"],canonical(meta["configuration"]),canonical(report["metrics"]),
       "COMPANY_ATTESTED_EXPLORATORY"))
    return run_id

def list_history(db):
    rows=db.execute("""SELECT run_id,actor_id,created_at,source_ref,model_version,
      engine_sha256,dataset_sha256,config_sha256,result_sha256,sku_count,
      observation_count,configuration_json,metrics_json,classification
      FROM monthly_research_history ORDER BY created_at DESC,run_id DESC LIMIT 100""").fetchall()
    result=[]
    for row in rows:
        item=dict(row)
        item["configuration"]=json.loads(item.pop("configuration_json"))
        item["metrics"]=json.loads(item.pop("metrics_json"))
        result.append(item)
    return result
