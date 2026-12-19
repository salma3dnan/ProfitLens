
"""Reproduce functional checks using the real local Dominick's CSV.
No raw data is written to git; small temporary synthetic fixtures test error handling.
Run: python tests/verify_dashboard.py
"""
from pathlib import Path
import json, math, tempfile, shutil, time, gc
import pandas as pd
import numpy as np
from streamlit.testing.v1 import AppTest
import streamlit as st
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data/cleaned_data.csv"
REPORT=ROOT/"data/dashboard_test_results.json"
PAGES={"Overview":3,"Products":3,"Weekly trends":1,"Promotions":2,"Stores":3,"Data":0}
results=[]
def pass_check(name, detail):
    results.append({"test":name,"status":"PASS","detail":str(detail)})
    print("PASS",name,detail,flush=True)
def clean(at):
    assert len(at.exception)==0, [e.message for e in at.exception]
    assert len(at.error)==0, [e.value for e in at.error]
    return at
def expected(df):
    sales=df.sales.sum(); gp=df.gross_profit.sum()
    def compact(n,prefix=""): return f"{prefix}{n/1_000_000:,.2f}M" if abs(n)>=1_000_000 else f"{prefix}{n:,.0f}"
    return {"Estimated sales":compact(sales,"$"),"Estimated gross profit":compact(gp,"$"),
            "Gross margin":f"{gp/sales:.2%}" if sales else "N/A",
            "Units sold":compact(df.move.sum()),
            "Loss-making records":f"{df.gross_profit.lt(0).mean():.2%}"}
def check_cards(at, frame):
    cards={m.label:m.value for m in at.metric}
    assert cards==expected(frame),(cards,expected(frame))
def page(at,name):
    at.radio(key="analytics_nav").set_value(name)
    start=time.perf_counter()
    clean(at.run())
    return round(time.perf_counter()-start,2)
def enter_analytics(app_file, timeout=120):
    at = AppTest.from_file(str(app_file), default_timeout=timeout).run()
    assert not at.exception, [e.message for e in at.exception]
    at.radio(key="section").set_value("Analytics")
    return at.run()

