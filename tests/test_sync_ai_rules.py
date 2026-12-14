import unittest

from Scripts import sync_ai_rules as sync


class SyncTests(unittest.TestCase):
    baseline = "\n".join([
        "host-suffix, claude.ai, proxy",
        "host-keyword, sentry, proxy",
        "host-keyword, datadog, proxy",
        "ip-cidr, 160.79.104.0/23, proxy",
        sync.BEGIN,
        sync.END,
        "",
    ])

    def fixture(self):
        vps = """# Anthropic / Core
HOST-SUFFIX,anthropic.com,global
HOST-SUFFIX,anthropic.com.cn,global
HOST-KEYWORD,sift,global
# Anthropic / Third-Party
HOST,storage.googleapis.com,global
# OpenAI / Core
HOST-SUFFIX,openai.com,global
# Google AI / Core
HOST-SUFFIX,gemini-new.googleapis.com,global
HOST-SUFFIX,googleapis.com,global
HOST,mail.google.com,global
# Copilot / Core
HOST,production-copilot-host-demo.webpubsub.azure.com,global
HOST,copilot-telemetry.githubusercontent.com,global
# DeepInfra / Core
HOST-SUFFIX,deepinfra.com,global
HOST-SUFFIX,amazonaws.com,global
# xAI / Core
HOST-SUFFIX,grokusercontent.com,global
HOST-SUFFIX,spacexsi.com,global
# ByteDance AI / Core
HOST-SUFFIX,coze.com,global
HOST-SUFFIX,marscode.com,global
"""
        store = """HOST-SUFFIX,anthropic.com,AI
HOST-SUFFIX,claude-example.ai,AI
HOST,accounts.google.com,AI
IP-CIDR,160.79.104.0/21,AI,no-resolve
"""
        v2 = """anthropic.com
claude-test.ai
full:o123.ingest.us.sentry.io @telemetry
include:all
regexp:.*
full:claude-static.example-cdn.com
"""
        return {
            "vpsdance": vps + "HOST-SUFFIX,openai.com,global\n" * 181,
            "storevip": store + "HOST-SUFFIX,openai.com,AI\n" * 91,
            "v2fly": v2 + "claude.app\nclaude.com\nclaude.ai\nclaude.dev\nclaudeusercontent.com\n",
        }

    def test_selects_scoped_rules(self):
        found = sync.candidates(self.fixture())
        self.assertIn(("host-suffix", "claude-test.ai"), found)
        self.assertIn(("host-suffix", "claude-example.ai"), found)
        self.assertIn(("host", "claude-static.example-cdn.com"), found)
        self.assertIn(("host", "gemini-new.googleapis.com"), found)
        self.assertIn(("host", "production-copilot-host-demo.webpubsub.azure.com"), found)
        self.assertIn(("host-suffix", "deepinfra.com"), found)
        self.assertIn(("host-suffix", "grokusercontent.com"), found)

    def test_rejects_shared_hosts_cn_and_unapproved_rule_types(self):
        found = {name for _, name in sync.candidates(self.fixture())}
        self.assertTrue(found.isdisjoint({
            "googleapis.com", "amazonaws.com", "storage.googleapis.com", "mail.google.com",
            "accounts.google.com", "anthropic.com.cn", "coze.com", "marscode.com", "sift",
            "o123.ingest.us.sentry.io", "160.79.104.0/21", "copilot-telemetry.githubusercontent.com", "spacexsi.com",
        }))

    def test_preserves_manual_rules_and_deduplicates(self):
        result = sync.render(self.baseline, {
            ("host", "api.claude.ai"), ("host-suffix", "claude.ai"),
            ("host-suffix", "example-ai.dev"), ("host", "a.example-ai.dev"),
        })
        self.assertEqual(result.split(sync.BEGIN)[0], self.baseline.split(sync.BEGIN)[0])
        self.assertIn("host-suffix, example-ai.dev, proxy", result)
        self.assertNotIn("api.claude.ai", result)
        self.assertNotIn("a.example-ai.dev", result)

    def test_idempotent_and_removes_stale_generated_rule(self):
        old = {("host", "old.example-ai.dev")}
        latest = {("host", "new.example-ai.dev")}
        before = sync.render(self.baseline, old)
        after = sync.render(before, latest)
        self.assertNotIn("old.example-ai.dev", after)
        self.assertIn("new.example-ai.dev", after)
        self.assertEqual(sync.render(after, latest), after)

    def test_short_sources_and_bad_markers_fail_closed(self):
        docs = self.fixture()
        docs["vpsdance"] = "<html>upstream failed</html>"
        with self.assertRaises(ValueError):
            sync.candidates(docs)
        with self.assertRaises(ValueError):
            sync.render(self.baseline.replace(sync.END, ""), set())

    def test_large_removal_is_not_written(self):
        old = {("host", f"sub-{i}.example-ai.dev") for i in range(10)}
        before = sync.render(self.baseline, old)
        with self.assertRaises(ValueError):
            sync.render(before, set())
