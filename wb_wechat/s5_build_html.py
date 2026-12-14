# -*- coding: utf-8 -*-
"""Step6: 生成单文件 HTML 好物知识库（智能搜索 + 品类/场景浏览 + 抽屉式原文阅读）"""
import json
from pathlib import Path

ROOT = Path(__file__).parent
kb = json.loads((ROOT / "data" / "kb.json").read_text(encoding="utf-8"))
raw = json.dumps(kb, ensure_ascii=False)
raw = raw.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>宵夜的呓语 · 好物检索库</title>
<style>
:root{
  --canvas:#F7F7F5;
  --surface:#FFFFFF;
  --surface-alt:#F1F2EE;
  --ink:#181A1B;
  --ink-sub:#5A6066;
  --ink-muted:#858C94;
  --border:#E4E6E3;
  --border-strong:#CFD4CE;
  --accent:#1F5E4B;
  --accent-hover:#17493A;
  --accent-tint:#EAF3EF;
  --accent-ink:#144435;
  --price:#B54A1C;
  --price-bg:#FDF1EB;
  --mark:#FDE89B;
  --mark-ink:#181A1B;
  --backdrop:rgba(24,26,27,.42);
  --sans:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Segoe UI",sans-serif;
  --serif:"Songti SC","Noto Serif SC","Source Han Serif SC",Georgia,"Times New Roman",serif;
  --radius-sm:6px;
  --radius-md:10px;
  --radius-lg:14px;
}
[data-theme="dark"]{
  --canvas:#121413;
  --surface:#1A1D1B;
  --surface-alt:#222624;
  --ink:#ECEEEB;
  --ink-sub:#A8B0AC;
  --ink-muted:#79827D;
  --border:#2B302D;
  --border-strong:#3C443F;
  --accent:#4BA68A;
  --accent-hover:#5CB89B;
  --accent-tint:#1C2D27;
  --accent-ink:#8AD6BE;
  --price:#E58A5E;
  --price-bg:#2E211A;
  --mark:#635017;
  --mark-ink:#FFF7DC;
  --backdrop:rgba(0,0,0,.64);
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;min-height:100%}
body{
  background:var(--canvas);
  color:var(--ink);
  font-family:var(--sans);
  font-size:14px;
  line-height:1.6;
  -webkit-font-smoothing:antialiased;
}
button,input,select{font-family:inherit;color:inherit}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}

/* ---------- 整体布局 ---------- */
.app{display:flex;min-height:100vh}

/* ---------- 左侧导航栏 ---------- */
.rail{
  width:244px;
  flex:0 0 244px;
  background:var(--surface);
  border-right:1px solid var(--border);
  position:sticky;
  top:0;
  height:100vh;
  display:flex;
  flex-direction:column;
  z-index:20;
}
.rail-head{
  padding:20px 18px 14px;
  border-bottom:1px solid var(--border);
  display:flex;
  align-items:flex-start;
  justify-content:space-between;
  gap:8px;
}
.brand-title{
  margin:0;
  font-size:17px;
  font-weight:700;
  letter-spacing:.02em;
  cursor:pointer;
}
.brand-meta{
  margin-top:4px;
  font-size:12px;
  color:var(--ink-muted);
}
.icon-btn{
  border:1px solid var(--border);
  background:var(--surface);
  color:var(--ink-sub);
  width:30px;height:30px;
  border-radius:var(--radius-sm);
  cursor:pointer;
  display:inline-flex;align-items:center;justify-content:center;
  font-size:14px;
  flex-shrink:0;
}
.icon-btn:hover{border-color:var(--border-strong);color:var(--ink)}

.rail-scroll{
  flex:1;
  overflow-y:auto;
  padding:12px 10px 32px;
}
.rail-scroll::-webkit-scrollbar{width:6px}
.rail-scroll::-webkit-scrollbar-thumb{background:var(--border);border-radius:3px}

.nav-group{margin-bottom:18px}
.nav-label{
  font-size:11.5px;
  font-weight:600;
  color:var(--ink-muted);
  padding:4px 10px 6px;
}
.nav-item{
  width:100%;
  border:0;
  background:transparent;
  color:var(--ink-sub);
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:8px;
  padding:7px 10px;
  border-radius:var(--radius-sm);
  cursor:pointer;
  font-size:13.5px;
  text-align:left;
  transition:background .12s,color .12s;
}
.nav-item:hover{background:var(--surface-alt);color:var(--ink)}
.nav-item.on{background:var(--accent-tint);color:var(--accent-ink);font-weight:600}
.nav-item .cnt{
  font-size:11.5px;
  color:var(--ink-muted);
  font-variant-numeric:tabular-nums;
}
.nav-item.on .cnt{color:var(--accent-ink);opacity:.85}

/* ---------- 右侧主工作区 ---------- */
.workspace{
  flex:1;
  min-width:0;
  display:flex;
  flex-direction:column;
}

/* 顶部搜索栏 */
.search-header{
  position:sticky;
  top:0;
  z-index:15;
  background:color-mix(in srgb,var(--canvas) 92%,transparent);
  backdrop-filter:blur(10px);
  border-bottom:1px solid var(--border);
  padding:14px 28px 12px;
}
.search-row{
  max-width:1120px;
  display:flex;
  align-items:center;
  gap:10px;
}
.mobile-menu-btn{
  display:none;
  border:1px solid var(--border);
  background:var(--surface);
  border-radius:var(--radius-sm);
  padding:8px 10px;
  font-size:13px;
  cursor:pointer;
}
.search-box{
  position:relative;
  flex:1;
  display:flex;
  align-items:center;
}
.search-icon{
  position:absolute;
  left:14px;
  color:var(--ink-muted);
  pointer-events:none;
  font-size:15px;
}
.search-box input{
  width:100%;
  height:42px;
  border:1px solid var(--border-strong);
  background:var(--surface);
  border-radius:var(--radius-md);
  padding:0 74px 0 40px;
  font-size:14.5px;
  outline:none;
  transition:border-color .15s,box-shadow .15s;
}
.search-box input::placeholder{color:var(--ink-muted)}
.search-box input:focus{
  border-color:var(--accent);
  box-shadow:0 0 0 3px var(--accent-tint);
}
.search-clear{
  position:absolute;
  right:40px;
  border:0;
  background:var(--surface-alt);
  color:var(--ink-sub);
  width:22px;height:22px;
  border-radius:50%;
  font-size:12px;
  cursor:pointer;
  display:none;
  align-items:center;justify-content:center;
}
.search-clear.show{display:inline-flex}
.search-kbd{
  position:absolute;
  right:12px;
  font-size:11px;
  color:var(--ink-muted);
  border:1px solid var(--border);
  background:var(--canvas);
  border-radius:4px;
  padding:1px 6px;
  pointer-events:none;
}

.quick-bar{
  max-width:1120px;
  margin-top:9px;
  display:flex;
  align-items:center;
  flex-wrap:wrap;
  gap:6px;
}
.quick-label{
  font-size:12px;
  color:var(--ink-muted);
  margin-right:2px;
}
.qpill{
  border:1px solid var(--border);
  background:var(--surface);
  color:var(--ink-sub);
  border-radius:999px;
  padding:3px 11px;
  font-size:12px;
  cursor:pointer;
  transition:border-color .12s,color .12s,background .12s;
}
.qpill:hover{border-color:var(--accent);color:var(--accent)}
.qpill.on{background:var(--accent);border-color:var(--accent);color:#fff}

/* 主画布 */
.canvas-body{
  max-width:1176px;
  width:100%;
  padding:22px 28px 72px;
}

/* ---------- 首页发现视图 ---------- */
.hero-intro{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius-lg);
  padding:22px 24px;
  margin-bottom:24px;
  display:flex;
  flex-wrap:wrap;
  align-items:center;
  justify-content:space-between;
  gap:16px;
}
.hero-intro h2{
  margin:0 0 6px;
  font-size:20px;
  font-weight:700;
  letter-spacing:.01em;
}
.hero-intro p{
  margin:0;
  color:var(--ink-sub);
  font-size:13.5px;
}
.hero-stats{
  display:flex;
  gap:20px;
}
.stat-box{
  text-align:right;
}
.stat-box .num{
  font-size:22px;
  font-weight:700;
  color:var(--accent);
  line-height:1.2;
  font-variant-numeric:tabular-nums;
}
.stat-box .lbl{
  font-size:12px;
  color:var(--ink-muted);
}

