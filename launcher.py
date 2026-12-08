"""Entry point for packaged and source executions."""
import os
import sys
import traceback
from pathlib import Path

if getattr(sys,"frozen",False):
    os.environ["PLAYWRIGHT_BROWSERS_PATH"]="0"

def main():
    if len(sys.argv)==3 and sys.argv[1] in ("--smoke-test","--browser-smoke"):
        marker=Path(sys.argv[2])
        try:
            if sys.argv[1]=="--smoke-test":
                from formia.studio import Studio
                app=Studio()
                app.update_idletasks();app.update()
                assert len(app.tabs.tabs())==9
                app.tabs.select(app.models);app.update()
                assert app.models.winfo_exists()
                app.tabs.select(app.inbox);app.update()
                assert app.inbox.winfo_exists()
                app.tabs.select(app.home);app.update()
                assert app.home.winfo_exists()
                app.tabs.select(app.editor);app.update()
                assert app.tree.winfo_exists()
                app.tabs.select(app.sales);app.update()
                app.tabs.select(app.guide);app.update()
                app.destroy()
            else:
                from playwright.sync_api import sync_playwright
                with sync_playwright() as pw:
                    browser=pw.chromium.launch(headless=True)
                    page=browser.new_page()
                    page.set_content("<h1>Formia</h1>")
                    assert page.locator("h1").inner_text()=="Formia"
                    browser.close()
            marker.write_text("OK",encoding="utf-8")
            return 0
        except Exception:
            marker.write_text(traceback.format_exc(),encoding="utf-8")
            return 1
    from formia.studio import Studio
    Studio().mainloop()
    return 0

if __name__=="__main__":
    sys.exit(main())
