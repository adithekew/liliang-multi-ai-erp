"""Isolated application-level smoke tests. Test fixtures are NOT research data.
Run only with an empty local CI database; never point this script at a live ERP.
"""
import os
import secrets
import tempfile
from contextlib import closing
from pathlib import Path
from urllib.parse import urlsplit

def run():
    url=os.environ.get("MONTHLY_TEST_DATABASE_URL","")
    if url:
        u=urlsplit(url)
        if u.hostname not in ("localhost","127.0.0.1") or u.path!="/monthly_ci" or u.scheme not in ("postgres","postgresql"):
            raise RuntimeError("Only dedicated loopback monthly_ci PostgreSQL is permitted")
    with tempfile.TemporaryDirectory(prefix="monthly-uat-") as temp:
        os.environ.pop("DATABASE_URL",None)
        if url:
            os.environ["DATABASE_URL"]=url
        os.environ.update(APP_ENV="pilot",DATABASE_PATH=str(Path(temp)/"smoke.db"),
                          ADMIN_EMAIL="monthly-admin@test.invalid",
                          ADMIN_PASSWORD=secrets.token_urlsafe(24),
                          SECRET_KEY=secrets.token_urlsafe(48),MONTHLY_HISTORY_ENABLED="1")
        from app import app,ADMIN_EMAIL,ADMIN_PASSWORD
        from persistence import connect,engine_name
        from fastapi.testclient import TestClient
        with TestClient(app) as c:
            def login(email,password):
                r=c.post("/v1/auth/login",json={"email":email,"password":password})
                assert r.status_code==200,("login",r.status_code)
                return {"Authorization":"Bearer "+r.json()["access_token"]}
            a=login(ADMIN_EMAIL,ADMIN_PASSWORD)
            roles={"admin":a}
            for role in ("manager","technical","sales","gudang"):
                pw=secrets.token_urlsafe(24)
                email=f"monthly-{role}@test.invalid"
                r=c.post("/v1/users",headers=a,json={"email":email,"password":pw,"role":role,"name":"CI "+role})
                assert r.status_code==201,("create user",role,r.status_code)
                roles[role]=login(email,pw)
            def call(path,role=None,body=None):
                h=roles[role] if role else {}
                return c.get(path,headers=h) if body is None else c.post(path,headers=h,json=body)
            p="/v1/research/monthly/"
            data={"confirmation":"AUTHORIZED COMPANY ATTESTED MONTHLY PILOT","cohort_frozen_before_evaluation":True,
                  "rows":[{"sku":"CI-ONLY#","month":f"2020-{m:02d}","qty_kg":10+m,"month_complete":True}
                          for m in range(1,13)]}
            inventory={"demand_over_protection_period_kg":100,"safety_stock_kg":20,"on_hand_kg":80,
                       "confirmed_inbound_kg":0,"backorders_kg":0,"pack_size_kg":10}
            assert call(p+"backtest",body=data).status_code==401
            assert call(p+"inventory",body=inventory).status_code==401
            assert call(p+"history").status_code==401
            with closing(connect()) as db:
                before=db.execute("SELECT sku,stock FROM products ORDER BY sku").fetchall()
                before=[dict(row) for row in before]
                count_before=db.execute("SELECT COUNT(*) AS n FROM monthly_research_history").fetchone()["n"]
            assert count_before==0,"Dedicated empty test database required"
            for role in roles:
                r=call(p+"backtest",role,data)
                allowed=role in ("admin","manager","technical")
                assert r.status_code==(200 if allowed else 403),(role,"backtest",r.status_code)
                if allowed:
                    result=r.json()
                    assert len(result["predictions"])==20
                    assert result["aggregate_history_saved"] is False
                    assert result["scientific_validation"] is False
                    assert len(result["provenance"]["engine_sha256"])==64
                r=call(p+"inventory",role,inventory)
                assert r.status_code==(200 if role in ("admin","manager","gudang") else 403),(role,"inventory",r.status_code)
                if r.status_code==200:
                    assert r.json()["suggested_order_kg"]==40
                    assert r.json()["auto_reorder"] is False
            save={**data,"save_aggregate_history":True,"source_ref":"CI-REGISTER-001"}
            assert call(p+"backtest","technical",save).status_code==403
            result=call(p+"backtest","manager",save)
            assert result.status_code==200,result.status_code
            assert result.json()["aggregate_history_saved"] is True
            for role in roles:
                r=call(p+"history",role)
                assert r.status_code==(200 if role in ("admin","manager") else 403),(role,"history",r.status_code)
                if r.status_code==200:
                    assert len(r.json()["rows"])==1
                    assert "CI-ONLY#" not in r.text and '"predictions"' not in r.text
            missing={**data,"rows":data["rows"][:-1]}
            assert call(p+"backtest","admin",missing).status_code==422
            page=c.get("/inventory/monthly-research")
            assert page.status_code==200 and "Monthly Research Lab" in page.text
            assert "no-store" in page.headers["Cache-Control"]
            assert "frame-ancestors 'none'" in page.headers["Content-Security-Policy"]
            with closing(connect()) as db:
                after=[dict(row) for row in db.execute("SELECT sku,stock FROM products ORDER BY sku").fetchall()]
                assert before==after,"Inventory recommendation must not alter stock"
                n=db.execute("SELECT COUNT(*) AS n FROM transaction_events WHERE action=?",("MONTHLY_AGGREGATE_HISTORY_SAVED",)).fetchone()["n"]
                assert n==1,"History save must emit an audit event"
            assert c.post("/v1/auth/logout",headers=a).status_code==200
            assert call(p+"history","admin").status_code==401
            print("PASS:",engine_name(),"mounted API; five roles; history; audit; no stock changes; logout; HTML headers")
if __name__=="__main__":
    run()