.section-head{
  display:flex;
  align-items:baseline;
  justify-content:space-between;
  margin:24px 0 12px;
}
.section-head h3{
  margin:0;
  font-size:16px;
  font-weight:700;
}
.section-head .sub{
  font-size:12.5px;
  color:var(--ink-muted);
}
.link-btn{
  border:0;
  background:none;
  color:var(--accent);
  font-size:13px;
  font-weight:500;
  cursor:pointer;
  padding:2px 4px;
}
.link-btn:hover{text-decoration:underline}

/* 场景网格 */
.scene-grid{
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(196px,1fr));
  gap:10px;
}
.scene-card{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius-md);
  padding:13px 15px;
  cursor:pointer;
  text-align:left;
  transition:border-color .15s,background .15s;
}
.scene-card:hover{
  border-color:var(--accent);
  background:var(--accent-tint);
}
.scene-card .stitle{
  font-size:14.5px;
  font-weight:600;
  color:var(--ink);
  margin-bottom:4px;
}
.scene-card .sdesc{
  font-size:12px;
  color:var(--ink-muted);
  margin-bottom:8px;
  white-space:nowrap;
  overflow:hidden;
  text-overflow:ellipsis;
}
.scene-card .smeta{
  font-size:12px;
  color:var(--accent-ink);
  font-weight:500;
}

/* 品类网格 */
.cat-grid{
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(148px,1fr));
  gap:8px;
}
.cat-card{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius-md);
  padding:11px 13px;
  cursor:pointer;
  display:flex;
  align-items:center;
  justify-content:space-between;
  transition:border-color .15s;
}
.cat-card:hover{border-color:var(--accent)}
.cat-card .cname{font-size:13.5px;font-weight:600;color:var(--ink)}
.cat-card .ccnt{font-size:12px;color:var(--ink-muted);font-variant-numeric:tabular-nums}

/* ---------- 检索结果控制栏 ---------- */
.intent-banner{
  background:var(--accent-tint);
  border:1px solid color-mix(in srgb,var(--accent) 26%,transparent);
  color:var(--accent-ink);
  border-radius:var(--radius-md);
  padding:11px 15px;
  margin-bottom:14px;
  font-size:13px;
  display:flex;
  flex-wrap:wrap;
  align-items:center;
  justify-content:space-between;
  gap:8px;
}
.intent-banner strong{font-weight:600}
.intent-tags{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.intent-chip{
  background:var(--surface);
  border:1px solid color-mix(in srgb,var(--accent) 30%,transparent);
  color:var(--accent-ink);
  border-radius:999px;
  padding:2px 9px;
  font-size:12px;
}

.toolbar{
  display:flex;
  flex-wrap:wrap;
  align-items:center;
  justify-content:space-between;
  gap:10px;
  margin-bottom:16px;
  padding-bottom:12px;
  border-bottom:1px solid var(--border);
}
.seg-tabs{
  display:inline-flex;
  background:var(--surface-alt);
  padding:3px;
  border-radius:var(--radius-sm);
  gap:2px;
}
.seg-tabs button{
  border:0;
  background:transparent;
  color:var(--ink-sub);
  padding:5px 12px;
  border-radius:4px;
  font-size:13px;
  cursor:pointer;
  font-weight:500;
}
.seg-tabs button.on{
  background:var(--surface);
  color:var(--ink);
  font-weight:600;
  box-shadow:0 1px 2px rgba(0,0,0,.06);
}
.controls-right{
  display:flex;
  flex-wrap:wrap;
  align-items:center;
  gap:8px;
}
.ctrl-select{
  border:1px solid var(--border);
  background:var(--surface);
  border-radius:var(--radius-sm);
  padding:6px 10px;
  font-size:12.5px;
  color:var(--ink-sub);
  cursor:pointer;
}
.active-filter{
  display:inline-flex;
  align-items:center;
  gap:6px;
  background:var(--surface);
  border:1px solid var(--accent);
  color:var(--accent-ink);
  border-radius:999px;
  padding:3px 10px;
  font-size:12px;
}
.active-filter button{
  border:0;background:none;color:inherit;cursor:pointer;padding:0;font-size:13px;line-height:1;
}

/* ---------- 好物卡片网格 ---------- */
.pgrid{
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(310px,1fr));
  gap:12px;
}
.pcard{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius-md);
  padding:15px 16px 13px;
  cursor:pointer;
  display:flex;
  flex-direction:column;
  transition:border-color .15s;
}
.pcard:hover{border-color:var(--accent)}
.pcard-top{
  display:flex;
  align-items:flex-start;
  justify-content:space-between;
  gap:10px;
  margin-bottom:7px;
}
.pcard-name{
  font-size:15px;
  font-weight:600;
  color:var(--ink);
  line-height:1.4;
}
.pcard-price{
  flex-shrink:0;
  font-size:12.5px;
  font-weight:600;
  color:var(--price);
  background:var(--price-bg);
  padding:2px 8px;
  border-radius:999px;
  font-variant-numeric:tabular-nums;
}
.pcard-tags{
  display:flex;
  flex-wrap:wrap;
  gap:5px;
  margin-bottom:9px;
}
.tag-cat{
  font-size:11.5px;
  padding:1px 7px;
  border-radius:4px;
  background:var(--accent-tint);
  color:var(--accent-ink);
  font-weight:500;
}
.tag-scene{
  font-size:11.5px;
  padding:1px 7px;
  border-radius:4px;
  background:var(--surface-alt);
  color:var(--ink-sub);
}
.pcard-desc{
  font-size:13px;
  color:var(--ink-sub);
  line-height:1.68;
  margin-bottom:12px;
  flex:1;
  display:-webkit-box;
  -webkit-line-clamp:3;
  -webkit-box-orient:vertical;
  overflow:hidden;
}
.pcard-foot{
  border-top:1px solid var(--border);
  padding-top:9px;
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:10px;
  font-size:11.5px;
  color:var(--ink-muted);
}
.pcard-art{
  white-space:nowrap;
  overflow:hidden;
  text-overflow:ellipsis;
}
.pcard-go{
  flex-shrink:0;
  color:var(--accent);
  font-weight:500;
}

/* ---------- 文章列表卡片 ---------- */
.alist{
  display:grid;
  grid-template-columns:repeat(auto-fill,minmax(440px,1fr));
  gap:10px;
}
.acard{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius-md);
  padding:14px 16px;
  cursor:pointer;
  transition:border-color .15s;
}
.acard:hover{border-color:var(--accent)}
.acard-title{
  font-size:15px;
  font-weight:600;
  color:var(--ink);
  line-height:1.45;
  margin-bottom:6px;
}
.acard-meta{
  display:flex;
  flex-wrap:wrap;
  align-items:center;
  gap:8px;
  font-size:12px;
  color:var(--ink-muted);
  margin-bottom:8px;
}
.acard-album{
  background:var(--surface-alt);
  color:var(--ink-sub);
  padding:1px 7px;
  border-radius:4px;
}
.acard-snip{
  font-size:13px;
  color:var(--ink-sub);
  line-height:1.65;
  display:-webkit-box;
  -webkit-line-clamp:2;
  -webkit-box-orient:vertical;
  overflow:hidden;
}

.load-more-wrap{
  margin-top:18px;
  text-align:center;
}
.load-more-btn{
  border:1px solid var(--border-strong);
  background:var(--surface);
  color:var(--ink);
  padding:8px 22px;
  border-radius:var(--radius-sm);
  font-size:13px;
  cursor:pointer;
}
.load-more-btn:hover{border-color:var(--accent);color:var(--accent)}

.empty-state{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius-lg);
  padding:44px 24px;
  text-align:center;
  color:var(--ink-sub);
}
.empty-state h4{margin:0 0 8px;font-size:16px;color:var(--ink)}
.empty-state p{margin:0 0 16px;font-size:13.5px;color:var(--ink-muted)}

mark{
  background:var(--mark);
  color:var(--mark-ink);
  border-radius:2px;
  padding:0 2px;
}

