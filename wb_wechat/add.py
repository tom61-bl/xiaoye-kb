# -*- coding: utf-8 -*-
"""增量收录：把新的微信文章链接加进知识库
用法: ../../.venv/Scripts/python.exe add.py "https://mp.weixin.qq.com/s/xxxx" ["https://..."]
或  add.py --file urls.txt
"""
import sys, json, time, random
from pathlib import Path
from wx import make_session, get
from parse_wx import parse_article

ROOT = Path(__file__).parent
OUT = ROOT / "data" / "articles"
OUT.mkdir(parents=True, exist_ok=True)


def add_urls(urls):
    sess = make_session()
    ok = fail = 0
    for u in urls:
        u = u.strip().replace("&amp;", "&")
        if not u.startswith("http"):
            continue
        r = get(sess, u, tries=3, min_wait=5)
        if not hasattr(r, "text") or r.status_code != 200:
            print("FAIL", u); fail += 1; continue
        d = parse_article(r.text, u)
        if not d.get("text"):
            print("EMPTY", u); fail += 1; continue
        # 用标题哈希做 id（短链里没有 msgid）
        import hashlib
        mid = hashlib.md5(u.encode()).hexdigest()[:16]
        d.update({"msgid": mid, "album": "手动收录", "url": u,
                  "list_title": d["title"], "ts": 0})
        if d.get("date"):
            from datetime import datetime
            try:
                d["ts"] = int(datetime.fromisoformat(d["date"]).timestamp())
            except Exception:
                pass
        (OUT / f"{mid}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"ok {len(d['text'])}字 {d['title']}")
        ok += 1
        time.sleep(random.uniform(4, 7))
    print(f"done ok={ok} fail={fail}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--file":
        urls = Path(args[1]).read_text(encoding="utf-8").splitlines()
    else:
        urls = args
    add_urls(urls)
