import tempfile
import unittest
from pathlib import Path
from formia.core import validate, DEMO, approved_url, needs_desktop, save_json, load_json, Runner
from formia.commercial import eligible, DEFAULT_PROFILE, template

class CoreTests(unittest.TestCase):
    def test_demo(self):
        self.assertEqual(validate(DEMO),3)
    def test_domain(self):
        self.assertEqual(approved_url("https://sub.example.com/a",["example.com"]),"sub.example.com")
        for url in ("https://evil-example.com","https://example.com.evil.com","file:///tmp/a","https://u:p@example.com"):
            with self.assertRaises(ValueError):approved_url(url,["example.com"])
    def test_discord(self):
        with self.assertRaises(ValueError):approved_url("https://discord.com/channels/1",["discord.com"])
    def test_repeat(self):
        f={"name":"Test","hosts":[],"steps":[{"action":"repeat","count":3,"steps":[{"action":"wait","seconds":0}]}]}
        self.assertEqual(validate(f),3)
        f["steps"][0]["count"]=21
        with self.assertRaises(ValueError):validate(f)
    def test_arbitrary_action(self):
        with self.assertRaises(ValueError):validate({"name":"Test","steps":[{"action":"shell"}]})
    def test_desktop(self):
        self.assertTrue(needs_desktop([{"action":"repeat","steps":[{"action":"desktop_click"}]}]))
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"flow.json";save_json(p,DEMO)
            self.assertEqual(load_json(p,{}),DEMO)
    def test_wait_run(self):
        with tempfile.TemporaryDirectory() as d:
            f={"name":"Test","steps":[{"action":"wait","seconds":0}]}
            self.assertEqual(Runner(f,lambda _:None,out=d).run(),[])
            self.assertTrue((Path(d)/"results.json").exists())

class CommercialTests(unittest.TestCase):
    def test_minimum(self):
        self.assertTrue(eligible("USD",20,DEFAULT_PROFILE))
        self.assertTrue(eligible("Robux",1500,DEFAULT_PROFILE))
        self.assertFalse(eligible("Robux",1499,DEFAULT_PROFILE))
        self.assertFalse(eligible("Voluntário",0,DEFAULT_PROFILE))
    def test_busy(self):
        p={**DEFAULT_PROFILE,"availability":"Lotado"}
        self.assertIn("booked"," ".join(template(p,"job","hey")["messages"]))
    def test_split(self):
        p={**DEFAULT_PROFILE,"split":False}
        self.assertEqual(len(template(p,"job")["messages"]),1)

if __name__=="__main__":unittest.main()