/* ---------- 抽屉式原文阅读器 ---------- */
.drawer-backdrop{
  position:fixed;
  inset:0;
  background:var(--backdrop);
  z-index:40;
  opacity:0;
  pointer-events:none;
  transition:opacity .2s ease;
}
.drawer-backdrop.open{opacity:1;pointer-events:auto}
.drawer{
  position:fixed;
  top:0;right:0;bottom:0;
  width:min(760px,96vw);
  background:var(--surface);
  border-left:1px solid var(--border);
  z-index:50;
  display:flex;
  flex-direction:column;
  transform:translateX(100%);
  transition:transform .24s cubic-bezier(.22,1,.36,1);
}
.drawer.open{transform:translateX(0)}
.drawer-bar{
  padding:12px 22px;
  border-bottom:1px solid var(--border);
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:10px;
  background:var(--surface);
  flex-shrink:0;
}
.drawer-nav{display:flex;align-items:center;gap:6px}
.drawer-btn{
  border:1px solid var(--border);
  background:var(--surface);
  color:var(--ink-sub);
  border-radius:var(--radius-sm);
  padding:5px 11px;
  font-size:12.5px;
  cursor:pointer;
}
.drawer-btn:hover{border-color:var(--accent);color:var(--accent)}
.drawer-btn:disabled{opacity:.38;cursor:default}
.drawer-close{
  border:1px solid var(--border);
  background:var(--surface-alt);
  color:var(--ink);
  border-radius:var(--radius-sm);
  padding:5px 12px;
  font-size:13px;
  cursor:pointer;
  font-weight:500;
}
.drawer-close:hover{border-color:var(--border-strong)}

.drawer-scroll{
  flex:1;
  overflow-y:auto;
  padding:28px 34px 80px;
  scroll-behavior:smooth;
}
.drawer-scroll::-webkit-scrollbar{width:8px}
.drawer-scroll::-webkit-scrollbar-thumb{background:var(--border);border-radius:4px}

.art-kicker{
  display:flex;
  flex-wrap:wrap;
  gap:6px;
  margin-bottom:10px;
}
.art-h1{
  margin:0 0 12px;
  font-family:var(--serif);
  font-size:25px;
  line-height:1.42;
  font-weight:700;
}
.art-meta{
  display:flex;
  flex-wrap:wrap;
  align-items:center;
  gap:14px;
  font-size:12.5px;
  color:var(--ink-muted);
  padding-bottom:18px;
  border-bottom:1px solid var(--border);
  margin-bottom:18px;
}
.toc-box{
  background:var(--canvas);
  border:1px solid var(--border);
  border-radius:var(--radius-md);
  padding:12px 14px;
  margin-bottom:24px;
}
.toc-title{
  font-size:12px;
  font-weight:600;
  color:var(--ink-muted);
  margin-bottom:8px;
}
.toc-pills{
  display:flex;
  flex-wrap:wrap;
  gap:6px;
}
.toc-pill{
  border:1px solid var(--border);
  background:var(--surface);
  color:var(--ink-sub);
  border-radius:var(--radius-sm);
  padding:3px 9px;
  font-size:12px;
  cursor:pointer;
}
.toc-pill:hover,.toc-pill.on{
  border-color:var(--accent);
  background:var(--accent-tint);
  color:var(--accent-ink);
}

.art-body{
  font-family:var(--serif);
  font-size:16px;
  line-height:1.96;
  color:var(--ink);
  max-width:68ch;
}
.art-body p{margin:0 0 1.05em}
.art-body .item-block{
  margin:1.6em 0 1.2em;
  padding:10px 14px;
  border-radius:var(--radius-md);
  border-left:3px solid transparent;
  scroll-margin-top:20px;
  transition:background .3s,border-color .3s;
}
.art-body .item-block.focus-item{
  background:var(--accent-tint);
  border-left-color:var(--accent);
}
.art-body .item-h{
  font-family:var(--sans);
  font-weight:700;
  font-size:15.5px;
  color:var(--ink);
  margin:0 0 .55em;
  display:flex;
  align-items:baseline;
  gap:9px;
  line-height:1.45;
}
.art-body .item-no{
  flex:0 0 auto;
  font-size:11.5px;
  font-weight:700;
  color:#fff;
  background:var(--accent);
  border-radius:4px;
  padding:1px 7px;
}
.art-body .price-hl{
  color:var(--price);
  font-weight:600;
}

/* ---------- 响应式 ---------- */
@media (max-width:960px){
  .rail{
    position:fixed;
    left:0;top:0;bottom:0;
    transform:translateX(-100%);
    transition:transform .22s ease;
    box-shadow:0 12px 32px rgba(0,0,0,.18);
  }
  .rail.open{transform:translateX(0)}
  .mobile-menu-btn{display:inline-flex;align-items:center;gap:4px}
  .search-header{padding:12px 16px 10px}
  .canvas-body{padding:16px 16px 64px}
  .pgrid{grid-template-columns:1fr}
  .alist{grid-template-columns:1fr}
  .drawer-scroll{padding:20px 18px 64px}
  .art-h1{font-size:21px}
}
</style>
</head>
<body>
<div class="app">
  <!-- 左侧结构化导航栏 -->
  <aside class="rail" id="rail">
    <div class="rail-head">
      <div onclick="resetAll()">
        <h1 class="brand-title">宵夜的呓语</h1>
        <div class="brand-meta" id="brandMeta"></div>
      </div>
      <button class="icon-btn" id="themeBtn" title="切换深色/浅色主题" aria-label="切换主题">◐</button>
    </div>
    <div class="rail-scroll" id="railNav"></div>
  </aside>

  <!-- 主工作区 -->
  <div class="workspace">
    <header class="search-header">
      <div class="search-row">
        <button class="mobile-menu-btn" id="menuBtn">☰ 分类</button>
        <div class="search-box">
          <span class="search-icon">⌕</span>
          <input id="qInput" type="search" placeholder="搜具体商品、品类或场景，如：枕头、床上用品、送家长、打工人…" autocomplete="off">
          <button class="search-clear" id="qClear" title="清空搜索">✕</button>
          <span class="search-kbd">/</span>
        </div>
      </div>
      <div class="quick-bar" id="quickBar"></div>
    </header>

    <main class="canvas-body" id="canvasBody"></main>
  </div>
</div>

<!-- 抽屉式原文阅读器 -->
<div class="drawer-backdrop" id="drawerBg"></div>
<aside class="drawer" id="drawer" aria-hidden="true">
  <div class="drawer-bar">
    <div class="drawer-nav">
      <button class="drawer-btn" id="prevArt">上一篇</button>
      <button class="drawer-btn" id="nextArt">下一篇</button>
      <span id="artPos" style="font-size:12px;color:var(--ink-muted);margin-left:4px"></span>
    </div>
    <button class="drawer-close" id="closeDrawer">关闭 (Esc)</button>
  </div>
  <div class="drawer-scroll" id="drawerBody"></div>
</aside>

<script>
const KB = @@KB_DATA@@;
const A = KB.articles || [];
const P = KB.products || [];
const byId = Object.fromEntries(A.map(a => [a.id, a]));

// 将每条商品关联至其完整描述（零体积冗余，全文可搜）
P.forEach(p => {
  const art = byId[p.article_id];
  const fullItem = art && art.items ? art.items.find(it => it.no === p.no && it.name === p.name) : null;
  p.full_desc = fullItem ? fullItem.desc : (p.desc || '');
  const nums = (p.prices || []).map(Number).filter(n => n > 0 && !Number.isNaN(n));
  p.min_price = nums.length ? Math.min(...nums) : null;
});

/* ---------- 语义扩展与意图映射字典 ---------- */
// 品类别名：仅包含「品类级」词汇，避免搜单个具体物品（如“枕头”）时拉出整个品类
const CATEGORY_ALIASES = {
  "床品家纺": ["床上用品","床品","家纺","寝具","床品家纺","床上四件套"],
  "服饰鞋包": ["服饰","服装","衣服","穿搭","鞋包","服饰鞋包","配饰","首饰","珠宝"],
  "食品饮料": ["食品","饮料","吃的","美食","零食","水果","酒水","饮品","食品饮料"],
  "护肤彩妆": ["护肤","护肤品","彩妆","化妆品","美妆","护肤彩妆"],
  "洗护个护": ["洗护","个护","个人护理","洗护个护","日化"],
  "家居日用": ["家居","日用","日用品","清洁","家居清洁","收纳","家居日用"],
  "厨房厨具": ["厨房","厨具","厨房用品","餐具","厨房厨具"],
  "健康保健": ["健康","保健","保健品","养生","滋补","营养品","健康保健"],
  "数码家电": ["数码","电子","电子产品","家电","小家电","数码配件","数码家电"],
  "出行装备": ["出行","出行装备","旅行装备","露营装备","出差装备"],
  "母婴宠物": ["母婴","母婴用品","宠物","宠物用品","母婴宠物"],
  "礼物文创": ["文创","礼物文创","伴手礼"]
};

