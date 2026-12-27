# -*- coding: utf-8 -*-
"""Step6: 基于 index.html 单一真相源，构建本地离线单文件版 宵夜的呓语-知识库.html"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).parent
REPO = ROOT.parent


def build_offline_bundle() -> Path:
    kb = json.loads((ROOT / "data" / "kb.json").read_text(encoding="utf-8"))
    raw = json.dumps(kb, ensure_ascii=False, separators=(",", ":"))
    raw = raw.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")

    index_html = (REPO / "index.html").read_text(encoding="utf-8")
    engine_js = (REPO / "assets" / "search-engine.js").read_text(encoding="utf-8")

    # Inline external search engine script and full KB data for offline single-file usage
    bundled = index_html.replace(
        '<script src="assets/search-engine.js"></script>',
        f"<script>\n{engine_js}\n</script>",
        1,
    )
    bundled = bundled.replace("const INLINE_KB = null;", f"const INLINE_KB = {raw};", 1)

    out = REPO / "宵夜的呓语-知识库.html"
    out.write_text(bundled, encoding="utf-8")
    return out


if __name__ == "__main__":
    out_path = build_offline_bundle()
    thin_path = REPO / "index.html"
    print(f"online source {thin_path.name}: {thin_path.stat().st_size / 1024:.1f} KB")
    print(f"written {out_path.name}: {out_path.stat().st_size / 1048576:.2f} MB (offline bundle)")
