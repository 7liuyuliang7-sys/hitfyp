<p align="center">
  <strong>English</strong> | <a href="./README.zh-CN.md">简体中文</a>
</p>

# hitfyp — Viral Outlier Radar & Bilingual HTML Content War-Room

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.9+ Stdlib Only](https://img.shields.io/badge/Python-3.9%2B%20stdlib%20only-1E40AF.svg)](#quick-start)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0-059669.svg)](#why-hitfyp)
[![Agent Skill + MCP](https://img.shields.io/badge/AI%20Ready-SKILL.md%20%2B%20MCP-D97706.svg)](#use-with-ai-agents-claude-cursor-codex-antigravity)

> **Stop paying $49–$199/mo or letting LLMs hallucinate viral math.**  
> `hitfyp` is a zero-dependency, white-box viral outlier radar that finds **10x small-account breakout posts**, contrasts every winner against the **same creator's own flops**, filters out clickbait & paid boosts, and exports a standalone **EN/中文 interactive HTML war-room** that works offline in any browser.

- **Live Interactive Demo (GitHub Pages)**: https://7liuyuliang7-sys.github.io/hitfyp/ *(drag any CSV/JSON right into the browser — 100% local, zero upload)*
- **Support & Updates**: If `hitfyp` saves you a $49/mo subscription, consider clicking **★ Star** to support maintenance, or **Watch → Releases only** to get notified when new niches and adapters ship. PRs adding new curated niche pools in `niches/presets.json` are welcome!

<p align="center">
  <img src="./docs/preview-en.png" alt="hitfyp Interactive Bilingual Viral Outlier Radar War-Room" width="100%" />
</p>

---

## Why `hitfyp`?

Most viral content workflows either lock simple median math behind expensive subscriptions or ask an LLM to eyeball metrics (and hallucinate numbers). `hitfyp` keeps the math 100% deterministic and transparent:

| Capability | Paid SaaS Outlier Tools ($49–$199/mo) | Prompt-Only Skills | **`hitfyp` (Open Source, $0)** |
| :--- | :--- | :--- | :--- |
| Cost & Sign-Up | Credit card + monthly billing | Free | **$0, MIT, zero login** |
| Deterministic Math | Black-box score | LLM guesses numbers | **White-box Median + MAD Z-Score + Velocity** |
| Survivorship Bias Defense | Shows winners only | Shows winners only | **Same-Creator Winner vs. Flop Control Group** |
| Clickbait / Rage-Bait Filter | Rare | None | **4-Tier Quality Tags (Gold / Discussion / Hollow)** |
| Platforms Supported | Mostly overseas short-form | Manual paste | **Built-in X (login-free) + Any CSV/JSON (TikTok, Reels, Shorts, Douyin, Xiaohongshu, Bilibili)** |
| Interactive Visual War-Room | Cloud web app | Terminal text only | **Single-file EN/中文 HTML (live sliders + drag-and-drop CSV + 1-click prompt copy)** |
| AI Agent Integration | Proprietary connector | Prompt file | **Native `SKILL.md` + zero-dependency `MCP` server** |

---

## Key Features

1. **White-Box Outlier Math (Zero Hallucinations)**
   - Compares each post strictly against **its own creator's median** (never mega-accounts).
   - Computes **Outlier Ratio** (`value / median`), robust **MAD Modified Z-Score**, and **Age-Adjusted Velocity** (views/engagement per hour) to stop old posts from faking breakout momentum.
   - Transparently excludes flagged paid/boosted posts, mega-accounts above `--max-followers`, and creators below `--min-samples` — never guesses missing numbers.
2. **Same-Creator "Winner vs. Flop" Control Groups**
   - Pairs every creator's breakout outliers side-by-side with up to 3 of **the exact same creator's sub-median flops**. Same face, same editing, same audience — making it obvious what hook or angle actually drove the breakout.
3. **Outlier Quality Radar (Separate Evergreen Gold from Rage-Bait)**
   - Automatically classifies outliers into **Gold Evergreen** (high save/share rate), **Discussion Spike** (high comment-to-like ratio), **Hollow Traffic** (high views, near-zero engagement), or **Standard**.
4. **Single-File Bilingual Interactive HTML War-Room (`EN / 中文`)**
   - Zero CDN dependencies — double-click locally or host on GitHub Pages.
   - Live sliders for **Outlier Multiplier (2x–25x)** and **Small-Account Cap**, instant **EN / 中文** & **Light / Dark** toggle, native SVG 4-quadrant scatter plot, drag-and-drop local CSV/JSON parsing (supports `1.2万`, `3.5w`, `12.4K`, `1.1M`), and **one-click copy of a pre-computed 7-step AI prompt**.
5. **Zero-Login Niche Discovery & Ranked Leaderboards (`discover` & `niche`)**
   - Don't know which small accounts to track? Run `hitfyp.py discover "claude-code"` — it queries the **public GitHub Builder Graph** (`twitter_username`), pulls their public X timelines via FxEmbed (no login, no anti-bot bypass), ranks hits by a transparent **0–100 Composite Hit Score** (`Ratio + Quality + Velocity + Repeatability`), and exports a live sortable leaderboard!
   - Also ships curated preset niches (`hitfyp.py niche ai-agents`) and integrates seamlessly with [`muse-xkit`](https://github.com/Jonnyhlkw/muse-xkit) via `--use-xkit` + `--trends` / `--hot`.

---

## Quick Start

Requires **Python 3.9+** only. No `pip install` needed.

```bash
git clone https://github.com/7liuyuliang7-sys/hitfyp.git
cd hitfyp

# 1. Start the interactive live-search web workbench (recommended!)
python3 scripts/hitfyp.py serve
# Open http://127.0.0.1:8787 -> type any niche keyword or @handles -> click "Search & Rank"

# 2. Or generate a standalone offline HTML war-room instantly
python3 scripts/hitfyp.py demo --html war-room.html

# 2. Auto-discover niche X builders from a keyword & build a ranked TOP leaderboard
python3 scripts/hitfyp.py discover "claude-code" \
  --max-creators 10 --count 15 --max-followers 50000 --multiplier 5 \
  --html ai-agents-leaderboard.html

# 3. Run a curated preset niche leaderboard
python3 scripts/hitfyp.py niche --list
python3 scripts/hitfyp.py niche ai-agents --html ai-agents-leaderboard.html

# 4. Analyze explicit public X accounts without login (built-in FxEmbed adapter)
python3 scripts/hitfyp.py x \
  --handles "handle1,handle2,handle3" \
  --count 20 --max-followers 20000 --multiplier 10 \
  --html x-outliers.html

# 5. Analyze any CSV / JSON / JSONL export (TikTok, YouTube, Douyin, Xiaohongshu, Bilibili)
python3 scripts/hitfyp.py table \
  --input templates/sample-input.csv \
  --max-followers 20000 --multiplier 10 --lang zh \
  --html table-outliers.html
```

Optional CLI install (still zero dependencies):

```bash
pip install .
hitfyp demo --html war-room.html
```

---

## Use with AI Agents (Claude, Cursor, Codex, Antigravity)

### Option 1: Agent Skill (`SKILL.md`)

Copy or symlink this repo into your agent's global skills folder:

```bash
# Antigravity / Universal Agent Standard
git clone https://github.com/7liuyuliang7-sys/hitfyp.git ~/.agents/skills/hitfyp

# Claude Code
git clone https://github.com/7liuyuliang7-sys/hitfyp.git ~/.claude/skills/hitfyp
```

### Option 2: Zero-Dependency MCP Server (`mcp/server.py`)

Exposes `hitfyp_discover`, `hitfyp_niche`, `hitfyp_analyze_x`, `hitfyp_analyze_table`, and `hitfyp_demo` over stdio JSON-RPC 2.0 (stdlib only):

```json
{
  "mcpServers": {
    "hitfyp": {
      "command": "python3",
      "args": ["/path/to/hitfyp/mcp/server.py"]
    }
  }
}
```

---

## Daily Local Automation (Hands-Free Radar)

Turn `hitfyp` into a daily local sentinel that only alerts you on **`NEW`** or **`RISING`** outliers — delivered straight back to your own AI agent, Obsidian vault, or local workflow with zero cloud credentials:

```bash
python3 scripts/hitfyp.py niche ai-agents \
  --state ~/.hitfyp/daily-state.json \
  --only-new \
  --brief \
  --html ~/hitfyp-reports/latest.html
```

- First run tags outliers `NEW` and saves minimal state locally (`0600` atomic write).
- Subsequent runs suppress already-seen posts (`NO_NEW_OUTLIERS` when quiet) and surface only fresh breakouts or rapidly rising hits.
- See **[docs/AUTOMATION.md](./docs/AUTOMATION.md)** and [`examples/daily_radar.sh`](./examples/daily_radar.sh) for ready-to-paste scheduled prompts (Antigravity `/automation`, Claude Code, OpenClaw, Muse) and local `cron` setup.

---

## Project Structure

```text
hitfyp/
├── SKILL.md                        # Cross-agent skill specification
├── scripts/
│   ├── hitfyp.py                   # Zero-dependency white-box engine & CLI
│   └── render_dashboard.py         # Standalone EN/ZH interactive HTML war-room renderer
├── mcp/
│   └── server.py                   # Zero-dependency stdio MCP server
├── docs/
│   ├── index.html                  # GitHub Pages live interactive demo
│   └── AUTOMATION.md               # Local daily scheduling & agent delivery guide
├── examples/
│   └── daily_radar.sh              # Starter script for local cron / agent delivery
├── niches/
│   └── presets.json                # Built-in curated niche pools
├── templates/
│   ├── sample-input.csv            # Multi-platform CSV template
│   └── eaar-tracker.md             # EAAR single-variable content test tracker
├── references/
│   └── analysis-playbook.md        # Hook/Format/Angle & control-group teardown guide
└── tests/
    └── test_hitfyp.py              # Offline unit test suite (stdlib unittest)
```

---

## Run Tests

All tests run 100% offline with Python's standard library:

```bash
python3 -m unittest discover -s tests -v
```

---

## Data Sources & Limits

| Data / Platform | Source / Endpoint | Auth & Cost | Scope & Limits |
| :--- | :--- | :--- | :--- |
| **X (Twitter) Timelines** | `api.fxtwitter.com` (FxEmbed public read-only API) | No login / Free | Public original posts only; occasional upstream 404/500 hiccups |
| **Niche Builder Discovery** | `api.github.com` (Public GitHub Builder Graph) | No login / Free (60 req/hr unauth) | Extracts publicly linked `twitter_username` from matching repos |
| **Douyin / Weibo / Zhihu / Bilibili Hot Lists** | `newsnow.busiyi.world` (Public aggregator) | No login / Free | Trending topic titles only (`hitfyp.py hot douyin`); no creator views or medians |
| **Douyin / Xiaohongshu / Bilibili / TikTok / YouTube Posts** | Local CSV/JSON upload or **Paste Table** (Excel/Feishu/WPS TSV or CSV) | 100% Local / Free | Parsed purely in browser memory; supports Chinese headers & `1.2万` / `3.5w` / `12K` |
| **Default Demo Leaderboard** | Built-in offline fixture dataset | Offline / Free | Illustrative placeholder links for instant preview |

---

## Security & Compliance

- **Read-only & login-free**: Never asks for social credentials, cookies, or private API tokens.
- **No anti-bot bypass**: Does not solve CAPTCHAs or proof-of-work challenges.
- **SSRF & XSS hardened**: Built-in HTTP client enforces HTTPS same-host redirects and a 5MB ceiling; all scraped post copy is wrapped in `<untrusted_data>` markers; HTML war-room escapes all embedded JSON and text and allows `http(s)` links only.
- **Browser-local privacy**: Files dragged into the HTML war-room never leave your machine.

## Acknowledgements

- Optional multi-channel X enrichment integrates cleanly with [`muse-xkit`](https://github.com/Jonnyhlkw/muse-xkit) (MIT) when installed locally.
- Methodology inspired by classic small-account outlier analysis & the EAAR single-variable testing loop.

## License

[MIT](./LICENSE)
