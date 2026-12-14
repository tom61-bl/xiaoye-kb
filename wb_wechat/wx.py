# -*- coding: utf-8 -*-
"""微信公众号文章抓取器（低频率、带重试、Cookie 持久化）"""
import os, re, sys, json, time, random, html
import requests
from pathlib import Path

BASE = Path(__file__).parent
CACHE = BASE / "cache"
CACHE.mkdir(exist_ok=True)

UA_MOBILE = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
             "AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 "
             "MicroMessenger/8.0.50(0x1800322b) NetType/WIFI Language/zh_CN")
UA_PC = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
         "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def make_session():
    s = requests.Session()
    s.headers.update({
        "User-Agent": UA_MOBILE,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9",
    })
    return s


def get(sess, url, tries=4, min_wait=6.0, **kw):
    """带退避的 GET；命中验证码页自动等待重试"""
    last = None
    for i in range(tries):
        try:
            r = sess.get(url, timeout=30, allow_redirects=True, **kw)
            body = r.text or ""
            if "wappoc_appmsgcaptcha" in r.url or "暂无权限查看此页面内容" in body or "环境异常" in body:
                wait = min_wait * (i + 1) + random.uniform(0, 3)
                print(f"  [风控] 等待 {wait:.0f}s 后重试 ({i+1}/{tries})", flush=True)
                time.sleep(wait)
                last = r
                continue
            if r.status_code == 200 and len(body) > 5000:
                return r
            last = r
            time.sleep(min_wait / 2)
        except Exception as e:
            print(f"  [异常] {e}", flush=True)
            last = e
            time.sleep(min_wait)
    return last


def save(name, text):
    p = CACHE / name
    p.write_text(text, encoding="utf-8")
    return p