def run():
    assert DATA.exists(), "Run preprocessing first."
    d=pd.read_csv(DATA,usecols=["category","promotion","store","week","move","sales","gross_profit"])
    assert len(d)==1921794
    assert math.isclose(d.sales.sum(),87685037.81666663,rel_tol=1e-11)
    assert math.isclose(d.gross_profit.sum(),15972087.644460252,rel_tol=1e-11)
    start=time.perf_counter()
    at=clean(enter_analytics(ROOT/"app.py"))
    elapsed=round(time.perf_counter()-start,2)
    check_cards(at,d)
    pass_check("Real full-data KPI totals",expected(d))
    pass_check("First app load",f"{elapsed} seconds (local test, excludes browser rendering)")
    for name,charts in PAGES.items():
        sec=page(at,name)
        assert len(at.get("plotly_chart"))==charts,(name,len(at.get("plotly_chart")))
        if name!="Data": check_cards(at,d)
        else:
            assert len(at.dataframe)==1 and len(at.get("download_button"))==1
            want=d.groupby(["week","category"],observed=True).agg(sales=("sales","sum"),gross_profit=("gross_profit","sum"),units=("move","sum"),records=("sales","size")).reset_index()
            want["observed_weeks"]=1; want["margin"]=want.gross_profit/want.sales
            got=at.dataframe[0].value.copy()
            pd.testing.assert_frame_equal(got.reset_index(drop=True),want.reset_index(drop=True),check_dtype=False,check_categorical=False,rtol=1e-10,atol=1e-8)
        pass_check(f"Real data page: {name}",f"{charts} Plotly charts; {sec}s backend rerun")
    selected=d[d.week.between(91,399)&d.category.eq("Oatmeal")&d.promotion.eq("Price reduction")&d.store.isin([5,10])]
    assert not selected.empty
    at.slider(key="f_week").set_value((91,399))
    at.multiselect(key="f_category").set_value(["Oatmeal"])
    at.multiselect(key="f_promotion").set_value(["Price reduction"])
    at.multiselect(key="f_store").set_value([5,10])
    page(at,"Overview"); check_cards(at,selected)
    pass_check("Combined week/category/promotion/store filters",f"{len(selected)} records; {expected(selected)}")
    for name,charts in PAGES.items():
        page(at,name)
        if name=="Products":
            next(w for w in at.slider if w.label=="Minimum records per product").set_value(1)
            clean(at.run())
        if name!="Data": check_cards(at,selected)
        assert len(at.get("plotly_chart"))==charts,(name,len(at.get("plotly_chart")))
    pass_check("Six pages under combined filters","all pages rendered correctly")
    at.radio(key="section").set_value("About"); clean(at.run())
    at.radio(key="section").set_value("Analytics"); clean(at.run())
    page(at,"Overview"); check_cards(at,selected)
    pass_check("Navigation preserves analytics filters","About to Analytics retains selected records")
    at.multiselect(key="f_category").set_value([])
    at.run(); assert not at.exception and any("No records" in v.value for v in at.warning)
    pass_check("Empty selection","friendly warning")
    next(b for b in at.button if b.label=="Reset filters").click()
    page(at,"Overview"); check_cards(at,d)
    pass_check("Reset filters","all full-data KPI totals restored")
    at.checkbox(key="f_common_weeks").set_value(True)
    page(at,"Overview")
    both_weeks=d.groupby("week").category.nunique()
    both_weeks=both_weeks[both_weeks.eq(2)].index
    common=d[d.week.isin(both_weeks)]
    check_cards(at,common)
    pass_check("Like-for-like category comparison",f"{len(both_weeks)} common weeks; {len(common)} rows")
    next(b for b in at.button if b.label=="Reset filters").click()
    page(at,"Weekly trends")
    next(w for w in at.radio if w.label=="Measure").set_value("gross_profit")
    next(w for w in at.slider if w.label=="Rolling average (weeks)").set_value(13)
    clean(at.run()); assert len(at.get("plotly_chart"))==1
    pass_check("Weekly measure and rolling average","gross profit with 13-week control")
    page(at,"Stores")
    w=next(w for w in at.slider if w.label=="Minimum observed weeks per store")
    w.set_value(w.max); clean(at.run()); assert len(at.get("plotly_chart"))==3
    pass_check("Store reporting coverage control","maximum observed-week threshold")
    # Restrict to a real group smaller than the product minimum of 200 records.
    small=d.groupby(["week","category","promotion","store"],observed=True).size()
    week,cat,promo,store=small[small.between(1,5)].index[0]
    at.slider(key="f_week").set_value((int(week),int(week)))
    at.multiselect(key="f_category").set_value([cat])
    at.multiselect(key="f_promotion").set_value([promo])
    at.multiselect(key="f_store").set_value([int(store)])
    page(at,"Products"); next(w for w in at.slider if w.label=="Minimum records per product").set_value(200)
    at.run(); assert not at.exception and any("No product" in w.value for w in at.warning)
    pass_check("Product minimum-record threshold","friendly warning for narrow real selection")
    del d, at, selected, common; gc.collect(); st.cache_data.clear()
    with tempfile.TemporaryDirectory() as folder:
        temp=Path(folder); app=temp/"app.py"; shutil.copy2(ROOT/"app.py",app)
        (temp/"data").mkdir()
        empty=enter_analytics(app, 60)
        assert not empty.exception and len(empty.info)>0
        pass_check("Missing local file","setup guidance shown")
        csv=temp/"data/cleaned_data.csv"; csv.write_text("week,category\n1,Oatmeal\n")
        bad=enter_analytics(app, 60)
        assert not bad.exception and any("missing columns" in e.value for e in bad.error)
        pass_check("Missing required column","clear validation message")
        fixture=pd.DataFrame({"upc":["100","101"],"store":[1,2],"week":[1,1],"move":[5,4],
            "product":["TEST A","TEST B"],"size":["1","1"],"category":["Oatmeal","Paper towels"],
            "promotion":["No code","Bonus buy"],"sales":[10.0,8.0],"gross_profit":[2.0,1.0]})
        fixture.to_csv(csv,index=False)
        synthetic=clean(enter_analytics(app, 60))
        check_cards(synthetic,fixture)
        time.sleep(1.05); fixture.loc[0,"sales"]=30.0; fixture.loc[0,"gross_profit"]=6.0
        fixture.to_csv(csv,index=False)
        clean(synthetic.run()); check_cards(synthetic,fixture)
        pass_check("Regenerated CSV cache invalidation","temporary synthetic file, refreshed totals")
    print("ALL CHECKS PASSED",len(results),flush=True)
if __name__=="__main__":
    try: run()
    finally: REPORT.write_text(json.dumps(results,indent=2),encoding="utf-8")