const SCENE_ALIASES = {
  "送长辈/家长": ["送家长","家长","送父母","父母","送爸妈","爸妈","送长辈","长辈","送老人","老人","老年人","中老年","送妈妈","妈妈","母亲节","送爸爸","爸爸","父亲节","婆婆","公公","外婆","爷爷","奶奶","孝敬"],
  "送闺蜜/朋友": ["送闺蜜","闺蜜","送朋友","朋友","姐妹","同事","女生礼物","伴娘","好友","生日礼物"],
  "送伴侣/男生": ["送男友","男友","男朋友","送老公","老公","送男生","男生礼物","男士礼物","送女友","女友","老婆","伴侣","情人节","七夕","520","结婚礼物"],
  "送礼/节日/乔迁": ["送礼","礼物","礼盒","伴手礼","乔迁","搬家","新居","生日","圣诞","新年","过年","年货","中秋","端午","送人"],
  "打工人/办公": ["打工人","上班","办公","工位","办公室","通勤","午睡","午休","加班","久坐","职场","提神"],
  "睡眠/护颈": ["睡眠","助眠","失眠","深睡","护颈","颈椎","落枕","熬夜"],
  "出行/旅游/露营": ["出行","出差","旅行","旅游","度假","露营","酒店","飞机","高铁","便携"],
  "居家/提升幸福感": ["居家","租房","独居","幸福感","宅家","卧室","浴室"],
  "送小孩/宝妈": ["送娃","送小孩","小孩","宝宝","小朋友","儿童","熊孩子","六一","儿童节","宝妈","孕妇"],
  "百元性价比": ["百元","100元","百元礼物","平价","便宜","性价比","几十块","划算","50-200","100块"]
};

const SCENE_HINTS = {
  "送长辈/家长": "父母、爸妈、长辈、母亲节/过年",
  "送闺蜜/朋友": "女生礼物、同事、生日伴手礼",
  "送伴侣/男生": "男友、老公、情人节/七夕/结婚",
  "送礼/节日/乔迁": "走心礼盒、乔迁新居、节日体面送",
  "打工人/办公": "工位搭子、通勤、午睡、久坐缓解",
  "睡眠/护颈": "护颈枕、午睡枕、助眠、提升睡眠",
  "出行/旅游/露营": "出差收纳、一次性隔脏、露营装备",
  "居家/提升幸福感": "租房改造、卧室浴室、生活质感",
  "送小孩/宝妈": "送娃灵感、儿童节、亲子实用好物",
  "百元性价比": "几十到两百元高质价比闭眼入"
};

// 常见具体物品的同义词扩展与噪音排除
const TERM_SYNONYMS = [
  {
    triggers: ["枕头","枕","护颈枕","午睡枕","趴趴枕","u型枕","乳胶枕","记忆枕","睡眠枕","枕芯"],
    expand: ["枕头","午睡枕","护颈枕","U型枕","U 型枕","趴趴枕","睡眠枕","乳胶枕","记忆枕","枕芯","枕套","颈枕"],
    excludeName: ["榴莲","神枕丹"]
  },
  {
    triggers: ["被子","夏凉被","空调被","羽绒被","蚕丝被","四件套","床单","床笠","凉席"],
    expand: ["被子","夏凉被","空调被","羽绒被","蚕丝被","四件套","三件套","床单","床笠","被套","凉席","盖毯","毛毯"]
  },
  {
    triggers: ["防晒","防晒霜","防晒衣"],
    expand: ["防晒","防晒霜","防晒乳","防晒衣","防晒服","防晒帽","遮阳伞","墨镜"]
  },
  {
    triggers: ["水杯","杯子","保温杯"],
    expand: ["水杯","保温杯","玻璃杯","马克杯","咖啡杯","随行杯","吸管杯","茶杯"]
  },
  {
    triggers: ["锅","炒锅","煎锅"],
    expand: ["炒锅","煎锅","不粘锅","雪平锅","大肚锅","砂锅","炖锅","汤锅","奶锅","蒸锅","锅具"]
  },
  {
    triggers: ["睡衣","家居服"],
    expand: ["睡衣","家居服","浴袍","睡裙"]
  },
  {
    triggers: ["首饰","饰品","项链","耳环","戒指","珍珠"],
    expand: ["首饰","饰品","项链","耳环","耳圈","耳钉","戒指","手链","手镯","珍珠","胸针"]
  }
];

const QUICK_QUERIES = [
  {label:"枕头", q:"枕头"},
  {label:"床上用品", q:"床上用品"},
  {label:"送家长", q:"送家长"},
  {label:"送闺蜜", q:"送闺蜜"},
  {label:"打工人", q:"打工人"},
  {label:"助眠护颈", q:"睡眠"},
  {label:"出差旅行", q:"出行"},
  {label:"100元礼物", q:"百元礼物"}
];

/* ---------- 状态管理 ---------- */
const state = {
  view: 'home',       // 'home' | 'results' | 'all_products' | 'all_articles'
  q: '',
  cat: '',
  scene: '',
  album: '',
  resultTab: 'all',   // 'all' | 'products' | 'articles'
  sort: 'relevance',  // 'relevance' | 'newest' | 'price_asc' | 'price_desc'
  priceRange: '',     // '' | '0-50' | '50-150' | '150-300' | '300+'
  pLimit: 36,
  aLimit: 24,
  openArtId: null,
  focusItemNo: null,
  lastArticles: A
};

/* ---------- 统计预计算 ---------- */
const catCounts = {};
const sceneCounts = {};
const sceneArtCounts = {};
const albumCounts = {};
(KB.categories || []).forEach(c => catCounts[c] = 0);
(KB.scenes || []).forEach(s => { sceneCounts[s] = 0; sceneArtCounts[s] = 0; });
P.forEach(p => {
  (p.tags || []).forEach(t => catCounts[t] = (catCounts[t] || 0) + 1);
  (p.scenes || []).forEach(s => sceneCounts[s] = (sceneCounts[s] || 0) + 1);
});
A.forEach(a => {
  albumCounts[a.album] = (albumCounts[a.album] || 0) + 1;
  (a.scenes || []).forEach(s => sceneArtCounts[s] = (sceneArtCounts[s] || 0) + 1);
});
const albumsSorted = Object.keys(albumCounts).sort((x, y) => albumCounts[y] - albumCounts[x]);
const catsSorted = (KB.categories || Object.keys(catCounts)).filter(c => catCounts[c] > 0);
const scenesSorted = (KB.scenes || Object.keys(sceneCounts)).filter(s => sceneCounts[s] > 0);

/* ---------- 工具函数 ---------- */
function esc(s) {
  return String(s || '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
}
function escapeRe(s) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}
function highlightTerms(text, terms) {
  if (!text) return '';
  if (!terms || !terms.length) return esc(text);
  const uniq = [...new Set(terms.filter(t => t && t.length >= 1))].sort((a, b) => b.length - a.length).slice(0, 14);
  if (!uniq.length) return esc(text);
  const re = new RegExp('(' + uniq.map(escapeRe).join('|') + ')', 'gi');
  return esc(text).replace(re, '<mark>$1</mark>');
}
function makeSnippet(text, terms, maxLen = 150) {
  if (!text) return '';
  const clean = text.replace(/\s+/g, ' ').trim();
  if (!terms || !terms.length) return clean.slice(0, maxLen) + (clean.length > maxLen ? '…' : '');
  const low = clean.toLowerCase();
  let bestIdx = -1;
  for (const t of terms) {
    const idx = low.indexOf(t.toLowerCase());
    if (idx >= 0) { bestIdx = idx; break; }
  }
  if (bestIdx < 0) return clean.slice(0, maxLen) + (clean.length > maxLen ? '…' : '');
  const start = Math.max(0, bestIdx - 32);
  const end = Math.min(clean.length, start + maxLen);
  return (start > 0 ? '…' : '') + clean.slice(start, end) + (end < clean.length ? '…' : '');
}
function formatPrice(p) {
  if (p.min_price == null) return '';
  const nums = (p.prices || []).map(Number).filter(n => n > 0);
  const multi = new Set(nums).size > 1;
  return `¥${p.min_price}${multi ? '起' : ''}`;
}
function matchPriceRange(p, range) {
  if (!range) return true;
  if (p.min_price == null) return false;
  if (range === '0-50') return p.min_price <= 50;
  if (range === '50-150') return p.min_price > 50 && p.min_price <= 150;
  if (range === '150-300') return p.min_price > 150 && p.min_price <= 300;
  if (range === '300+') return p.min_price > 300;
  return true;
}

