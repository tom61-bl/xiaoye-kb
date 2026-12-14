# -*- coding: utf-8 -*-
"""Step1: 抓「历史文章/合集汇总」页，提取全部合集(album) 信息"""
import re, sys, json, time
from wx import make_session, get, save

SUMMARY_URL = ("https://mp.weixin.qq.com/s?__biz=MzIzNTE1MjU2OQ==&mid=2649085764&idx=1"
               "&sn=16c947882ecaf0850837cfb33e70d41a"
               "&chksm=f1bb1f72532c138730f35925445f2f2cf9a70c47e7ede2d1c2df1080941d46300e43c45481cc&scene=21#rd")

sess = make_session()
r = get(sess, SUMMARY_URL)
if not hasattr(r, "text"):
    print("FAIL", r); sys.exit(1)
print("OK", r.status_code, len(r.text))
save("summary.html", r.text)

t = r.text
# 合集 id 可能出现在 appmsgalbum 链接或 JS 数据里
albums = set(re.findall(r'album_id=(\d+)', t))
albums |= set(re.findall(r'album_id["\']?\s*[:=]\s*["\']?(\d{6,})', t))
print("album ids:", sorted(albums))

# 也找文章里指向 mp.weixin.qq.com 的链接
links = re.findall(r'(https?://mp\.weixin\.qq\.com/[^\s"\'<>\\]+)', t)
print("links:", len(links))
json.dump({"albums": sorted(albums), "links": sorted(set(links))},
          open("summary_meta.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
