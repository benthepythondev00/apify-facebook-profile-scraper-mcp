import json
import pathlib
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "python"))

import facebook_profile_apify_mcp as mcp  # noqa: E402

SAMPLE_PATH = REPO_ROOT / "examples" / "live-sample-profiles.json"


class TestFacebookProfilePythonMcp(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sample_rows = json.loads(SAMPLE_PATH.read_text(encoding="utf-8"))

    def _mock_post(self):
        calls = []

        def http_post(url, headers, body):
            calls.append({"url": url, "headers": headers, "body": json.loads(body.decode("utf-8"))})
            return 200, json.dumps(self.sample_rows)

        return http_post, calls

    def test_initialize_and_tools_list(self) -> None:
        init = mcp.handle_rpc_message({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init["result"]["serverInfo"]["name"], mcp.SERVER_NAME)
        listed = mcp.handle_rpc_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in listed["result"]["tools"]]
        self.assertEqual(
            names,
            [
                "get_facebook_profiles",
                "extract_facebook_page_contacts",
                "analyze_facebook_audience",
                "screen_facebook_leads",
            ],
        )

    def test_all_four_tools_with_mock(self) -> None:
        http_post, calls = self._mock_post()
        r1 = mcp.handle_rpc_message(
            {
                "jsonrpc": "2.0",
                "id": 10,
                "method": "tools/call",
                "params": {
                    "name": "get_facebook_profiles",
                    "arguments": {"profiles": ["zuck", "NASA", "Millyscommunitycafe"], "maxTotalChargeUsd": 0.25},
                },
            },
            token="tok",
            http_post=http_post,
        )
        self.assertFalse(r1["result"]["isError"])
        self.assertEqual(r1["result"]["structuredContent"]["count"], 3)
        self.assertIn("maxTotalChargeUsd=0.25", calls[0]["url"])

        r2 = mcp.handle_rpc_message(
            {
                "jsonrpc": "2.0",
                "id": 11,
                "method": "tools/call",
                "params": {
                    "name": "extract_facebook_page_contacts",
                    "arguments": {"profiles": "zuck, NASA, Millyscommunitycafe", "requireEmail": True},
                },
            },
            token="tok",
            http_post=http_post,
        )
        self.assertFalse(r2["result"]["isError"])
        self.assertEqual(r2["result"]["structuredContent"]["count"], 2)

        r3 = mcp.handle_rpc_message(
            {
                "jsonrpc": "2.0",
                "id": 12,
                "method": "tools/call",
                "params": {
                    "name": "analyze_facebook_audience",
                    "arguments": {"profiles": ["zuck", "NASA", "Millyscommunitycafe"], "sortBy": "latestPostAt"},
                },
            },
            token="tok",
            http_post=http_post,
        )
        self.assertFalse(r3["result"]["isError"])
        self.assertEqual(r3["result"]["structuredContent"]["audience"][0]["username"], "NASA")

        r4 = mcp.handle_rpc_message(
            {
                "jsonrpc": "2.0",
                "id": 13,
                "method": "tools/call",
                "params": {
                    "name": "screen_facebook_leads",
                    "arguments": {
                        "profiles": ["zuck", "NASA", "Millyscommunitycafe"],
                        "profileType": "page",
                        "hasEmail": True,
                        "categoryContains": "coffee",
                    },
                },
            },
            token="tok",
            http_post=http_post,
        )
        self.assertFalse(r4["result"]["isError"])
        sc = r4["result"]["structuredContent"]
        self.assertEqual(sc["matchedCount"], 1)
        self.assertEqual(sc["leads"][0]["username"], "Millyscommunitycafe")

    def test_metadata_and_hygiene(self) -> None:
        server_json = json.loads((REPO_ROOT / "server.json").read_text(encoding="utf-8"))
        self.assertEqual(server_json["name"], "io.github.benthepythondev00/facebook-profile-scraper")
        self.assertEqual(server_json["websiteUrl"], mcp.ACTOR_URL)
        glama = json.loads((REPO_ROOT / "glama.json").read_text(encoding="utf-8"))
        self.assertIn("benthepythondev00", glama["maintainers"])
        schema = json.loads((REPO_ROOT / "schema.jsonld").read_text(encoding="utf-8"))
        self.assertEqual(schema["@context"], "https://schema.org")
        self.assertEqual(schema["@graph"][0]["@type"], "SoftwareSourceCode")
        llms = (REPO_ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertIn(mcp.ACTOR_URL, llms)

        for path in REPO_ROOT.rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts or ".git" in path.parts:
                continue
            rel = path.relative_to(REPO_ROOT).as_posix()
            if rel.startswith(("examples/", "tests/")):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertNotIn("\u2014", text, f"em dash found in {rel}")
            self.assertNotIn("\u2013", text, f"en dash found in {rel}")


if __name__ == "__main__":
    unittest.main()