/* ---------- 智能查询解析器 ---------- */
function parseQuery(rawQ) {
  const q = (rawQ || '').trim();
  if (!q) return { raw: '', tokens: [], matchedCats: [], matchedScenes: [], expandedTerms: [], excludeNames: [], hlTerms: [] };

  const tokens = q.split(/[\s,，、/+]+/).filter(Boolean);
  const matchedCats = new Set();
  const matchedScenes = new Set();
  const expandedTerms = new Set();
  const excludeNames = new Set();
  const hlTerms = new Set(tokens);

  const checkToken = (tok) => {
    const low = tok.toLowerCase();
    // 1. 检查是否命中品类别名
    for (const [cat, aliases] of Object.entries(CATEGORY_ALIASES)) {
      if (cat === tok || aliases.some(al => al.toLowerCase() === low || (low.length >= 2 && al.toLowerCase().includes(low) && low.length >= al.length - 1))) {
        matchedCats.add(cat);
        aliases.forEach(al => expandedTerms.add(al));
      }
    }
    // 2. 检查是否命中场景别名
    for (const [sc, aliases] of Object.entries(SCENE_ALIASES)) {
      if (sc.includes(tok) || aliases.some(al => al.toLowerCase() === low || (low.length >= 2 && (low.includes(al.toLowerCase()) || al.toLowerCase().includes(low))))) {
        matchedScenes.add(sc);
        aliases.forEach(al => { expandedTerms.add(al); hlTerms.add(al); });
      }
    }
    // 3. 检查具体物品同义词组
    for (const grp of TERM_SYNONYMS) {
      if (grp.triggers.some(tr => tr.toLowerCase() === low || low.includes(tr.toLowerCase()))) {
        grp.expand.forEach(e => { expandedTerms.add(e); hlTerms.add(e); });
        if (grp.excludeName) grp.excludeName.forEach(ex => excludeNames.add(ex));
      }
    }
  };

  checkToken(q);
  tokens.forEach(checkToken);

  return {
    raw: q,
    tokens,
    matchedCats: [...matchedCats],
    matchedScenes: [...matchedScenes],
    expandedTerms: [...expandedTerms],
    excludeNames: [...excludeNames],
    hlTerms: [...hlTerms]
  };
}

/* ---------- 相关性打分与检索 ---------- */
function runSearch() {
  const parsed = parseQuery(state.q);
  const hasQuery = parsed.raw.length > 0;

  // 1. 检索商品
  const prodHits = [];
  for (const p of P) {
    if (state.cat && !(p.tags || []).includes(state.cat)) continue;
    if (state.scene && !(p.scenes || []).includes(state.scene)) continue;
    if (state.album && p.album !== state.album) continue;
    if (!matchPriceRange(p, state.priceRange)) continue;

    if (!hasQuery) {
      prodHits.push({ item: p, score: 1 });
      continue;
    }

    const nameLow = (p.name || '').toLowerCase();
    // 排除明显同名噪音（如搜“枕头”排除“金枕榴莲”“神枕丹”）
    if (parsed.excludeNames.some(ex => nameLow.includes(ex.toLowerCase()))) continue;

    const descLow = (p.full_desc || '').toLowerCase();
    const artLow = (p.article_title || '').toLowerCase();
    const tags = p.tags || [];
    const scenes = p.scenes || [];

    // 多词搜索时要求每个词都有某种形式的命中（直接/同义词/品类/场景）
    let allTokensOk = true;
    let score = 0;

    for (const tok of parsed.tokens) {
      const tLow = tok.toLowerCase();
      let tokScore = 0;

      if (nameLow.includes(tLow)) tokScore += 110;
      if (artLow.includes(tLow)) tokScore += 36;
      if (descLow.includes(tLow)) tokScore += 24;

      // 品类命中
      for (const mc of parsed.matchedCats) {
        if (tags.includes(mc)) {
          // 确认当前 token 属于这个品类
          const als = CATEGORY_ALIASES[mc] || [];
          if (mc.includes(tok) || als.some(a => a.toLowerCase() === tLow || a.toLowerCase().includes(tLow))) {
            tokScore += 65;
          }
        }
      }
      // 场景命中（若标题或正文直接含场景关键词，给予更高加权）
      for (const ms of parsed.matchedScenes) {
        if (scenes.includes(ms)) {
          const als = SCENE_ALIASES[ms] || [];
          if (ms.includes(tok) || als.some(a => tLow.includes(a.toLowerCase()) || a.toLowerCase().includes(tLow))) {
            tokScore += 55;
            if (als.some(a => artLow.includes(a.toLowerCase()))) tokScore += 45;
            else if (als.some(a => descLow.includes(a.toLowerCase()))) tokScore += 20;
          }
        }
      }
      // 同义词扩展命中：先检查商品名命中，再检查正文命中，避免被正文早出现词截断
      for (const grp of TERM_SYNONYMS) {
        if (grp.triggers.some(tr => tr.toLowerCase() === tLow || tLow.includes(tr.toLowerCase()))) {
          if (grp.expand.some(ex => nameLow.includes(ex.toLowerCase()))) {
            tokScore += 95;
          } else if (grp.expand.some(ex => descLow.includes(ex.toLowerCase()))) {
            tokScore += 18;
          }
        }
      }

      if (tokScore === 0) {
        allTokensOk = false;
        break;
      }
      score += tokScore;
    }

    if (!allTokensOk) continue;

    // 针对具体物品搜索（如“枕头”）：若商品名未命中且正文只顺带提了一句，降低噪音权重；
    // 若同时触发了同义词且商品名命中，额外加权确保真正枕头稳居前排
    if (parsed.raw.length >= 2 && nameLow.includes(parsed.raw.toLowerCase())) score += 45;
    prodHits.push({ item: p, score });
  }

  // 排序商品
  const sortMode = (!hasQuery && state.sort === 'relevance') ? 'newest' : state.sort;
  prodHits.sort((a, b) => {
    if (sortMode === 'relevance' && b.score !== a.score) return b.score - a.score;
    if (sortMode === 'price_asc') {
      const pa = a.item.min_price ?? 1e9, pb = b.item.min_price ?? 1e9;
      if (pa !== pb) return pa - pb;
    }
    if (sortMode === 'price_desc') {
      const pa = a.item.min_price ?? -1, pb = b.item.min_price ?? -1;
      if (pa !== pb) return pb - pa;
    }
    return (b.item.ts || 0) - (a.item.ts || 0);
  });

  // 2. 检索文章
  const artHits = [];
  for (const a of A) {
    if (state.cat && !(a.tags || []).includes(state.cat)) continue;
    if (state.scene && !(a.scenes || []).includes(state.scene)) continue;
    if (state.album && a.album !== state.album) continue;

    if (!hasQuery) {
      artHits.push({ item: a, score: 1 });
      continue;
    }

    const titleLow = (a.title || '').toLowerCase();
    const textLow = (a.text || '').toLowerCase();
    let allTokensOk = true;
    let score = 0;

    for (const tok of parsed.tokens) {
      const tLow = tok.toLowerCase();
      let tokScore = 0;
      if (titleLow.includes(tLow)) tokScore += 100;
      if (textLow.includes(tLow)) tokScore += 28;
      for (const mc of parsed.matchedCats) {
        if ((a.tags || []).includes(mc)) tokScore += 50;
      }
      for (const ms of parsed.matchedScenes) {
        if ((a.scenes || []).includes(ms)) {
          tokScore += 55;
          const als = SCENE_ALIASES[ms] || [];
          if (als.some(al => titleLow.includes(al.toLowerCase()))) tokScore += 95;
        }
      }
      for (const ex of parsed.expandedTerms) {
        const exLow = ex.toLowerCase();
        if (titleLow.includes(exLow)) { tokScore += 60; break; }
        if (textLow.includes(exLow)) { tokScore += 16; break; }
      }
      if (tokScore === 0) { allTokensOk = false; break; }
      score += tokScore;
    }

    if (!allTokensOk) continue;
    artHits.push({ item: a, score });
  }

  artHits.sort((a, b) => {
    if (hasQuery && state.sort === 'relevance' && b.score !== a.score) return b.score - a.score;
    return (b.item.ts || 0) - (a.item.ts || 0);
  });

  return {
    parsed,
    products: prodHits.map(x => x.item),
    articles: artHits.map(x => x.item)
  };
}

