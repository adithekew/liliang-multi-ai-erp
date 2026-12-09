"""Offline monthly forecasting for ERP research. No company data embedded.
Input: explicit completed monthly SKU observations; no missing-month imputation.
This module is isolated from weekly operational forecasting and purchasing.
"""
import csv
import math
import re
from collections import defaultdict
from research.private_demand_training import solve_ridge

MODELS = ("C1 Naive", "C2 MA4", "C3 SES", "C4 Ridge AR4", "D1 Pooled Ridge AR4")

def read_monthly(path):
    groups = defaultdict(dict)
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"sku", "month", "qty_kg", "month_complete", "source_status"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Missing monthly input fields")
        for row in reader:
            sku = row["sku"].strip().upper()
            if not re.fullmatch(r"[A-Z0-9][A-Z0-9._/#-]{2,79}", sku):
                raise ValueError("Invalid SKU")
            m = row["month"]
            if not re.fullmatch(r"[0-9]{4}-(0[1-9]|1[0-2])", m):
                raise ValueError("Expected YYYY-MM")
            if row["month_complete"] != "YES":
                raise ValueError("Incomplete month; do not impute")
            if row["source_status"] not in {"COMPANY_ATTESTED", "FINANCE_VERIFIED"}:
                raise ValueError("Unsupported source classification")
            qty = float(row["qty_kg"])
            if not math.isfinite(qty) or qty < 0:
                raise ValueError("Invalid quantity")
            if m in groups[sku]:
                raise ValueError("Duplicate SKU-month")
            groups[sku][m] = (qty, row["source_status"])
    if not groups:
        raise ValueError("No observations")
    return dict(groups)

def month_index(m):
    year, month = map(int, m.split("-"))
    return year * 12 + month - 1

def validate_panel(groups):
    months = sorted(next(iter(groups.values())))
    if len(months) < 12:
        raise ValueError("Monthly pilot requires at least 12 explicit months")
    if any(month_index(b) - month_index(a) != 1 for a,b in zip(months,months[1:])):
        raise ValueError("Noncontiguous months")
    for sku, values in groups.items():
        if sorted(values) != months:
            raise ValueError("Unbalanced panel; missing months are not zero")
        if any(not math.isfinite(q) or q < 0 for q,_ in values.values()):
            raise ValueError("Invalid monthly quantity")
    return months

def _features(y, scale):
    return [[1.] + [y[t-j]/scale for j in range(1,5)] for t in range(4,len(y))]

def _scale(y):
    return max(1., sum(y)/len(y))

def _predict(y, scale, weights):
    return max(0., scale * sum(a*b for a,b in zip([1.]+[y[-j]/scale for j in range(1,5)],weights)))

def forecast(y):
    if len(y)<8:
        raise ValueError("At least eight training months")
    s=y[0]
    for v in y[1:]:
        s=.3*v+.7*s
    scale=_scale(y)
    weights=solve_ridge(_features(y,scale),[v/scale for v in y[4:]],lam=.05)
    return [y[-1],sum(y[-4:])/4,s,_predict(y,scale,weights)]

def pooled(history):
    X=[]; Y=[]; scales={}
    for sku,y in history.items():
        scale=_scale(y); scales[sku]=scale
        X.extend(_features(y,scale)); Y.extend(v/scale for v in y[4:])
    weights=solve_ridge(X,Y,lam=.05)
    return {k:_predict(y,scales[k],weights) for k,y in history.items()}

def metrics(pairs):
    if not pairs:
        raise ValueError("No evaluation observations")
    n=len(pairs); total=sum(a for a,p in pairs)
    err=[p-a for a,p in pairs]
    return {"n":n,"mae":sum(abs(e) for e in err)/n,
            "rmse":math.sqrt(sum(e*e for e in err)/n),
            "wmape":100*sum(abs(e) for e in err)/total if total else None,
            "bias":100*sum(err)/total if total else None}

def backtest(groups, initial=8):
    months=validate_panel(groups)
    if initial<8 or len(months)-initial<4:
        raise ValueError("Need >=8 training and >=4 evaluation months")
    series={k:[v[m][0] for m in months] for k,v in sorted(groups.items())}
    # Cohort selection is external and must be frozen using training data only.
    records=[]
    for t in range(initial,len(months)):
        history={k:v[:t] for k,v in series.items()}
        pp=pooled(history)
        for k,y in history.items():
            for model,p in zip(MODELS,forecast(y)+[pp[k]]):
                records.append({"sku":k,"month":months[t],"model":model,
                                "actual":series[k][t],"prediction":p})
    return {"classification":"EXPLORATORY_MONTHLY_RECORDED_SALES",
            "all_rows_declared_finance_verified":all(s=="FINANCE_VERIFIED" for v in groups.values() for _,s in v.values()),
            "scientific_validation":False,"auto_reorder":False,"auto_deploy":False,
            "initial_training_months":initial,"test_months":months[initial:],
            "metrics":{m:metrics([(r["actual"],r["prediction"]) for r in records if r["model"]==m]) for m in MODELS},
            "predictions":records,
            "limitations":["Recorded sales may differ from unconstrained demand.",
                           "Explicit zero requires documentary evidence; completeness and Finance declarations require human review.",
                           "D1 is a post-hoc diagnostic, not independent validation."]}

def main():
    import argparse, json
    from pathlib import Path
    p=argparse.ArgumentParser()
    p.add_argument("--monthly-csv",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--initial",type=int,default=8)
    args=p.parse_args()
    dest=Path(args.output).expanduser().resolve()
    if any((parent/".git").exists() for parent in (dest,*dest.parents)):
        raise ValueError("Keep company results outside source control")
    report=backtest(read_monthly(args.monthly_csv),args.initial)
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("x",encoding="utf-8") as f:
        json.dump(report,f,indent=2)
    print("Exploratory report written; no deployment or purchasing action.")

if __name__=="__main__":
    main()
