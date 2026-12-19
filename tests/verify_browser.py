
"""Local browser smoke test. Requires playwright and installed Edge.
Run from project root; never opens a signed-in browser profile."""
from pathlib import Path
import sys, subprocess, time, tempfile, json, urllib.request
from playwright.sync_api import sync_playwright, expect
import pandas as pd
import psutil
ROOT=Path.cwd(); OUT=ROOT/"screenshots"; OUT.mkdir(exist_ok=True)
PORT=8517; URL=f"http://127.0.0.1:{PORT}"
edge=Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
pages=[
("Overview","Business performance overview",3,"01-overview.png"),
("Products","Product performance",3,"02-products.png"),
("Weekly trends","Sales and gross profit over time",1,"03-weekly-trends.png"),
("Promotions","Promotions and profitability",2,"04-promotions.png"),
("Stores","Store performance",3,"05-stores.png"),
("Data","Filtered data",0,"06-aggregated-data.png")]
checks=[]
with tempfile.TemporaryDirectory() as temp:
    log=ROOT/"data/browser_server.log"
    with log.open("w",encoding="utf-8") as f:
        proc=subprocess.Popen([sys.executable,"-m","streamlit","run","app.py","--server.headless=true",f"--server.port={PORT}","--server.address=127.0.0.1"],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
    try:
        for i in range(60):
            try:
                urllib.request.urlopen(URL+"/_stcore/health",timeout=1).close(); break
            except Exception: time.sleep(.5)
        else: raise RuntimeError(log.read_text(encoding="utf-8",errors="replace"))
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=str(edge),headless=True)
            context=browser.new_context(viewport={"width":1366,"height":900},accept_downloads=True,device_scale_factor=1)
            page=context.new_page()
            page_errors=[]
            page.on("pageerror",lambda exc:page_errors.append(str(exc)))
            page.goto(URL,wait_until="domcontentloaded")
            nav=page.locator(".st-key-analysisnav")
            def capture(filename):
                # Streamlit scrolls its main pane, not document.body. Enlarge the
                # viewport briefly so the actual complete view is documented.
                page.evaluate("() => {const m=document.querySelector('[data-testid=stMain]'); if(m) m.scrollTop=0;}")
                full_h=page.evaluate("() => Math.max(900, document.querySelector('[data-testid=stMain]')?.scrollHeight || 0)")
                page.set_viewport_size({"width":1366,"height":min(5000,int(full_h)+50)})
                page.wait_for_timeout(450)
                page.screenshot(path=str(OUT/filename),full_page=True)
                page.set_viewport_size({"width":1366,"height":900})
                page.wait_for_timeout(250)
            expect(page.locator(".pl-hero-copy")).to_be_visible(timeout=60000)
            video=page.locator(".st-key-hero video")
            expect(video).to_be_visible(timeout=30000)
            page.wait_for_function("() => {const v=document.querySelector('.st-key-hero video');return v && v.readyState >= 2 && v.muted && !v.paused && v.currentTime > 0.15;}",timeout=45000)
            page.wait_for_function("() => ['Barlow Condensed','Space Grotesk','Archivo'].every(name=>[...document.fonts].some(f=>f.family===name && f.status==='loaded'))",timeout=15000)
            page.wait_for_timeout(400)
            capture("00-landing.png")
            print("Landing video and fonts verified",flush=True)
            page.get_by_role("button",name="Explore analytics →",exact=True).click()
            def ready(name,heading,charts):
                expect(page.get_by_role("heading",name=heading,exact=True)).to_be_visible(timeout=60000)
                expect(page.locator('[data-testid="stPlotlyChart"]')).to_have_count(charts,timeout=60000)
                if charts:
                    expect(page.locator('.js-plotly-plot')).to_have_count(charts,timeout=60000)
                    for value in page.locator('[data-testid="stMetricValue"]').all():
                        assert value.evaluate("(el) => el.scrollWidth <= el.clientWidth + 2"),"Truncated KPI value"
                page.wait_for_timeout(700)
                assert not page.locator('[data-testid="stException"]').count(),page.locator('[data-testid="stException"]').all_text_contents()
            for name,heading,charts,filename in pages:
                if name!="Overview": nav.get_by_text(name,exact=True).click()
                ready(name,heading,charts)
                # Capture only aggregate views; never open the raw-record preview.
                capture(filename)
                checks.append({"page":name,"plotly_charts":charts,"status":"PASS","screenshot":filename})
                print("Browser page and screenshot", name,flush=True)
            # Download aggregate current-selection CSV; compare all values to independently grouped input.
            with page.expect_download(timeout=30000) as dl:
                page.get_by_text("Download weekly summary of the filtered data (CSV)",exact=True).click()
            dest=Path(temp)/"weekly.csv"; dl.value.save_as(str(dest))
            got=pd.read_csv(dest)
            base=pd.read_csv(ROOT/"data/cleaned_data.csv",usecols=["week","category","sales","gross_profit","move"])
            want=base.groupby(["week","category"],observed=True).agg(sales=("sales","sum"),gross_profit=("gross_profit","sum"),units=("move","sum"),records=("sales","size")).reset_index()
            want["observed_weeks"]=1; want["margin"]=want.gross_profit/want.sales
            pd.testing.assert_frame_equal(got,want,check_dtype=False,rtol=1e-10,atol=1e-8)
            del base
            print("Browser CSV download verified",len(got),"weekly aggregate rows",flush=True)
            nav.get_by_text("Overview",exact=True).click()
            ready("Overview","Business performance overview",3)
            page.get_by_text("Filter the analysis",exact=True).click()
            page.get_by_text("Match weeks across selected categories",exact=True).click()
            expect(page.get_by_text("Showing 1,710,566 of 1,921,794 records",exact=True)).to_be_visible(timeout=60000)
            ready("Overview","Business performance overview",3)
            capture("07-matched-week-filter.png")
            # Check for horizontal scrolling at laptop width on the outer document.
            dims=page.evaluate("() => ({width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth})")
            assert dims["scroll"]<=dims["width"]+1,dims
            print("Browser filter and 1366px viewport checked",dims,flush=True)
            page.locator(".st-key-topbar").get_by_text("About",exact=True).click()
            expect(page.get_by_role("heading",name="THE PROJECT.",exact=True)).to_be_visible(timeout=30000)
            for name in ("Salma Adnan Alamodi","Shifa Adel Alnakhlani","Rim Hasan Qaid Almorhi"):
                expect(page.get_by_text(name,exact=True)).to_be_visible(timeout=30000)
            capture("08-about.png")
            print("About page verified",flush=True)
            # Check the same landing at a small viewport; reduced-motion mode is supported.
            mobile=browser.new_context(viewport={"width":390,"height":844},device_scale_factor=1,reduced_motion="reduce")
            mobile_page=mobile.new_page()
            mobile_page.goto(URL,wait_until="domcontentloaded")
            expect(mobile_page.locator(".pl-hero-copy")).to_be_visible(timeout=30000)
            mobile_page.wait_for_timeout(700)
            mobile_page.screenshot(path=str(OUT/"09-mobile-landing.png"),full_page=True)
            mobile_page.get_by_role("button",name="Explore analytics →",exact=True).click()
            expect(mobile_page.get_by_role("heading",name="Business performance overview",exact=True)).to_be_visible(timeout=60000)
            expect(mobile_page.locator(".st-key-hero")).to_have_count(0,timeout=30000)
            expect(mobile_page.locator('[data-testid="stPlotlyChart"]')).to_have_count(3,timeout=60000)
            mobile_page.wait_for_timeout(1000)
            mobile_page.screenshot(path=str(OUT/"10-mobile-analytics.png"),full_page=True)
            mobile_page.locator('[data-testid="stPlotlyChart"]').first.scroll_into_view_if_needed()
            mobile_page.wait_for_timeout(500)
            mobile_page.screenshot(path=str(OUT/"11-mobile-charts.png"),full_page=True)
            mdims=mobile_page.evaluate("() => ({width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth})")
            assert mdims["scroll"]<=mdims["width"]+1, mdims
            mobile.close()
            print("Mobile navigation and width verified",mdims,flush=True)
            assert not page_errors,page_errors
            context.close(); browser.close()
        result={"browser":"Microsoft Edge (isolated headless, 1366x900)","pages":checks,"download_rows":len(got),
                  "matched_week_records":1710566,"page_errors":page_errors,"viewport":dims}
        (ROOT/"data/browser_test_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
        print("ALL BROWSER CHECKS PASSED",flush=True)
    finally:
        # On Windows the venv launcher can have a child interpreter holding the log.
        try:
            parent=psutil.Process(proc.pid)
            children=parent.children(recursive=True)
            for child in children: child.terminate()
            parent.terminate()
            _, alive=psutil.wait_procs([*children,parent],timeout=5)
            for child in alive: child.kill()
        except psutil.NoSuchProcess:
            pass
        proc.wait(timeout=15)