/* ---------- 渲染导航栏 ---------- */
function renderRail() {
  document.getElementById('brandMeta').textContent = `${A.length} 篇文章 · ${P.length} 件好物`;
  const isHome = state.view === 'home' && !state.q && !state.cat && !state.scene && !state.album;
  const isAllP = state.view === 'all_products' && !state.q && !state.cat && !state.scene && !state.album;
  const isAllA = state.view === 'all_articles' && !state.q && !state.cat && !state.scene && !state.album;

  let html = `
    <div class="nav-group">
      <div class="nav-label">总览</div>
      <button class="nav-item ${isHome?'on':''}" onclick="goHome()"><span>首页发现</span></button>
      <button class="nav-item ${isAllP?'on':''}" onclick="goAllProducts()"><span>全部好物</span><span class="cnt">${P.length}</span></button>
      <button class="nav-item ${isAllA?'on':''}" onclick="goAllArticles()"><span>全部文章</span><span class="cnt">${A.length}</span></button>
    </div>
    <div class="nav-group">
      <div class="nav-label">按场景找</div>
      ${scenesSorted.map(s => `
        <button class="nav-item ${state.scene===s?'on':''}" onclick="selectScene('${esc(s)}')">
          <span>${esc(s)}</span><span class="cnt">${sceneCounts[s]}</span>
        </button>`).join('')}
    </div>
    <div class="nav-group">
      <div class="nav-label">按品类找</div>
      ${catsSorted.map(c => `
        <button class="nav-item ${state.cat===c?'on':''}" onclick="selectCat('${esc(c)}')">
          <span>${esc(c)}</span><span class="cnt">${catCounts[c]}</span>
        </button>`).join('')}
    </div>
    <div class="nav-group">
      <div class="nav-label">按专栏找</div>
      ${albumsSorted.map(al => `
        <button class="nav-item ${state.album===al?'on':''}" onclick="selectAlbum('${esc(al)}')">
          <span>${esc(al)}</span><span class="cnt">${albumCounts[al]}</span>
        </button>`).join('')}
    </div>`;
  document.getElementById('railNav').innerHTML = html;
}

function renderQuickBar() {
  const bar = document.getElementById('quickBar');
  bar.innerHTML = `<span class="quick-label">试试搜：</span>` + QUICK_QUERIES.map(x =>
    `<button class="qpill ${state.q===x.q?'on':''}" onclick="quickSearch('${esc(x.q)}')">${esc(x.label)}</button>`
  ).join('');
}

/* ---------- 商品与文章卡片模板 ---------- */
function renderProductCard(p, hlTerms) {
  const priceStr = formatPrice(p);
  const snippet = makeSnippet(p.full_desc || p.desc, hlTerms, 138);
  const catHtml = (p.tags || []).slice(0, 2).map(t => `<span class="tag-cat">${esc(t)}</span>`).join('');
  const scHtml = (p.scenes || []).slice(0, 2).map(s => `<span class="tag-scene">${esc(s)}</span>`).join('');
  return `
    <article class="pcard" onclick="openArticle('${esc(p.article_id)}', ${Number(p.no) || 0})">
      <div class="pcard-top">
        <div class="pcard-name">${highlightTerms(p.name, hlTerms)}</div>
        ${priceStr ? `<span class="pcard-price">${esc(priceStr)}</span>` : ''}
      </div>
      <div class="pcard-tags">${catHtml}${scHtml}</div>
      <div class="pcard-desc">${highlightTerms(snippet, hlTerms)}</div>
      <div class="pcard-foot">
        <span class="pcard-art">${esc(p.date)} · ${esc(p.article_title)}</span>
        <span class="pcard-go">定位原文</span>
      </div>
    </article>`;
}

function renderArticleCard(a, hlTerms) {
  const snippet = makeSnippet(a.text, hlTerms, 130);
  const scHtml = (a.scenes || []).slice(0, 3).map(s => `<span class="tag-scene">${esc(s)}</span>`).join('');
  return `
    <article class="acard" onclick="openArticle('${esc(a.id)}', 0)">
      <div class="acard-title">${highlightTerms(a.title, hlTerms)}</div>
      <div class="acard-meta">
        <span>${esc(a.date)}</span>
        <span class="acard-album">${esc(a.album)}</span>
        <span>${(a.items || []).length} 件好物</span>
        ${scHtml}
      </div>
      <div class="acard-snip">${highlightTerms(snippet, hlTerms)}</div>
    </article>`;
}

