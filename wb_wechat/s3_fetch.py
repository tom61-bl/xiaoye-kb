# -*- coding: utf-8 -*-
"""Step4: 批量抓取文章正文（限速 + 断点续传）"""
import json, time, random, sys, os
from pathlib import Path
from wx import make_session, get, CACHE
from parse_wx import parse_article

ROOT = Path(__file__).parent
OUT = ROOT / "data" / "articles"
OUT.mkdir(parents=True, exist_ok=True)
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
FAIL = ROOT / "data" / "fail.json"


def load_articles():
    j = json.loads((ROOT / "articles_album.json").read_text(encoding="utf-8"))
    arts, seen = [], set()
    for aid, v in j.items():
        for a in v["articles"]:
            if a["msgid"] in seen:
                continue
            seen.add(a["msgid"])
            a["album"] = v["name"]
            arts.append(a)
    return arts


def main(limit=None, min_wait=4.5, max_wait=8.0):
    arts = load_articles()
    todo = [a for a in arts if not (OUT / f"{a['msgid']}.json").exists()]
    if limit:
        todo = todo[:limit]
    print(f"total={len(arts)} todo={len(todo)}", flush=True)

    sess = make_session()
    fails, cool = [], 0
    for i, a in enumerate(todo, 1):
        r = get(sess, a["url"], tries=2, min_wait=4)
        if not hasattr(r, "text") or r.status_code != 200:
            fails.append({"msgid": a["msgid"], "url": a["url"], "reason": "fetch"})
            cool += 1
            print(f"[{i}/{len(todo)}] FAIL {a['title'][:24]}", flush=True)
        else:
            (RAW / f"{a['msgid']}.html").write_text(r.text, encoding="utf-8")
            d = parse_article(r.text, a["url"])
            d.update({"msgid": a["msgid"], "album": a["album"], "url": a["url"],
                      "list_title": a["title"], "ts": a["ts"]})
            (OUT / f"{a['msgid']}.json").write_text(
                json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
            cool = 0
            print(f"[{i}/{len(todo)}] ok {len(d['text'])}字 {a['title'][:26]}", flush=True)
        if cool >= 3:
            print("  !! 连续失败，冷却 90s", flush=True)
            time.sleep(90); cool = 0
            sess = make_session()
        time.sleep(random.uniform(min_wait, max_wait))

    if fails:
        FAIL.write_text(json.dumps(fails, ensure_ascii=False, indent=1), encoding="utf-8")
    done = len(list(OUT.glob("*.json")))
    print(f"DONE {done}/{len(arts)} fails={len(fails)}", flush=True)


if __name__ == "__main__":
    lim = int(sys.argv[1]) if len(sys.argv) > 1 else None
    main(limit=lim)
