import unittest
from unittest.mock import patch
from formia.planner import parse_plan
from formia.discord_api import DiscordBot,channel_id
from formia.core import DEMO

class StudioTests(unittest.TestCase):
    def test_plan_preserves_authorized_hosts(self):
        result=parse_plan('{"name":"Test","hosts":["evil.com"],"steps":[{"action":"open","url":"https://example.com"}]}',["example.com"])
        self.assertEqual(result["hosts"],["example.com"])
    def test_plan_blocks_external_host(self):
        with self.assertRaises(ValueError):parse_plan('{"steps":[{"action":"open","url":"https://evil.com"}]}',["example.com"])
    def test_plan_blocks_shell(self):
        with self.assertRaises(ValueError):parse_plan('{"steps":[{"action":"shell"}]}',[])
    def test_discord_id(self):
        self.assertEqual(channel_id("123456789012345678"),"123456789012345678")
        with self.assertRaises(ValueError):channel_id("1")
    def test_discord_blocks_dm(self):
        bot=DiscordBot("dummy","123456789012345678")
        with patch.object(bot,"_request",side_effect=[{"bot":True},{"type":1}]):
            with self.assertRaises(ValueError):bot.verify()
    def test_discord_requires_bot(self):
        bot=DiscordBot("dummy","123456789012345678")
        with patch.object(bot,"_request",return_value={"bot":False}):
            with self.assertRaises(ValueError):bot.verify()
    def test_discord_mentions_disabled(self):
        bot=DiscordBot("dummy","123456789012345678")
        with patch.object(bot,"_request",side_effect=[{"bot":True},{"guild_id":"1","type":0},{"id":"2"}]) as req:
            self.assertEqual(bot.send("hello"),"2")
            self.assertEqual(req.call_args.args[1]["allowed_mentions"],{"parse":[]})

if __name__=="__main__":unittest.main()
