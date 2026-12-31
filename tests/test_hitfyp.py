#!/usr/bin/env python3
"""Offline unit test suite for hitfyp (zero third-party dependencies)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "mcp"))

import hitfyp  # noqa: E402
import render_dashboard  # noqa: E402
import server as mcp_server  # noqa: E402


class TestParsing(unittest.TestCase):
    def test_parse_number_shorthands(self) -> None:
        self.assertEqual(hitfyp.parse_number("1.2万"), 12000.0)
        self.assertEqual(hitfyp.parse_number("3.5w"), 35000.0)
        self.assertEqual(hitfyp.parse_number("12.4K"), 12400.0)
        self.assertEqual(hitfyp.parse_number("1.1M"), 1_100_000.0)
        self.assertEqual(hitfyp.parse_number("3,400"), 3400.0)
        self.assertIsNone(hitfyp.parse_number("N/A"))
        self.assertIsNone(hitfyp.parse_number("-"))
        self.assertIsNone(hitfyp.parse_number(True))

    def test_parse_bool_and_timestamp(self) -> None:
        self.assertTrue(hitfyp.parse_bool("投流"))
        self.assertTrue(hitfyp.parse_bool("promoted"))
        self.assertFalse(hitfyp.parse_bool("否"))
        self.assertIsNotNone(hitfyp.parse_timestamp("2026-12-20"))
        self.assertIsNotNone(hitfyp.parse_timestamp("2026年12月20日"))
        self.assertIsNotNone(hitfyp.parse_timestamp("Wed Dec 30 02:00:00 +0000 2026"))


class TestOutlierEngine(unittest.TestCase):
    def test_demo_fixture_whitebox_audit(self) -> None:
        posts, ref_ts = hitfyp.build_demo_posts()
        report = hitfyp.analyze_outliers(
            posts,
            multiplier=10.0,
            min_samples=5,
            max_followers=20000,
            reference_ts=ref_ts,
        )
        s = report["summary"]
        self.assertEqual(s["paid_posts_excluded"], 1)
        self.assertEqual(s["creators_evaluated"], 4)
        self.assertEqual(s["creators_excluded"], 2)
        self.assertGreaterEqual(s["outliers_found"], 6)
        self.assertGreaterEqual(s["repeat_outlier_creators"], 3)

        # Verify transparent exclusion reasons
        excl = {c["creator"]: c["reason"] for c in report["excluded_creators"]}
        self.assertEqual(excl["mega_vc_daily"], "over_follower_limit")
        self.assertEqual(excl["new_channel_02"], "insufficient_samples")

        # Verify quality tags cover gold, discussion, and hollow
        qtags = {o["quality_tag"] for o in report["outliers"]}
        self.assertIn("gold_evergreen", qtags)
        self.assertIn("discussion_spike", qtags)
        self.assertIn("hollow_traffic", qtags)

        # Verify Winner vs. Flop control group pairs exist with sub-median flops
        self.assertTrue(report["comparisons"])
        for cmp_row in report["comparisons"]:
            self.assertTrue(cmp_row["winners"])
            for fl in cmp_row["flops"]:
                self.assertLess(fl["outlier_ratio"], 1.0)

        # Verify leaderboard rank & composite hit_score ordering
        scores = [o["hit_score"] for o in report["outliers"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual([o["rank"] for o in report["outliers"]], list(range(1, len(scores) + 1)))
        # Gold evergreen hit should outrank hollow traffic hit of similar ratio
        gold_top = max(o["hit_score"] for o in report["outliers"] if o["quality_tag"] == "gold_evergreen")
        hollow_top = max(o["hit_score"] for o in report["outliers"] if o["quality_tag"] == "hollow_traffic")
        self.assertGreater(gold_top, hollow_top)

    def test_niche_presets_and_sort_modes(self) -> None:
        presets = hitfyp.load_presets()
        self.assertIn("ai-agents", presets)
        self.assertIn("indie-saas", presets)
        posts, ref_ts = hitfyp.build_demo_posts()
        by_ratio = hitfyp.analyze_outliers(posts, multiplier=10.0, max_followers=20000, sort_by="ratio", top_n=3, reference_ts=ref_ts)
        self.assertEqual(len(by_ratio["outliers"]), 3)
        ratios = [o["outlier_ratio"] for o in by_ratio["outliers"]]
        self.assertEqual(ratios, sorted(ratios, reverse=True))

    def test_state_tracking_new_seen_rising_and_brief(self) -> None:
        posts, ref_ts = hitfyp.build_demo_posts()
        with tempfile.TemporaryDirectory() as td:
            state_file = Path(td) / "state.json"

            # Run 1: all outliers are NEW
            r1 = hitfyp.analyze_outliers(posts, multiplier=10.0, max_followers=20000, reference_ts=ref_ts)
            hitfyp.apply_state_tracking(r1, state_file, only_new=True)
            self.assertGreater(r1["state_delta"]["new_count"], 0)
            self.assertEqual(r1["state_delta"]["seen_count"], 0)
            self.assertTrue(all(o["delta_status"] == "NEW" for o in r1["outliers"]))
            brief_zh = hitfyp.render_brief(r1, lang="zh", html_path="/tmp/board.html")
            self.assertIn("hitfyp 每日爆款简报", brief_zh)
            self.assertIn("[NEW]", brief_zh)

            # Run 2 (identical data): only_new suppresses all previously seen hits
            r2 = hitfyp.analyze_outliers(posts, multiplier=10.0, max_followers=20000, reference_ts=ref_ts)
            hitfyp.apply_state_tracking(r2, state_file, only_new=True)
            self.assertEqual(r2["state_delta"]["new_count"], 0)
            self.assertEqual(len(r2["outliers"]), 0)
            brief_empty = hitfyp.render_brief(r2, lang="en")
            self.assertIn("NO_NEW_OUTLIERS", brief_empty)

            # Run 3 (one outlier surges >=1.25x higher): tagged RISING and resurfaced
            boosted = [dict(p) for p in posts]
            for p in boosted:
                if p["url"] == "https://x.com/mira_builds/status/200003":
                    p["views"] = 90000.0
            r3 = hitfyp.analyze_outliers(boosted, multiplier=10.0, max_followers=20000, reference_ts=ref_ts)
            hitfyp.apply_state_tracking(r3, state_file, only_new=True)
            self.assertEqual(r3["state_delta"]["rising_count"], 1)
            self.assertEqual(len(r3["outliers"]), 1)
            self.assertEqual(r3["outliers"][0]["delta_status"], "RISING")

    def test_chinese_csv_and_edge_cases(self) -> None:
        csv_text = "\n".join([
            "平台,博主,粉丝数,标题,链接,发布日期,播放量,点赞数,评论数,转发数,收藏数,是否投流",
            "小红书,小号甲,1.2万,普通笔记1,https://ex.test/1,2026-12-01,1200,30,3,2,10,否",
            "小红书,小号甲,1.2万,普通笔记2,https://ex.test/2,2026-12-03,1500,45,4,3,15,否",
            "小红书,小号甲,1.2万,干货爆款3,https://ex.test/3,2026-12-08,1.8万,950,60,180,820,否",
            "小红书,小号甲,1.2万,普通笔记4,https://ex.test/4,2026-12-12,1100,25,2,1,8,否",
            "小红书,小号甲,1.2万,普通笔记5,https://ex.test/5,2026-12-15,1300,32,3,2,12,否",
            "小红书,小号甲,1.2万,投流测试6,https://ex.test/6,2026-12-18,6.5万,100,5,2,5,是",
            "小红书,大号乙,8万,大号帖1,https://ex.test/b1,2026-12-05,12万,2000,100,80,300,否",
            "小红书,新号丙,500,样本不足1,https://ex.test/c1,2026-12-05,500,10,1,0,2,否",
        ])
        with tempfile.NamedTemporaryFile("w", suffix=".csv", encoding="utf-8", delete=False) as tf:
            tf.write(csv_text)
            p = Path(tf.name)
        try:
            posts = hitfyp.load_table_posts(p)
            report = hitfyp.analyze_outliers(posts, multiplier=10.0, min_samples=5, max_followers=20000)
            self.assertEqual(report["summary"]["paid_posts_excluded"], 1)
            self.assertEqual(report["summary"]["creators_evaluated"], 1)
            self.assertEqual(report["summary"]["outliers_found"], 1)
            out = report["outliers"][0]
            self.assertEqual(out["creator"], "小号甲")
            self.assertEqual(out["creator_median"], 1300.0)
            self.assertEqual(out["quality_tag"], "gold_evergreen")
            self.assertIsNotNone(out["modified_z"])
        finally:
            p.unlink(missing_ok=True)


class TestDashboardAndSecurity(unittest.TestCase):
    def test_html_dashboard_xss_escaping(self) -> None:
        posts, ref_ts = hitfyp.build_demo_posts()
        # Inject hostile XSS & javascript: URL payload into untrusted post copy
        posts[2]["title"] = "</script><img src=x onerror=alert(1)> malicious"
        posts[2]["url"] = "javascript:alert(1)"
        report = hitfyp.analyze_outliers(posts, multiplier=10.0, min_samples=5, max_followers=20000, reference_ts=ref_ts)
        html = render_dashboard.render_html_dashboard(report, default_lang="zh")
        self.assertIn('<html lang="zh"', html)
        self.assertNotIn("</script><img", html)
        self.assertIn("\\u003c/script\\u003e\\u003cimg", html)
        self.assertIn("BOOTSTRAP =", html)

    def test_cli_demo_writes_html_and_json(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            html_out = Path(td) / "demo.html"
            json_out = Path(td) / "demo.json"
            proc = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "hitfyp.py"), "demo", "--html", str(html_out), "--output-json", str(json_out), "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(proc.stdout)
            self.assertEqual(data["tool"], "hitfyp")
            self.assertTrue(html_out.exists() and html_out.stat().st_size > 10_000)
            self.assertTrue(json_out.exists())


class TestMcpServer(unittest.TestCase):
    def test_mcp_initialize_list_and_demo_call(self) -> None:
        init = mcp_server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init["result"]["serverInfo"]["name"], "hitfyp")

        lst = mcp_server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        names = {t["name"] for t in lst["result"]["tools"]}
        self.assertEqual(names, {"hitfyp_discover", "hitfyp_niche", "hitfyp_analyze_x", "hitfyp_analyze_table", "hitfyp_demo"})

        niche_list = mcp_server.handle({
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "hitfyp_niche", "arguments": {"json": True}},
        })
        self.assertFalse(niche_list["result"]["isError"])
        self.assertIn("ai-agents", niche_list["result"]["structuredContent"])

        call = mcp_server.handle({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "hitfyp_demo", "arguments": {"multiplier": 10, "json": True}},
        })
        self.assertFalse(call["result"]["isError"])
        self.assertEqual(call["result"]["structuredContent"]["tool"], "hitfyp")
        self.assertGreaterEqual(call["result"]["structuredContent"]["summary"]["outliers_found"], 6)


class TestLocalWorkbenchServer(unittest.TestCase):
    def test_workbench_routes_offline(self) -> None:
        import threading
        import urllib.error
        import urllib.request

        srv = hitfyp.create_workbench_server(host="127.0.0.1", port=0, default_lang="zh")
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=5) as r:
                health = json.loads(r.read().decode("utf-8"))
                self.assertTrue(health["ok"])
                self.assertEqual(health["mode"], "live")
                self.assertIn("ai-agents", health["presets"])

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as r:
                html = r.read().decode("utf-8")
                self.assertIn('"liveApi":true', html)
                self.assertIn("liveSearchForm", html)

            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/api/search", timeout=5)
            self.assertEqual(ctx.exception.code, 400)

            bad_req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/translate",
                data=b'{"target":"invalid","texts":[]}',
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as ctx2:
                urllib.request.urlopen(bad_req, timeout=5)
            self.assertEqual(ctx2.exception.code, 400)
        finally:
            srv.shutdown()
            srv.server_close()

    def test_article_title_extraction_and_demo_bilingual_titles(self) -> None:
        posts, _ = hitfyp.build_demo_posts()
        self.assertTrue(all(p["title_en"] and p["title_zh"] for p in posts))

        sample_fx = {
            "results": [{
                "type": "status",
                "id": "12345",
                "url": "https://x.com/demo/status/12345",
                "text": "https://x.com/i/article/99999",
                "article": {"title": "How to Build a Viral Outlier Radar"},
                "author": {"screen_name": "demo", "followers": 1000},
                "views": 10000,
            }]
        }
        parsed, _ = hitfyp._parse_fxembed_statuses(sample_fx, "demo")
        self.assertEqual(len(parsed), 1)
        self.assertIn("How to Build a Viral Outlier Radar", parsed[0]["title"])

    def test_hot_list_validation_and_dashboard_features(self) -> None:
        bad = hitfyp.fetch_hot_list("nonexistent_platform")
        self.assertFalse(bad["ok"])
        self.assertIn("Unsupported hot platform", bad["error"])

        posts, ref_ts = hitfyp.build_demo_posts()
        report = hitfyp.analyze_outliers(posts, multiplier=10.0, min_samples=5, max_followers=20000, reference_ts=ref_ts)
        html = render_dashboard.render_html_dashboard(report, default_lang="zh")
        self.assertIn("hotPlatformChips", html)
        self.assertIn("pasteModal", html)
        self.assertIn("sourcesTbody", html)
        self.assertIn("newsnow.busiyi.world", html)


if __name__ == "__main__":
    unittest.main()
