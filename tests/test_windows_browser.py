import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from formia.core import Runner
class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        body=b'<h1>Formia</h1><input id="field"><button id="go" onclick="document.querySelector(\'h1\').textContent=document.querySelector(\'input\').value">OK</button>'
        self.send_response(200);self.send_header("Content-Type","text/html");self.end_headers();self.wfile.write(body)
    def log_message(self,*args):pass

@unittest.skipUnless(os.environ.get("FORMIA_BROWSER_TEST")=="1","requires Chromium")
class BrowserTest(unittest.TestCase):
    def test_real_browser(self):
        server=ThreadingHTTPServer(("127.0.0.1",0),Page)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            with tempfile.TemporaryDirectory() as temp:
                flow={"name":"local","hosts":["127.0.0.1"],"steps":[
                    {"action":"open","url":f"http://127.0.0.1:{server.server_port}"},
                    {"action":"fill","selector":"#field","value":"working"},
                    {"action":"click","selector":"#go"},
                    {"action":"read","selector":"h1"},
                    {"action":"screenshot"}]}
                results=Runner(flow,lambda _:None,out=temp,headless=True).run()
                self.assertEqual(results[0]["text"],"working")
                self.assertTrue(Path(results[1]["image"]).is_file())
        finally:
            server.shutdown();server.server_close();thread.join()
