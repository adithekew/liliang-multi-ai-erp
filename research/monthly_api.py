"""Authenticated research preview; optional aggregate history, no purchasing actions."""
from typing import Literal
from collections import defaultdict
from contextlib import closing
from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from research.monthly_forecast import backtest
from research.inventory_decision import recommendation
from research.monthly_history import enabled, provenance, save_history, list_history

class MonthRow(BaseModel):
    model_config=ConfigDict(extra="forbid",allow_inf_nan=False)
    sku:str=Field(pattern=r"^[A-Z0-9][A-Z0-9._/#-]{2,79}$")
    month:str=Field(pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$")
    qty_kg:float=Field(ge=0,le=1e8)
    month_complete:Literal[True]
    zero_verified:bool=False

class MonthlyRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    confirmation:Literal["AUTHORIZED COMPANY ATTESTED MONTHLY PILOT"]
    cohort_frozen_before_evaluation:Literal[True]
    initial:int=Field(default=8,ge=8,le=116)
    save_aggregate_history:bool=False
    source_ref:str|None=Field(default=None,pattern=r"^[A-Z0-9][A-Z0-9._/-]{7,79}$")
    rows:list[MonthRow]=Field(min_length=12,max_length=6000)

class InventoryRequest(BaseModel):
    model_config=ConfigDict(extra="forbid",allow_inf_nan=False)
    demand_over_protection_period_kg:float=Field(ge=0,le=1e8)
    safety_stock_kg:float=Field(ge=0,le=1e8)
    on_hand_kg:float=Field(ge=0,le=1e8)
    confirmed_inbound_kg:float=Field(ge=0,le=1e8)
    backorders_kg:float=Field(ge=0,le=1e8)
    pack_size_kg:float=Field(gt=0,le=1e8)
    minimum_order_kg:float=Field(default=0,ge=0,le=1e8)

def mount_monthly_api(app,permit,connect=None,audit=None):
    allowed=permit("admin","manager","technical")
    @app.get("/v1/research/monthly/status")
    def status(u=Depends(allowed)):
        return {"classification":"RESEARCH_PREVIEW","stored_data":False,
                "scientific_validation":False,"auto_reorder":False,
                "min_months":12,"max_skus":50,"aggregate_history_enabled":bool(connect and enabled()),
                "notice":"Use authorized complete SKU-month observations; no customer data. June and zero quantities require reconciliation."}

    @app.post("/v1/research/monthly/backtest")
    def run(data:MonthlyRequest,u=Depends(allowed)):
        if data.save_aggregate_history:
            if u["role"] not in {"admin","manager"}:
                raise HTTPException(403,"Only admin or manager may save aggregate history")
            if not connect or not enabled():
                raise HTTPException(409,"Aggregate history is disabled")
            if not data.source_ref:
                raise HTTPException(422,"Authorized non-PII source register reference required")
        groups=defaultdict(dict)
        for row in data.rows:
            if row.month in groups[row.sku]:
                raise HTTPException(422,"Duplicate SKU-month")
            if row.qty_kg==0 and not row.zero_verified:
                raise HTTPException(422,"Zero observations require explicit verification")
            groups[row.sku][row.month]=(row.qty_kg,"COMPANY_ATTESTED")
        if len(groups)>50 or any(len(v)>120 for v in groups.values()):
            raise HTTPException(422,"Panel exceeds preview limits")
        try:
            report=backtest(groups,data.initial)
        except ValueError as e:
            raise HTTPException(422,str(e)) from None
        meta=provenance([row.model_dump() for row in data.rows],data.initial,report)
        report["provenance"]=meta
        report["persisted"]=False
        report["aggregate_history_saved"]=False
        if data.save_aggregate_history:
            with closing(connect()) as db:
                with db:
                    run_id=save_history(db,u["id"],data.source_ref,meta,report)
                    if audit:
                        audit(db,u,"MONTHLY_AGGREGATE_HISTORY_SAVED","monthly_research",0,
                              after={"run_id":run_id,"model_version":meta["model_version"]})
            report["aggregate_history_saved"]=True
            report["run_id"]=run_id
        return report

    @app.get("/v1/research/monthly/history")
    def history(u=Depends(permit("admin","manager"))):
        if not connect or not enabled():
            raise HTTPException(409,"Aggregate history is disabled")
        with closing(connect()) as db:
            return {"rows":list_history(db),"limit":100,"raw_data_stored":False,
                    "scientific_validation":False}

    @app.post("/v1/research/monthly/inventory")
    def inventory(data:InventoryRequest,u=Depends(permit("admin","manager","gudang"))):
        try:
            return recommendation(**data.model_dump())
        except (ValueError,OverflowError) as e:
            raise HTTPException(422,str(e)) from None
