"""API authorization and validation tests; fixtures are not company evidence."""
import unittest
from fastapi import FastAPI, HTTPException, Header
from fastapi.testclient import TestClient
from research.monthly_api import mount_monthly_api

def test_permit(*roles):
    def role(x_test_role:str=Header(default="")):
        if not x_test_role:
            raise HTTPException(401)
        if x_test_role not in roles:
            raise HTTPException(403)
        return {"role":x_test_role}
    return role

class MonthlyApiTests(unittest.TestCase):
    def setUp(self):
        app=FastAPI()
        mount_monthly_api(app,test_permit)
        self.c=TestClient(app)
        self.admin={"X-Test-Role":"admin"}
        self.body={"confirmation":"AUTHORIZED COMPANY ATTESTED MONTHLY PILOT",
          "cohort_frozen_before_evaluation":True,
          "rows":[{"sku":"TEST-A#","month":f"2020-{m:02d}",
            "qty_kg":10,"month_complete":True} for m in range(1,13)]}

    def test_permissions(self):
        p="/v1/research/monthly/backtest"
        self.assertEqual(self.c.post(p,json=self.body).status_code,401)
        self.assertEqual(self.c.post(p,json=self.body,headers={"X-Test-Role":"sales"}).status_code,403)
        r=self.c.post(p,json=self.body,headers=self.admin)
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(len(r.json()["predictions"]),20)
        self.assertFalse(r.json()["persisted"])
        self.assertFalse(r.json()["scientific_validation"])

    def test_incomplete_and_zero(self):
        p="/v1/research/monthly/backtest"
        self.body["rows"][0]["qty_kg"]=0
        self.assertEqual(self.c.post(p,json=self.body,headers=self.admin).status_code,422)
        self.body["rows"][0]["zero_verified"]=True
        self.assertEqual(self.c.post(p,json=self.body,headers=self.admin).status_code,200)
        self.body["rows"][0]["month_complete"]=False
        self.assertEqual(self.c.post(p,json=self.body,headers=self.admin).status_code,422)

    def test_inventory_permissions(self):
        p="/v1/research/monthly/inventory"
        body={"demand_over_protection_period_kg":100,"safety_stock_kg":20,
              "on_hand_kg":80,"confirmed_inbound_kg":0,"backorders_kg":0,"pack_size_kg":10}
        self.assertEqual(self.c.post(p,json=body,headers={"X-Test-Role":"technical"}).status_code,403)
        r=self.c.post(p,json=body,headers={"X-Test-Role":"gudang"})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()["suggested_order_kg"],40)
        self.assertFalse(r.json()["auto_reorder"])
