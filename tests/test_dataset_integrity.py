"""Automated schema, referential integrity, and frontend guardrail tests for xiaoye-kb."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = REPO_ROOT / "web_data" / "catalog.json"
ARTICLES_DIR = REPO_ROOT / "web_data" / "articles"
INDEX_HTML = REPO_ROOT / "index.html"
SEARCH_ENGINE_JS = REPO_ROOT / "assets" / "search-engine.js"
BUILD_HTML_PY = REPO_ROOT / "wb_wechat" / "s5_build_html.py"


@pytest.fixture(scope="module")
def catalog() -> dict:
    assert CATALOG_PATH.exists(), "web_data/catalog.json is missing"
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def test_catalog_top_level_schema(catalog: dict) -> None:
    required = {"account", "built", "raw_product_count", "categories", "scenes", "articles", "products"}
    assert required.issubset(catalog.keys())
    assert catalog["raw_product_count"] == 1542
    assert len(catalog["articles"]) == 167
    assert len(catalog["products"]) == 1338
    assert len(catalog["categories"]) == 12
    assert len(catalog["scenes"]) == 10


def test_products_schema_and_referential_integrity(catalog: dict) -> None:
    article_ids = {a["id"] for a in catalog["articles"]}
    valid_cats = set(catalog["categories"])
    valid_scenes = set(catalog["scenes"])
    seen_ids: set[int] = set()

    for p in catalog["products"]:
        pid = p["id"]
        assert pid not in seen_ids, f"Duplicate product id: {pid}"
        seen_ids.add(pid)
        assert isinstance(p["name"], str) and p["name"].strip(), f"Empty name for product {pid}"
        assert p["article_id"] in article_ids, f"Orphan article_id {p['article_id']} on product {pid}"
        assert (p.get("rec_count") or 1) >= 1
        if p.get("min_price") is not None:
            assert p["min_price"] >= 0, f"Negative price on product {pid}"
        for tag in p.get("tags", []):
            assert tag in valid_cats, f"Unknown category {tag!r} on product {pid}"
        for sc in p.get("scenes", []):
            assert sc in valid_scenes, f"Unknown scene {sc!r} on product {pid}"


def test_all_article_json_files_exist_and_valid(catalog: dict) -> None:
    assert ARTICLES_DIR.is_dir(), "web_data/articles directory missing"
    article_files = {p.stem for p in ARTICLES_DIR.glob("*.json")}
    catalog_ids = {a["id"] for a in catalog["articles"]}
    assert catalog_ids == article_files, (
        f"Mismatch between catalog articles and disk files: "
        f"missing={catalog_ids - article_files}, extra={article_files - catalog_ids}"
    )

    # Sample full JSON parse across every article file to guarantee zero corrupt JSON
    for aid in sorted(catalog_ids):
        data = json.loads((ARTICLES_DIR / f"{aid}.json").read_text(encoding="utf-8"))
        assert data.get("id") == aid
        assert isinstance(data.get("title"), str) and data["title"].strip()
        assert isinstance(data.get("text"), str) and len(data["text"]) > 20


def test_frontend_and_og_guardrails() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert SEARCH_ENGINE_JS.exists(), "assets/search-engine.js is missing"
    assert '<script src="assets/search-engine.js"></script>' in html
    assert 'href="web_data/catalog.json" as="fetch"' in html
    for meta_marker in (
        'name="viewport"',
        'name="description"',
        'property="og:title"',
        'property="og:description"',
        'property="og:image"',
        'property="og:url"',
        'name="twitter:card"',
    ):
        assert meta_marker in html, f"Missing SEO/OG guardrail: {meta_marker}"

    # Guardrail: s5_build_html.py must stay a thin single-source-of-truth builder (< 4 KB)
    assert BUILD_HTML_PY.stat().st_size < 4096, "s5_build_html.py should not duplicate index.html"