/* ---------- 渲染主画布 ---------- */
function renderMain() {
  const body = document.getElementById('canvasBody');
  const hasFilter = Boolean(state.q || state.cat || state.scene || state.album);

  if (state.view === 'home' && !hasFilter) {
    renderHome(body);
    return;
  }

  const res = runSearch();
  state.lastArticles = res.articles.length ? res.articles : A;
  const hlTerms = res.parsed.hlTerms;

  // 若在全部文章或全部好物视图，默认对齐对应 tab
  let activeTab = state.resultTab;
  if (!hasFilter && state.view === 'all_products') activeTab = 'products';
  if (!hasFilter && state.view === 'all_articles') activeTab = 'articles';

  let html = '';

  // 1. 智能意图识别提示条
  const intentParts = [];
  if (res.parsed.matchedCats.length) {
    intentParts.push(`品类：<strong>${res.parsed.matchedCats.map(esc).join('、')}</strong>`);
  }
  if (res.parsed.matchedScenes.length) {
    intentParts.push(`场景：<strong>${res.parsed.matchedScenes.map(esc).join('、')}</strong>`);
  }
  if (state.q && (intentParts.length || res.parsed.expandedTerms.length)) {
    const sampleExp = res.parsed.expandedTerms.filter(t => t !== state.q).slice(0, 7);
    html += `
      <div class="intent-banner">
        <div>已为你智能扩展检索「<strong>${esc(state.q)}</strong>」${intentParts.length ? ' — ' + intentParts.join(' / ') : ''}</div>
        ${sampleExp.length ? `<div class="intent-tags">${sampleExp.map(t => `<span class="intent-chip">${esc(t)}</span>`).join('')}</div>` : ''}
      </div>`;
  }

  // 2. 工具栏：结果切换 + 筛选状态 + 价格/排序
  const activeFilters = [];
  if (state.cat) activeFilters.push(`<span class="active-filter">品类：${esc(state.cat)} <button onclick="clearCat()" aria-label="移除">✕</button></span>`);
  if (state.scene) activeFilters.push(`<span class="active-filter">场景：${esc(state.scene)} <button onclick="clearScene()" aria-label="移除">✕</button></span>`);
  if (state.album) activeFilters.push(`<span class="active-filter">专栏：${esc(state.album)} <button onclick="clearAlbum()" aria-label="移除">✕</button></span>`);

  html += `
    <div class="toolbar">
      <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px">
        <div class="seg-tabs">
          <button class="${activeTab==='all'?'on':''}" onclick="setResultTab('all')">全部 (${res.products.length + res.articles.length})</button>
          <button class="${activeTab==='products'?'on':''}" onclick="setResultTab('products')">好物推荐 (${res.products.length})</button>
          <button class="${activeTab==='articles'?'on':''}" onclick="setResultTab('articles')">相关文章 (${res.articles.length})</button>
        </div>
        ${activeFilters.join('')}
      </div>
      <div class="controls-right">
        <select class="ctrl-select" onchange="setPriceRange(this.value)" aria-label="价格区间">
          <option value="" ${state.priceRange===''?'selected':''}>全部价格</option>
          <option value="0-50" ${state.priceRange==='0-50'?'selected':''}>50元以内</option>
          <option value="50-150" ${state.priceRange==='50-150'?'selected':''}>50 - 150元</option>
          <option value="150-300" ${state.priceRange==='150-300'?'selected':''}>150 - 300元</option>
          <option value="300+" ${state.priceRange==='300+'?'selected':''}>300元以上</option>
        </select>
        <select class="ctrl-select" onchange="setSort(this.value)" aria-label="排序方式">
          <option value="relevance" ${state.sort==='relevance'?'selected':''}>相关度优先</option>
          <option value="newest" ${state.sort==='newest'?'selected':''}>最新推荐</option>
          <option value="price_asc" ${state.sort==='price_asc'?'selected':''}>价格从低到高</option>
          <option value="price_desc" ${state.sort==='price_desc'?'selected':''}>价格从高到低</option>
        </select>
      </div>
    </div>`;

  // 3. 空结果状态
  if (!res.products.length && !res.articles.length) {
    html += `
      <div class="empty-state">
        <h4>没有找到匹配的好物或文章</h4>
        <p>试试更简短的关键词（如“枕头”“被子”“送家长”），或者清除当前筛选条件。</p>
        <button class="load-more-btn" onclick="resetAll()">返回首页</button>
      </div>`;
    body.innerHTML = html;
    return;
  }

  // 4. 好物结果区
  if ((activeTab === 'all' || activeTab === 'products') && res.products.length) {
    const limit = activeTab === 'all' ? Math.min(state.pLimit, 18) : state.pLimit;
    const shown = res.products.slice(0, limit);
    html += `
      <div class="section-head" style="margin-top:4px">
        <h3>推荐好物 <span class="sub">共 ${res.products.length} 件</span></h3>
        ${activeTab === 'all' && res.products.length > limit ? `<button class="link-btn" onclick="setResultTab('products')">查看全部 ${res.products.length} 件</button>` : ''}
      </div>
      <div class="pgrid">${shown.map(p => renderProductCard(p, hlTerms)).join('')}</div>`;
    if (activeTab === 'products' && res.products.length > limit) {
      html += `<div class="load-more-wrap"><button class="load-more-btn" onclick="moreProducts()">加载更多（剩余 ${res.products.length - limit} 件）</button></div>`;
    }
  }

  // 5. 相关文章区
  if ((activeTab === 'all' || activeTab === 'articles') && res.articles.length) {
    const limit = activeTab === 'all' ? Math.min(state.aLimit, 8) : state.aLimit;
    const shown = res.articles.slice(0, limit);
    html += `
      <div class="section-head">
        <h3>相关文章 <span class="sub">共 ${res.articles.length} 篇</span></h3>
        ${activeTab === 'all' && res.articles.length > limit ? `<button class="link-btn" onclick="setResultTab('articles')">查看全部 ${res.articles.length} 篇</button>` : ''}
      </div>
      <div class="alist">${shown.map(a => renderArticleCard(a, hlTerms)).join('')}</div>`;
    if (activeTab === 'articles' && res.articles.length > limit) {
      html += `<div class="load-more-wrap"><button class="load-more-btn" onclick="moreArticles()">加载更多（剩余 ${res.articles.length - limit} 篇）</button></div>`;
    }
  }

  body.innerHTML = html;
}

function renderHome(body) {
  const latestProducts = P.slice(0, 9);
  const latestArticles = A.slice(0, 6);
  body.innerHTML = `
    <section class="hero-intro">
      <div>
        <h2>按商品、品类或送礼场景，秒找历史推荐</h2>
        <p>直接搜具体单品（如“枕头”）、搜整个品类（如“床上用品”），或搜使用场景（如“送家长”），同义词与相关文章自动聚合。</p>
      </div>
      <div class="hero-stats">
        <div class="stat-box"><div class="num">${P.length}</div><div class="lbl">推荐好物</div></div>
        <div class="stat-box"><div class="num">${A.length}</div><div class="lbl">完整文章</div></div>
        <div class="stat-box"><div class="num">${scenesSorted.length}</div><div class="lbl">精选场景</div></div>
      </div>
    </section>

    <div class="section-head">
      <h3>按生活与送礼场景速查</h3>
      <span class="sub">一键调出对应场景下的商品与合集文章</span>
    </div>
    <div class="scene-grid">
      ${scenesSorted.map(s => `
        <button class="scene-card" onclick="selectScene('${esc(s)}')">
          <div class="stitle">${esc(s)}</div>
          <div class="sdesc">${esc(SCENE_HINTS[s] || '')}</div>
          <div class="smeta">${sceneCounts[s]} 件好物 · ${sceneArtCounts[s]} 篇文章</div>
        </button>`).join('')}
    </div>

    <div class="section-head">
      <h3>按商品品类浏览</h3>
      <span class="sub">12 大清晰品类，告别翻目录</span>
    </div>
    <div class="cat-grid">
      ${catsSorted.map(c => `
        <button class="cat-card" onclick="selectCat('${esc(c)}')">
          <span class="cname">${esc(c)}</span>
          <span class="ccnt">${catCounts[c]}</span>
        </button>`).join('')}
    </div>

    <div class="section-head">
      <h3>近期推荐好物</h3>
      <button class="link-btn" onclick="goAllProducts()">浏览全部好物</button>
    </div>
    <div class="pgrid">
      ${latestProducts.map(p => renderProductCard(p, [])).join('')}
    </div>

    <div class="section-head">
      <h3>最新专栏文章</h3>
      <button class="link-btn" onclick="goAllArticles()">浏览全部文章</button>
    </div>
    <div class="alist">
      ${latestArticles.map(a => renderArticleCard(a, [])).join('')}
    </div>`;
}

/* ---------- 抽屉式原文阅读器（精准定位单品） ---------- */
function formatArticleBody(text, hlTerms, focusItemNo) {
  const lines = (text || '').split('\n');
  const blocks = [];
  let curItemNo = null;
  let curItemLines = [];
  let introLines = [];

  const isHeading = l => /^\s*(\d{1,2})\s*[、.．]\s*\S/.test(l) && l.length < 50;

  const flushIntro = () => {
    if (!introLines.length) return;
    blocks.push(renderParagraphs(introLines, hlTerms));
    introLines = [];
  };
  const flushItem = () => {
    if (curItemNo === null) return;
    const isFocus = focusItemNo && Number(curItemNo) === Number(focusItemNo);
    const titleLine = curItemLines[0] || '';
    const m = titleLine.match(/^\s*(\d{1,2})\s*[、.．]\s*(.*)$/);
    const bodyLines = curItemLines.slice(1);
    blocks.push(`
      <div class="item-block ${isFocus ? 'focus-item' : ''}" id="art-item-${curItemNo}">
        <div class="item-h"><span class="item-no">${esc(m ? m[1] : curItemNo)}</span><span>${highlightTerms(m ? m[2] : titleLine, hlTerms)}</span></div>
        ${renderParagraphs(bodyLines, hlTerms)}
      </div>`);
    curItemNo = null;
    curItemLines = [];
  };

  for (const ln of lines) {
    if (isHeading(ln)) {
      flushIntro();
      flushItem();
      const m = ln.match(/^\s*(\d{1,2})\s*[、.．]\s*(.*)$/);
      curItemNo = m[1];
      curItemLines = [ln];
    } else if (curItemNo !== null) {
      curItemLines.push(ln);
    } else {
      introLines.push(ln);
    }
  }
  flushIntro();
  flushItem();
  return blocks.join('');
}

function renderParagraphs(lines, hlTerms) {
  let out = [], buf = [];
  const flush = () => {
    if (!buf.length) return;
    let html = buf.map(l => highlightTerms(l, hlTerms)).join('<br>');
    html = html.replace(/([￥¥]\s?\d+(?:\.\d+)?)/g, '<span class="price-hl">$1</span>');
    out.push('<p>' + html + '</p>');
    buf = [];
  };
  for (const ln of lines) {
    if (!ln.trim()) { flush(); continue; }
    if (ln.length < 16 && buf.length) buf.push(ln);
    else { flush(); buf.push(ln); }
  }
  flush();
  return out.join('');
}

