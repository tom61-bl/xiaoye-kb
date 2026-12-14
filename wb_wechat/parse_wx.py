# -*- coding: utf-8 -*-
"""Step3: 微信文章 HTML -> 结构化 Markdown"""
import re, json, html as htmllib
from datetime import datetime, timezone, timedelta

from bs4 import BeautifulSoup, NavigableString, Tag

TZ = timezone(timedelta(hours=8))


def meta(html_text, name):
    m = re.search(r'var\s+' + name + r'\s*=\s*(?:htmlDecode\()?"([^"]*)"', html_text)
    return m.group(1) if m else ""


def parse_article(html_text, url=""):
    soup = BeautifulSoup(html_text, "lxml")

    title = ""
    og = soup.find("meta", property="og:title")
    if og and og.get("content"):
        title = og["content"]
    if not title:
        m = re.search(r"var\s+msg_title\s*=\s*'([^']*)'", html_text)
        title = m.group(1) if m else ""

    nick = meta(html_text, "nickname") or meta(html_text, "user_name")
    ct = meta(html_text, "ct")
    try:
        dt = datetime.fromtimestamp(int(ct), TZ) if ct else None
    except Exception:
        dt = None

    auth = ""
    m = re.search(r'var\s+author\s*=\s*"([^"]*)"', html_text)
    if m:
        auth = m.group(1)

    body = soup.find(id="js_content")
    if body is None:
        return {"title": title, "nick": nick, "date": dt.isoformat() if dt else None,
                "author": auth, "text": "", "images": [], "ok": False}

    # 去掉脚本/样式/隐藏元素
    for t in body.find_all(["script", "style", "svg"]):
        t.decompose()
    for t in body.find_all(style=re.compile(r"display\s*:\s*none")):
        t.decompose()

    images = []
    for img in body.find_all("img"):
        src = img.get("data-src") or img.get("src") or ""
        if src.startswith("//"):
            src = "https:" + src
        if src and "qpic.cn" in src:
            images.append(src)
        img.replace_with("")
    for t in body.find_all(["mpvoice", "mpvideo", "iframe", "mp-common-videosnap"]):
        t.decompose()

    # 块级元素转行
    BLOCK = {"section", "p", "div", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6",
             "tr", "blockquote", "article", "figure", "figcaption", "header", "footer"}
    out = []
    for el in body.descendants:
        if isinstance(el, NavigableString):
            s = str(el)
            s = s.replace("\u200b", "").replace("\xa0", " ")
            if s.strip():
                out.append(s)
        elif isinstance(el, Tag) and el.name in BLOCK:
            out.append("\n")

    text = "".join(out)
    text = re.sub(r"[ \t]+", " ", text)
    lines = [ln.strip() for ln in text.split("\n")]
    lines = [ln for ln in lines if ln]
    text = "\n".join(lines)

    return {"title": title.strip(), "nick": nick, "date": dt.isoformat() if dt else None,
            "author": auth, "text": text, "images": images, "ok": bool(text)}


ITEM_RE = re.compile(r"^\s*(\d{1,2})\s*[、.．]\s*(.+)$")


def split_items(text):
    """把正文按 '1、商品名' 切分成商品条目"""
    items, cur = [], None
    for ln in text.split("\n"):
        m = ITEM_RE.match(ln)
        if m and len(ln) < 60:
            if cur:
                items.append(cur)
            cur = {"no": int(m.group(1)), "name": m.group(2).strip(), "desc": []}
        elif cur is not None:
            cur["desc"].append(ln)
    if cur:
        items.append(cur)
    for it in items:
        body = "\n".join(it["desc"])
        it["desc"] = body
        pm = re.findall(r"[￥¥]\s?(\d+(?:\.\d+)?)(?:\s?[-~到]\s?(\d+(?:\.\d+)?))?", body)
        it["prices"] = [p for p in pm][:3]
    return items
