# -*- coding: utf-8 -*-
"""Step2: 遍历全部合集，翻页抓取文章列表 -> articles.json"""
import re, json, time, random, sys
from pathlib import Path
from wx import make_session, get, CACHE

BIZ = "MzIzNTE1MjU2OQ=="
ALBUMS = {
    "4716963129912557570": "出行好物",
    "4065734453719384067": "送礼灵感",
    "4085436073289891842": "服装推荐",
    "4069117275054194710": "每周回购好物",
    "4087982631368716_XX": "打工人好物",
}


def parse_cgidata(html_text):
    i = html_text.find("window.cgiData")
    if i < 0:
        return None
    seg = html_text[i:html_text.find("</script>", i)]
    def field(name, cast=str):
        m = re.search(r"\b" + name + r":\s*'([^']*)'", seg)
        return cast(m.group(1)) if m else None
    arts = []
    for m in re.finditer(
        r"title:\s*'((?:[^'\\]|\\.)*)',\s*create_time:\s*'(\d+)'.*?url:\s*'([^']*)'.*?msgid:\s*'(\d+)',\s*itemidx:\s*'(\d+)'",
        seg, re.S):
        title, ct, url, msgid, idx = m.groups()
        url = url.replace("&amp;", "&")
        arts.append({"title": title.encode().decode("unicode_escape") if "\\u" in title else title,
                     "ts": int(ct), "url": url, "msgid": msgid, "idx": idx})
    return {"album_id": field("albumId"), "title": field("title"),
            "count": field("article_count", lambda x: int(x) if x.isdigit() else 0),
            "articles": arts}


def fetch_album(sess, album_id, max_pages=40):
    all_arts, seen, begin_msgid, begin_idx, meta = [], set(), "", "1", {}
    for page in range(max_pages):
        u = (f"https://mp.weixin.qq.com/mp/appmsgalbum?action=getalbum&__biz={BIZ}"
             f"&album_id={album_id}&count=20&scene=21")
        if begin_msgid:
            u += f"&begin_msgid={begin_msgid}&begin_itemidx={begin_idx}"
        r = get(sess, u, tries=3)
        if not hasattr(r, "text"):
            print("  fail page", page); break
        d = parse_cgidata(r.text)
        if not d or not d["articles"]:
            break
        if not meta:
            meta = d
        total_cnt = meta.get("count") or 0
        new = 0
        for a in d["articles"]:
            if a["msgid"] not in seen:
                seen.add(a["msgid"]); all_arts.append(a); new += 1
        print(f"  [{album_id}] page{page+1}: +{new} (total {len(all_arts)}/{total_cnt})", flush=True)
        if new == 0 or (total_cnt and len(all_arts) >= total_cnt):
            break
        last = d["articles"][-1]
        begin_msgid, begin_idx = last["msgid"], last["idx"]
        time.sleep(random.uniform(2.5, 4.5))
    return all_arts, meta


if __name__ == "__main__":
    ALL = {
        "4716963129912557570": "出行好物",
        "4065734453719384067": "送礼灵感",
        "4085436073289891842": "服装推荐",
        "4069117275054194710": "每周回购好物",
        "4087985442631368716": "打工人好物",
        "4069119792257351693": "山姆值得买",
        "4073468642736652292": "好酒推荐",
    }
    sess = make_session()
    out = {}
    for aid, name in ALL.items():
        print(f"== {name} ({aid})", flush=True)
        arts, meta = fetch_album(sess, aid)
        out[aid] = {"name": name, "count": meta.get("count") if meta else 0, "articles": arts}
        time.sleep(random.uniform(3, 6))
    Path("articles_album.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(len(v["articles"]) for v in out.values())
    print("TOTAL", total)
    for k, v in out.items():
        print(f"  {v['name']}: {len(v['articles'])}/{v['count']}")
