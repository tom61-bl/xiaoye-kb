# 宵夜的呓语 · 买手好物检索库 (Xiaoye KB)

[![CI & Pages Deploy](https://github.com/tom61-bl/xiaoye-kb/actions/workflows/ci.yml/badge.svg)](https://github.com/tom61-bl/xiaoye-kb/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-1B4D3E.svg)](LICENSE)
[![Live Demo](https://img.shields.io/badge/Live_Demo-GitHub_Pages-B84A24.svg)](https://tom61-bl.github.io/xiaoye-kb/)

> **A high-signal, zero-framework curated product discovery catalog** indexing **167 long-form reviews** and **1,542 curated recommendations** (deduplicated to **1,338 unique items**) with sub-4ms pre-indexed semantic search, side-by-side comparison, wishlist export, and lazy-loaded full-article reading.
>
> **「宵夜的呓语」公众号 167 篇深度评测 · 1,542 次好物推荐（去重 1,338 款）的离线可检索买手决策台** — 找得到，更选得出。

### [Live Demo — 立即在线检索好物 -> https://tom61-bl.github.io/xiaoye-kb/](https://tom61-bl.github.io/xiaoye-kb/)

![Xiaoye KB Preview](docs/assets/preview-kb.png)

---

## Dataset & Performance Snapshot / 数据规模与性能指标

| Metric / 指标 | Value / 数值 | Notes / 说明 |
| --- | ---: | --- |
| Curated Articles / 深度评测文章 | **167** | Lazy-loaded per-article JSONs (`web_data/articles/*.json`) |
| Raw Recommendations / 原始推荐条数 | **1,542** | Deduplicated & cross-linked by mention history |
| Unique Products / 去重精选好物 | **1,338** | **1,328 (99.3%)** with real product photography |
| Repeat Repurchases / 博主反复回购 | **165** | Items recommended 2–5+ times across articles |
| Categories & Scenes / 品类与场景 | **12 / 10** | 12 product categories + 10 gifting & lifestyle scenes |
| Client Search Latency / 前端检索耗时 | **3.5 ms** | **5.4x faster** than unindexed scan (`19.1 ms -> 3.5 ms`, 10-query × 50 benchmark) |
| Runtime Dependencies / 运行时依赖 | **0** | Pure HTML + CSS + Vanilla JS (`assets/search-engine.js`) |

---

## Core Features / 核心特性

- **Pre-Indexed Semantic Search (毫秒级语义扩展检索)** — Searching `枕头` expands to `护颈枕 / 午睡枕 / 记忆枕` while excluding false positives (`榴莲 / 神枕丹`); searching `送家长` or `床上用品` automatically maps to scene/category facets.
- **Precision vs. Secondary Tiering (精准命中 / 正文提及分层)** — Separates direct product hits from passing mentions in body copy, collapsing secondary mentions by default to eliminate noise.
- **3-Second Buyer Quick Picks (买手速选指南)** — Automatically surfaces Top Repurchase, Best Under-¥120 Value, and Latest Pick for any search or filter view.
- **Side-by-Side Comparison & Wishlist (同屏横评对比 & 心愿单)** — Pick 2–4 products to compare photos, prices, repurchase counts, highlights, and quotes side by side; bookmark favorites and export a Markdown shopping list in one click.
- **Keyboard-First & Mobile Zero-Overflow (键盘优先 & 移动端零溢出)** — Press `/` or `⌘K` / `Ctrl+K` to search, `Esc` to close overlays, `←` / `→` to browse articles in the drawer reader. Full dark & light editorial themes.
- **URL State Sync (筛选状态可分享)** — Queries, categories, scenes, price ranges, and sort orders sync to URL parameters for instant sharing.

---

## Architecture / 项目架构

```text
xiaoye-kb/
├── index.html                      # Editorial single-page catalog app (OG/SEO + preload)
├── assets/
│   └── search-engine.js            # Pre-indexed semantic search engine (Browser + Node.js)
├── web_data/
│   ├── catalog.json                # Compacted index (167 articles, 1,338 unique products)
│   └── articles/<id>.json          # 167 lazy-loaded full-text article payloads
├── wb_wechat/
│   ├── s1_summary.py ... s4_build_data.py  # Data extraction & deduplication pipeline
│   └── s5_build_html.py            # Thin offline single-file bundle builder (reads index.html)
├── tests/
│   ├── test_dataset_integrity.py   # Pytest: schema, referential integrity, OG/build guardrails
│   └── search.test.mjs             # Node test: relevance, filtering, <5ms latency budget
└── .github/workflows/ci.yml        # Automated verification (pytest + node --test) & Pages deploy
```

---

## Quick Start / 本地运行与验证

### 1. Serve locally / 本地预览

```bash
git clone https://github.com/tom61-bl/xiaoye-kb.git
cd xiaoye-kb
python -m http.server 8000
# Open http://127.0.0.1:8000/
```

### 2. Run automated tests / 运行自动化测试

```bash
# Dataset schema, referential integrity & HTML guardrails
pytest -v

# Client-side search engine relevance, filters & <5ms latency guardrail
node --test tests/search.test.mjs
```

### 3. Build offline single-file HTML / 构建单文件离线版（可选）

```bash
python wb_wechat/s5_build_html.py
```

---

## License

Released under the [MIT License](LICENSE).