function openArticle(id, focusItemNo = 0) {
  const a = byId[id];
  if (!a) return;
  state.openArtId = id;
  state.focusItemNo = focusItemNo || null;

  const list = state.lastArticles && state.lastArticles.some(x => x.id === id) ? state.lastArticles : A;
  const idx = list.findIndex(x => x.id === id);
  document.getElementById('prevArt').disabled = idx <= 0;
  document.getElementById('nextArt').disabled = idx < 0 || idx >= list.length - 1;
  document.getElementById('artPos').textContent = idx >= 0 ? `${idx + 1} / ${list.length}` : '';

  const hlTerms = parseQuery(state.q).hlTerms;
  const tocHtml = (a.items && a.items.length) ? `
    <div class="toc-box">
      <div class="toc-title">本篇好物直达（${a.items.length} 件）</div>
      <div class="toc-pills">
        ${a.items.map(it => `
          <button class="toc-pill ${Number(focusItemNo)===Number(it.no)?'on':''}" onclick="jumpToItem(${Number(it.no)})">
            ${it.no}. ${esc(it.name)}
          </button>`).join('')}
      </div>
    </div>` : '';

  const badges = [
    `<span class="tag-cat">${esc(a.album)}</span>`,
    ...(a.scenes || []).map(s => `<span class="tag-scene">${esc(s)}</span>`)
  ].join('');

  document.getElementById('drawerBody').innerHTML = `
    <div class="art-kicker">${badges}</div>
    <h2 class="art-h1">${esc(a.title)}</h2>
    <div class="art-meta">
      <span>${esc(a.date)}</span>
      <span>${a.chars} 字</span>
      <span>${(a.items || []).length} 件好物</span>
      <a href="${esc(a.url)}" target="_blank" rel="noopener">微信原文 ↗</a>
    </div>
    ${tocHtml}
    <div class="art-body">${formatArticleBody(a.text, hlTerms, focusItemNo)}</div>`;

  const drawer = document.getElementById('drawer');
  const bg = document.getElementById('drawerBg');
  drawer.classList.add('open');
  drawer.setAttribute('aria-hidden', 'false');
  bg.classList.add('open');
  document.body.style.overflow = 'hidden';

  const scroller = document.getElementById('drawerBody');
  if (focusItemNo) {
    setTimeout(() => jumpToItem(focusItemNo), 60);
  } else {
    scroller.scrollTo({ top: 0 });
  }
}

function jumpToItem(no) {
  const el = document.getElementById('art-item-' + no);
  if (!el) return;
  document.querySelectorAll('.item-block.focus-item').forEach(x => x.classList.remove('focus-item'));
  el.classList.add('focus-item');
  el.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function closeDrawer() {
  document.getElementById('drawer').classList.remove('open');
  document.getElementById('drawer').setAttribute('aria-hidden', 'true');
  document.getElementById('drawerBg').classList.remove('open');
  document.body.style.overflow = '';
}

/* ---------- 交互动作 ---------- */
function closeMobileRail() {
  document.getElementById('rail').classList.remove('open');
}
function syncSearchInput() {
  const inp = document.getElementById('qInput');
  if (inp.value !== state.q) inp.value = state.q;
  document.getElementById('qClear').classList.toggle('show', state.q.length > 0);
}
function renderAll() {
  syncSearchInput();
  renderRail();
  renderQuickBar();
  renderMain();
}

function resetAll() {
  state.view = 'home';
  state.q = ''; state.cat = ''; state.scene = ''; state.album = '';
  state.resultTab = 'all'; state.priceRange = ''; state.sort = 'relevance';
  state.pLimit = 36; state.aLimit = 24;
  closeMobileRail();
  renderAll();
  window.scrollTo({ top: 0 });
}
function goHome() { resetAll(); }
function goAllProducts() {
  state.view = 'all_products';
  state.q = ''; state.cat = ''; state.scene = ''; state.album = '';
  state.resultTab = 'products'; state.pLimit = 36;
  closeMobileRail();
  renderAll();
  window.scrollTo({ top: 0 });
}
function goAllArticles() {
  state.view = 'all_articles';
  state.q = ''; state.cat = ''; state.scene = ''; state.album = '';
  state.resultTab = 'articles'; state.aLimit = 24;
  closeMobileRail();
  renderAll();
  window.scrollTo({ top: 0 });
}
function selectCat(c) {
  state.cat = (state.cat === c) ? '' : c;
  state.view = 'results'; state.resultTab = 'all'; state.pLimit = 36;
  closeMobileRail();
  renderAll();
  window.scrollTo({ top: 0 });
}
function selectScene(s) {
  state.scene = (state.scene === s) ? '' : s;
  state.view = 'results'; state.resultTab = 'all'; state.pLimit = 36;
  closeMobileRail();
  renderAll();
  window.scrollTo({ top: 0 });
}
function selectAlbum(al) {
  state.album = (state.album === al) ? '' : al;
  state.view = 'results'; state.resultTab = 'all'; state.pLimit = 36;
  closeMobileRail();
  renderAll();
  window.scrollTo({ top: 0 });
}
function clearCat() { state.cat = ''; renderAll(); }
function clearScene() { state.scene = ''; renderAll(); }
function clearAlbum() { state.album = ''; renderAll(); }
function quickSearch(q) {
  state.q = q;
  state.cat = ''; state.scene = ''; state.album = '';
  state.view = 'results'; state.resultTab = 'all'; state.sort = 'relevance'; state.pLimit = 36;
  renderAll();
  window.scrollTo({ top: 0 });
}
function setResultTab(t) { state.resultTab = t; state.pLimit = 36; state.aLimit = 24; renderMain(); }
function setSort(s) { state.sort = s; renderMain(); }
function setPriceRange(r) { state.priceRange = r; state.pLimit = 36; renderMain(); }
function moreProducts() { state.pLimit += 48; renderMain(); }
function moreArticles() { state.aLimit += 30; renderMain(); }

/* ---------- 事件绑定 ---------- */
let searchTimer;
const qInput = document.getElementById('qInput');
qInput.addEventListener('input', e => {
  const val = e.target.value.trim();
  document.getElementById('qClear').classList.toggle('show', val.length > 0);
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    state.q = val;
    if (val) { state.view = 'results'; state.resultTab = 'all'; state.pLimit = 36; }
    else if (!state.cat && !state.scene && !state.album) { state.view = 'home'; }
    renderRail();
    renderQuickBar();
    renderMain();
  }, 120);
});
document.getElementById('qClear').onclick = () => {
  state.q = '';
  if (!state.cat && !state.scene && !state.album) state.view = 'home';
  renderAll();
  qInput.focus();
};
document.getElementById('closeDrawer').onclick = closeDrawer;
document.getElementById('drawerBg').onclick = closeDrawer;
document.getElementById('prevArt').onclick = () => {
  const list = state.lastArticles || A;
  const idx = list.findIndex(x => x.id === state.openArtId);
  if (idx > 0) openArticle(list[idx - 1].id, 0);
};
document.getElementById('nextArt').onclick = () => {
  const list = state.lastArticles || A;
  const idx = list.findIndex(x => x.id === state.openArtId);
  if (idx >= 0 && idx < list.length - 1) openArticle(list[idx + 1].id, 0);
};
document.getElementById('menuBtn').onclick = () => {
  document.getElementById('rail').classList.toggle('open');
};

// 深色/浅色主题切换
(function initTheme() {
  const saved = localStorage.getItem('xy_theme');
  const preferDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  if (saved === 'dark' || (!saved && preferDark)) {
    document.documentElement.setAttribute('data-theme', 'dark');
  }
  document.getElementById('themeBtn').onclick = () => {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const next = isDark ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('xy_theme', next);
  };
})();

document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    if (document.getElementById('drawer').classList.contains('open')) closeDrawer();
    else closeMobileRail();
  }
  if (e.key === '/' && document.activeElement !== qInput) {
    e.preventDefault();
    qInput.focus();
    qInput.select();
  }
});

renderAll();
</script>
</body>
</html>
"""

html_out = TEMPLATE.replace("@@KB_DATA@@", raw)
out = ROOT.parent / "宵夜的呓语-知识库.html"
out.write_text(html_out, encoding="utf-8")
(ROOT.parent / "index.html").write_text(html_out, encoding="utf-8")
print("written", out, f"{out.stat().st_size/1048576:.2f} MB")
