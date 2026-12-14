# -*- coding: utf-8 -*-
"""Step6: 生成线上轻量拆包版 index.html 与本地离线单文件版 宵夜的呓语-知识库.html"""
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
<title>宵夜的呓语 · 买手好物检索库</title>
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
  --gold:#8C5A11;
  --gold-bg:#FCF4E4;
  --mark:#FDE89B;
  --mark-ink:#181A1B;
  --backdrop:rgba(24,26,27,.45);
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
  --gold:#E0B262;
  --gold-bg:#2C2518;
  --mark:#635017;
  --mark-ink:#FFF7DC;
  --backdrop:rgba(0,0,0,.66);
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

.app{display:flex;min-height:100vh}

/* ---------- 左侧导航栏 ---------- */
.rail{
  width:246px;flex:0 0 246px;
  background:var(--surface);border-right:1px solid var(--border);
  position:sticky;top:0;height:100vh;
  display:flex;flex-direction:column;z-index:20;
}
.rail-head{
  padding:20px 18px 14px;border-bottom:1px solid var(--border);
  display:flex;align-items:flex-start;justify-content:space-between;gap:8px;
}
.brand-title{margin:0;font-size:17px;font-weight:700;letter-spacing:.02em;cursor:pointer}
.brand-meta{margin-top:4px;font-size:12px;color:var(--ink-muted)}
.icon-btn{
  border:1px solid var(--border);background:var(--surface);color:var(--ink-sub);
  width:30px;height:30px;border-radius:var(--radius-sm);cursor:pointer;
  display:inline-flex;align-items:center;justify-content:center;font-size:14px;flex-shrink:0;
}
.icon-btn:hover{border-color:var(--border-strong);color:var(--ink)}

.rail-scroll{flex:1;overflow-y:auto;padding:12px 10px 36px}
.rail-scroll::-webkit-scrollbar{width:6px}
.rail-scroll::-webkit-scrollbar-thumb{background:var(--border);border-radius:3px}

.nav-group{margin-bottom:18px}
.nav-label{font-size:11.5px;font-weight:600;color:var(--ink-muted);padding:4px 10px 6px}
.nav-item{
  width:100%;border:0;background:transparent;color:var(--ink-sub);
  display:flex;align-items:center;justify-content:space-between;gap:8px;
  padding:7px 10px;border-radius:var(--radius-sm);cursor:pointer;
  font-size:13.5px;text-align:left;transition:background .12s,color .12s;
}
.nav-item:hover{background:var(--surface-alt);color:var(--ink)}
.nav-item.on{background:var(--accent-tint);color:var(--accent-ink);font-weight:600}
.nav-item .cnt{font-size:11.5px;color:var(--ink-muted);font-variant-numeric:tabular-nums}
.nav-item.on .cnt{color:var(--accent-ink);opacity:.85}

/* ---------- 右侧主工作区 ---------- */
.workspace{flex:1;min-width:0;display:flex;flex-direction:column}

.search-header{
  position:sticky;top:0;z-index:15;
  background:color-mix(in srgb,var(--canvas) 93%,transparent);
  backdrop-filter:blur(10px);border-bottom:1px solid var(--border);
  padding:14px 28px 12px;
}
.search-row{max-width:1140px;display:flex;align-items:center;gap:10px}
.mobile-menu-btn{
  display:none;border:1px solid var(--border);background:var(--surface);
  border-radius:var(--radius-sm);padding:8px 10px;font-size:13px;cursor:pointer;
}
.search-box{position:relative;flex:1;display:flex;align-items:center}
.search-icon{position:absolute;left:14px;color:var(--ink-muted);pointer-events:none;font-size:15px}
.search-box input{
  width:100%;height:42px;border:1px solid var(--border-strong);background:var(--surface);
  border-radius:var(--radius-md);padding:0 74px 0 40px;font-size:14.5px;outline:none;
  transition:border-color .15s,box-shadow .15s;
}
.search-box input::placeholder{color:var(--ink-muted)}
.search-box input:focus{border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-tint)}
.search-clear{
  position:absolute;right:40px;border:0;background:var(--surface-alt);color:var(--ink-sub);
  width:22px;height:22px;border-radius:50%;font-size:12px;cursor:pointer;
  display:none;align-items:center;justify-content:center;
}
.search-clear.show{display:inline-flex}
.search-kbd{
  position:absolute;right:12px;font-size:11px;color:var(--ink-muted);
  border:1px solid var(--border);background:var(--canvas);border-radius:4px;
  padding:1px 6px;pointer-events:none;
}

.header-act-btn{
  height:42px;border:1px solid var(--border-strong);background:var(--surface);
  color:var(--ink);border-radius:var(--radius-md);padding:0 14px;font-size:13px;
  font-weight:500;cursor:pointer;display:inline-flex;align-items:center;gap:6px;white-space:nowrap;
}
.header-act-btn:hover{border-color:var(--accent);color:var(--accent)}
.badge-num{
  background:var(--accent);color:#fff;border-radius:999px;
  padding:1px 7px;font-size:11px;font-weight:600;
}

.quick-bar{
  max-width:1140px;margin-top:9px;display:flex;align-items:center;flex-wrap:wrap;gap:6px;
}
.quick-label{font-size:12px;color:var(--ink-muted);margin-right:2px}
.qpill{
  border:1px solid var(--border);background:var(--surface);color:var(--ink-sub);
  border-radius:999px;padding:3px 11px;font-size:12px;cursor:pointer;
  transition:border-color .12s,color .12s,background .12s;
}
.qpill:hover{border-color:var(--accent);color:var(--accent)}
.qpill.on{background:var(--accent);border-color:var(--accent);color:#fff}

.canvas-body{max-width:1196px;width:100%;padding:22px 28px 96px}

/* ---------- 首页 ---------- */
.hero-intro{
  background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);
  padding:22px 24px;margin-bottom:22px;display:flex;flex-wrap:wrap;
  align-items:center;justify-content:space-between;gap:16px;
}
.hero-intro h2{margin:0 0 6px;font-size:20px;font-weight:700}
.hero-intro p{margin:0;color:var(--ink-sub);font-size:13.5px;max-width:620px}
.hero-stats{display:flex;gap:22px}
.stat-box{text-align:right}
.stat-box .num{font-size:22px;font-weight:700;color:var(--accent);line-height:1.2;font-variant-numeric:tabular-nums}
.stat-box .lbl{font-size:12px;color:var(--ink-muted)}

.section-head{display:flex;align-items:baseline;justify-content:space-between;margin:24px 0 12px;gap:12px}
.section-head h3{margin:0;font-size:16px;font-weight:700}
.section-head .sub{font-size:12.5px;color:var(--ink-muted);font-weight:400;margin-left:6px}
.link-btn{border:0;background:none;color:var(--accent);font-size:13px;font-weight:500;cursor:pointer;padding:2px 4px}
.link-btn:hover{text-decoration:underline}

.scene-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(196px,1fr));gap:10px}
.scene-card{
  background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-md);
  padding:13px 15px;cursor:pointer;text-align:left;transition:border-color .15s,background .15s;
}
.scene-card:hover{border-color:var(--accent);background:var(--accent-tint)}
.scene-card .stitle{font-size:14.5px;font-weight:600;color:var(--ink);margin-bottom:4px}
.scene-card .sdesc{font-size:12px;color:var(--ink-muted);margin-bottom:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.scene-card .smeta{font-size:12px;color:var(--accent-ink);font-weight:500}

.cat-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(148px,1fr));gap:8px}
.cat-card{
  background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-md);
  padding:11px 13px;cursor:pointer;display:flex;align-items:center;justify-content:space-between;
}
.cat-card:hover{border-color:var(--accent)}
.cat-card .cname{font-size:13.5px;font-weight:600;color:var(--ink)}
.cat-card .ccnt{font-size:12px;color:var(--ink-muted);font-variant-numeric:tabular-nums}

/* ---------- 决策辅助区：意图条 + 买手速选指南 + 二级细分 ---------- */
.intent-banner{
  background:var(--accent-tint);border:1px solid color-mix(in srgb,var(--accent) 26%,transparent);
  color:var(--accent-ink);border-radius:var(--radius-md);padding:10px 14px;margin-bottom:12px;
  font-size:13px;display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;
}
.intent-tags{display:flex;flex-wrap:wrap;gap:5px;align-items:center}
.intent-chip{
  background:var(--surface);border:1px solid color-mix(in srgb,var(--accent) 28%,transparent);
  color:var(--accent-ink);border-radius:999px;padding:1px 9px;font-size:11.5px;
}

.quick-picks{
  background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-md);
  padding:13px 16px;margin-bottom:14px;
}
.qp-head{
  font-size:12.5px;font-weight:700;color:var(--ink-sub);margin-bottom:10px;
  display:flex;align-items:center;justify-content:space-between;
}
.qp-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px}
.qp-item{
  border:1px solid var(--border);background:var(--canvas);border-radius:var(--radius-sm);
  padding:10px 12px;cursor:pointer;text-align:left;transition:border-color .15s;
}
.qp-item:hover{border-color:var(--accent)}
.qp-role{font-size:11.5px;font-weight:600;color:var(--accent);margin-bottom:3px}
.qp-name{font-size:13.5px;font-weight:600;color:var(--ink);margin-bottom:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.qp-meta{font-size:12px;color:var(--ink-muted)}

.subfacet-bar{
  display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-bottom:14px;
}
.subfacet-label{font-size:12px;color:var(--ink-muted);margin-right:2px}
.subpill{
  border:1px solid var(--border);background:var(--surface);color:var(--ink-sub);
  border-radius:999px;padding:4px 12px;font-size:12.5px;cursor:pointer;
}
.subpill:hover{border-color:var(--accent);color:var(--accent)}
.subpill.on{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:500}

/* ---------- 工具栏 ---------- */
.toolbar{
  display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;
  gap:10px;margin-bottom:16px;padding-bottom:12px;border-bottom:1px solid var(--border);
}
.seg-tabs{display:inline-flex;background:var(--surface-alt);padding:3px;border-radius:var(--radius-sm);gap:2px}
.seg-tabs button{
  border:0;background:transparent;color:var(--ink-sub);padding:5px 12px;
  border-radius:4px;font-size:13px;cursor:pointer;font-weight:500;
}
.seg-tabs button.on{background:var(--surface);color:var(--ink);font-weight:600;box-shadow:0 1px 2px rgba(0,0,0,.06)}
.controls-right{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.ctrl-select,.ctrl-btn{
  border:1px solid var(--border);background:var(--surface);border-radius:var(--radius-sm);
  padding:6px 10px;font-size:12.5px;color:var(--ink-sub);cursor:pointer;
}
.ctrl-btn:hover{border-color:var(--accent);color:var(--accent)}
.active-filter{
  display:inline-flex;align-items:center;gap:6px;background:var(--surface);
  border:1px solid var(--accent);color:var(--accent-ink);border-radius:999px;
  padding:3px 10px;font-size:12px;
}
.active-filter button{border:0;background:none;color:inherit;cursor:pointer;padding:0;font-size:13px;line-height:1}

/* ---------- 结构化好物卡片 ---------- */
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(316px,1fr));gap:12px}
.pcard{
  background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-md);
  padding:14px 16px 12px;cursor:pointer;display:flex;flex-direction:column;
  transition:border-color .15s;position:relative;
}
.pcard:hover{border-color:var(--accent)}
.pcard.in-compare{border-color:var(--accent);box-shadow:0 0 0 2px var(--accent-tint)}
.pcard-main{display:flex;gap:12px;align-items:flex-start;margin-bottom:8px}
.pcard-thumb{
  width:76px;height:76px;flex:0 0 76px;border-radius:8px;
  object-fit:cover;background:var(--surface-alt);border:1px solid var(--border);
}
.pcard-head-col{flex:1;min-width:0}
.pcard-top{display:flex;align-items:flex-start;justify-content:space-between;gap:8px;margin-bottom:6px}
.pcard-name{font-size:15px;font-weight:600;color:var(--ink);line-height:1.38}
.pcard-badges{display:flex;align-items:center;gap:5px;flex-shrink:0}
.pcard-price{
  font-size:12px;font-weight:600;color:var(--price);background:var(--price-bg);
  padding:2px 8px;border-radius:999px;font-variant-numeric:tabular-nums;
}
.pcard-rep{
  font-size:11.5px;font-weight:600;color:var(--gold);background:var(--gold-bg);
  padding:2px 7px;border-radius:999px;white-space:nowrap;
}

.pcard-tags{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:8px}
.tag-sub{font-size:11.5px;padding:1px 7px;border-radius:4px;background:var(--accent-tint);color:var(--accent-ink);font-weight:500}
.tag-hl{font-size:11.5px;padding:1px 7px;border-radius:4px;background:var(--surface-alt);color:var(--ink-sub)}

.pcard-quote{
  font-size:13px;color:var(--ink);line-height:1.62;margin-bottom:6px;
  display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;
}
.pcard-who{
  font-size:12px;color:var(--ink-muted);margin-bottom:10px;flex:1;
}

.pcard-foot{
  border-top:1px solid var(--border);padding-top:9px;
  display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:11.5px;color:var(--ink-muted);
}
.pcard-art{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1}
.card-actions{display:flex;align-items:center;gap:5px;flex-shrink:0}
.mini-btn{
  border:1px solid var(--border);background:var(--surface);color:var(--ink-sub);
  border-radius:5px;padding:3px 8px;font-size:11.5px;cursor:pointer;line-height:1.3;
}
.mini-btn:hover{border-color:var(--accent);color:var(--accent)}
.mini-btn.on{background:var(--accent);border-color:var(--accent);color:#fff}
.mini-btn.fav-on{background:var(--gold-bg);border-color:var(--gold);color:var(--gold);font-weight:600}

/* 折叠的正文顺带提及区 */
.secondary-box{
  margin-top:20px;border:1px solid var(--border);border-radius:var(--radius-md);
  background:var(--surface);overflow:hidden;
}
.secondary-toggle{
  width:100%;border:0;background:var(--surface-alt);color:var(--ink-sub);
  padding:11px 16px;font-size:13px;font-weight:500;cursor:pointer;
  display:flex;align-items:center;justify-content:space-between;text-align:left;
}
.secondary-toggle:hover{color:var(--ink)}
.secondary-content{padding:14px 16px;border-top:1px solid var(--border)}

/* ---------- 文章卡片 ---------- */
.alist{display:grid;grid-template-columns:repeat(auto-fill,minmax(440px,1fr));gap:10px}
.acard{
  background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-md);
  padding:14px 16px;cursor:pointer;transition:border-color .15s;
}
.acard:hover{border-color:var(--accent)}
.acard-title{font-size:15px;font-weight:600;color:var(--ink);line-height:1.45;margin-bottom:6px}
.acard-meta{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:12px;color:var(--ink-muted);margin-bottom:8px}
.acard-album{background:var(--surface-alt);color:var(--ink-sub);padding:1px 7px;border-radius:4px}
.acard-snip{font-size:13px;color:var(--ink-sub);line-height:1.65;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}

.load-more-wrap{margin-top:18px;text-align:center}
.load-more-btn{
  border:1px solid var(--border-strong);background:var(--surface);color:var(--ink);
  padding:8px 22px;border-radius:var(--radius-sm);font-size:13px;cursor:pointer;
}
.load-more-btn:hover{border-color:var(--accent);color:var(--accent)}

.empty-state{
  background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);
  padding:44px 24px;text-align:center;color:var(--ink-sub);
}
.empty-state h4{margin:0 0 8px;font-size:16px;color:var(--ink)}
.empty-state p{margin:0 0 16px;font-size:13.5px;color:var(--ink-muted)}
mark{background:var(--mark);color:var(--mark-ink);border-radius:2px;padding:0 2px}

/* ---------- 底部对比浮条 ---------- */
.compare-tray{
  position:fixed;bottom:18px;left:50%;transform:translateX(-50%) translateY(120px);
  z-index:35;background:#1C201E;color:#F5F6F4;border:1px solid rgba(255,255,255,.14);border-radius:999px;
  padding:8px 10px 8px 18px;display:flex;align-items:center;gap:12px;
  box-shadow:0 10px 30px rgba(0,0,0,.28);transition:transform .22s ease;max-width:94vw;
}
.compare-tray.show{transform:translateX(-50%) translateY(0)}
.tray-info{font-size:13px;white-space:nowrap}
.tray-btn{
  border:0;background:var(--accent);color:#fff;border-radius:999px;
  padding:6px 16px;font-size:13px;font-weight:600;cursor:pointer;white-space:nowrap;
}
.tray-btn:hover{background:var(--accent-hover)}
.tray-clear{
  border:0;background:rgba(255,255,255,.16);color:#fff;border-radius:999px;
  padding:6px 12px;font-size:12px;cursor:pointer;white-space:nowrap;
}

/* ---------- 通用模态框（横评对比） ---------- */
.modal-bg{
  position:fixed;inset:0;background:var(--backdrop);z-index:60;
  display:none;align-items:center;justify-content:center;padding:20px;
}
.modal-bg.open{display:flex}
.modal{
  background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-lg);
  width:min(980px,96vw);max-height:88vh;display:flex;flex-direction:column;overflow:hidden;
}
.modal-head{
  padding:14px 20px;border-bottom:1px solid var(--border);
  display:flex;align-items:center;justify-content:space-between;
}
.modal-head h3{margin:0;font-size:16px}
.modal-body{overflow:auto;padding:18px 20px}
.cmp-table{width:100%;border-collapse:collapse;font-size:13.5px}
.cmp-table th,.cmp-table td{
  border:1px solid var(--border);padding:11px 13px;text-align:left;vertical-align:top;
}
.cmp-table th{
  width:106px;background:var(--canvas);color:var(--ink-sub);font-weight:600;white-space:nowrap;
}
.cmp-table td{min-width:190px;background:var(--surface)}

/* ---------- 抽屉式原文阅读器 & 心愿单 ---------- */
.drawer-backdrop{
  position:fixed;inset:0;background:var(--backdrop);z-index:40;
  opacity:0;pointer-events:none;transition:opacity .2s ease;
}
.drawer-backdrop.open{opacity:1;pointer-events:auto}
.drawer{
  position:fixed;top:0;right:0;bottom:0;width:min(760px,96vw);
  background:var(--surface);border-left:1px solid var(--border);z-index:50;
  display:flex;flex-direction:column;transform:translateX(100%);
  transition:transform .24s cubic-bezier(.22,1,.36,1);
}
.drawer.open{transform:translateX(0)}
.drawer-bar{
  padding:12px 22px;border-bottom:1px solid var(--border);
  display:flex;align-items:center;justify-content:space-between;gap:10px;
  background:var(--surface);flex-shrink:0;
}
.drawer-nav{display:flex;align-items:center;gap:6px}
.drawer-btn{
  border:1px solid var(--border);background:var(--surface);color:var(--ink-sub);
  border-radius:var(--radius-sm);padding:5px 11px;font-size:12.5px;cursor:pointer;
}
.drawer-btn:hover{border-color:var(--accent);color:var(--accent)}
.drawer-btn:disabled{opacity:.38;cursor:default}
.drawer-close{
  border:1px solid var(--border);background:var(--surface-alt);color:var(--ink);
  border-radius:var(--radius-sm);padding:5px 12px;font-size:13px;cursor:pointer;font-weight:500;
}
.drawer-scroll{flex:1;overflow-y:auto;padding:24px 34px 80px;scroll-behavior:smooth}
.drawer-scroll::-webkit-scrollbar{width:8px}
.drawer-scroll::-webkit-scrollbar-thumb{background:var(--border);border-radius:4px}

.mentions-bar{
  background:var(--gold-bg);border:1px solid color-mix(in srgb,var(--gold) 28%,transparent);
  border-radius:var(--radius-md);padding:10px 14px;margin-bottom:18px;
}
.mentions-title{font-size:12px;font-weight:700;color:var(--gold);margin-bottom:7px}
.mentions-list{display:flex;flex-wrap:wrap;gap:6px}
.mention-pill{
  border:1px solid color-mix(in srgb,var(--gold) 35%,transparent);background:var(--surface);
  color:var(--ink);border-radius:6px;padding:4px 9px;font-size:12px;cursor:pointer;
}
.mention-pill.on{background:var(--gold);color:#fff;border-color:var(--gold)}

.art-kicker{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
.art-h1{margin:0 0 12px;font-family:var(--serif);font-size:24px;line-height:1.42;font-weight:700}
.art-meta{
  display:flex;flex-wrap:wrap;align-items:center;gap:14px;font-size:12.5px;color:var(--ink-muted);
  padding-bottom:16px;border-bottom:1px solid var(--border);margin-bottom:18px;
}
.toc-box{
  background:var(--canvas);border:1px solid var(--border);border-radius:var(--radius-md);
  padding:12px 14px;margin-bottom:22px;
}
.toc-title{font-size:12px;font-weight:600;color:var(--ink-muted);margin-bottom:8px}
.toc-pills{display:flex;flex-wrap:wrap;gap:6px}
.toc-pill{
  border:1px solid var(--border);background:var(--surface);color:var(--ink-sub);
  border-radius:var(--radius-sm);padding:3px 9px;font-size:12px;cursor:pointer;
}
.toc-pill:hover,.toc-pill.on{border-color:var(--accent);background:var(--accent-tint);color:var(--accent-ink)}

.art-body{font-family:var(--serif);font-size:16px;line-height:1.96;color:var(--ink);max-width:68ch}
.art-body p{margin:0 0 1.05em}
.art-body .item-block{
  margin:1.6em 0 1.2em;padding:10px 14px;border-radius:var(--radius-md);
  border-left:3px solid transparent;scroll-margin-top:20px;transition:background .3s,border-color .3s;
}
.art-body .item-block.focus-item{background:var(--accent-tint);border-left-color:var(--accent)}
.art-body .item-h{
  font-family:var(--sans);font-weight:700;font-size:15.5px;color:var(--ink);
  margin:0 0 .55em;display:flex;align-items:baseline;gap:9px;line-height:1.45;
}
.art-body .item-no{
  flex:0 0 auto;font-size:11.5px;font-weight:700;color:#fff;
  background:var(--accent);border-radius:4px;padding:1px 7px;
}
.art-body .price-hl{color:var(--price);font-weight:600}
.item-imgs{
  display:flex;gap:8px;overflow-x:auto;margin:8px 0 12px;padding-bottom:2px;
}
.item-imgs img{
  height:148px;width:auto;max-width:220px;object-fit:cover;border-radius:8px;
  border:1px solid var(--border);background:var(--surface-alt);flex-shrink:0;
}
.cmp-thumb{
  width:88px;height:88px;object-fit:cover;border-radius:8px;
  border:1px solid var(--border);background:var(--surface-alt);display:block;margin-bottom:6px;
}

.toast{
  position:fixed;top:20px;right:24px;z-index:80;background:var(--ink);color:#fff;
  padding:9px 16px;border-radius:var(--radius-sm);font-size:13px;
  opacity:0;pointer-events:none;transition:opacity .2s;
}
.toast.show{opacity:1}

@media (max-width:960px){
  .rail{
    position:fixed;left:0;top:0;bottom:0;transform:translateX(-100%);
    transition:transform .22s ease;box-shadow:0 12px 32px rgba(0,0,0,.18);
  }
  .rail.open{transform:translateX(0)}
  .mobile-menu-btn{display:inline-flex;align-items:center;gap:4px}
  .search-header{padding:12px 14px 10px}
  .canvas-body{padding:16px 14px 96px}
  .pgrid,.alist{grid-template-columns:1fr}
  .drawer-scroll{padding:20px 16px 70px}
  .art-h1{font-size:21px}
  .header-act-btn span.lbl-txt{display:none}
}
</style>
</head>
<body>
<div class="app">
  <aside class="rail" id="rail">
    <div class="rail-head">
      <div onclick="resetAll()">
        <h1 class="brand-title">宵夜的呓语</h1>
        <div class="brand-meta" id="brandMeta">加载中…</div>
      </div>
      <button class="icon-btn" id="themeBtn" title="切换深色/浅色主题" aria-label="切换主题">◐</button>
    </div>
    <div class="rail-scroll" id="railNav"></div>
  </aside>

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
        <button class="header-act-btn" id="wishlistBtn" onclick="openWishlist()">
          <span>☆</span><span class="lbl-txt">心愿单</span><span class="badge-num" id="wishCnt">0</span>
        </button>
      </div>
      <div class="quick-bar" id="quickBar"></div>
    </header>

    <main class="canvas-body" id="canvasBody">
      <div class="empty-state"><h4>正在加载好物索引…</h4><p>首次加载轻量化目录，马上就绪</p></div>
    </main>
  </div>
</div>

<!-- 底部同屏对比浮条 -->
<div class="compare-tray" id="compareTray">
  <span class="tray-info" id="compareInfo">已选 0 件对比</span>
  <button class="tray-btn" onclick="openCompareModal()">开始横评对比</button>
  <button class="tray-clear" onclick="clearCompare()">清空</button>
</div>

<!-- 横评对比弹窗 -->
<div class="modal-bg" id="compareModalBg" onclick="if(event.target===this)closeCompareModal()">
  <div class="modal">
    <div class="modal-head">
      <h3>好物同屏横评对比</h3>
      <button class="drawer-close" onclick="closeCompareModal()">关闭</button>
    </div>
    <div class="modal-body" id="compareModalBody"></div>
  </div>
</div>

<!-- 抽屉式原文阅读器 / 心愿单 -->
<div class="drawer-backdrop" id="drawerBg"></div>
<aside class="drawer" id="drawer" aria-hidden="true">
  <div class="drawer-bar" id="drawerBar">
    <div class="drawer-nav" id="drawerNav">
      <button class="drawer-btn" id="prevArt">上一篇</button>
      <button class="drawer-btn" id="nextArt">下一篇</button>
      <span id="artPos" style="font-size:12px;color:var(--ink-muted);margin-left:4px"></span>
    </div>
    <button class="drawer-close" id="closeDrawer">关闭 (Esc)</button>
  </div>
  <div class="drawer-scroll" id="drawerBody"></div>
</aside>

<div class="toast" id="toast"></div>

<script>
const INLINE_KB = @@KB_DATA@@;
let KB = null, A = [], P = [], byId = {}, prodById = {};
const articleCache = new Map();

/* ---------- 语义扩展与意图映射字典 ---------- */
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
  view: 'home',       // 'home' | 'results' | 'repurchased' | 'all_products' | 'all_articles'
  q: '',
  cat: '',
  scene: '',
  album: '',
  subType: '',
  onlyRep: false,
  resultTab: 'all',
  sort: 'relevance',
  priceRange: '',
  showSecondary: false,
  pLimit: 30,
  aLimit: 20,
  openArtId: null,
  openProdId: null,
  focusItemNo: null,
  lastArticles: [],
  compareIds: [],
  wishlistIds: []
};

let catCounts = {}, sceneCounts = {}, sceneArtCounts = {}, albumCounts = {};
let albumsSorted = [], catsSorted = [], scenesSorted = [], repurchasedCount = 0;

function loadStorage() {
  try {
    state.wishlistIds = JSON.parse(localStorage.getItem('xy_wishlist') || '[]').map(Number);
    state.compareIds = JSON.parse(localStorage.getItem('xy_compare') || '[]').map(Number).slice(0, 4);
  } catch (e) {}
}
function saveWishlist() {
  try { localStorage.setItem('xy_wishlist', JSON.stringify(state.wishlistIds)); } catch (e) {}
  document.getElementById('wishCnt').textContent = state.wishlistIds.length;
}
function saveCompare() {
  try { localStorage.setItem('xy_compare', JSON.stringify(state.compareIds)); } catch (e) {}
  updateCompareTray();
}

function showToast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(el._t);
  el._t = setTimeout(() => el.classList.remove('show'), 2200);
}

/* ---------- URL 状态同步 ---------- */
function readUrlState() {
  try {
    const sp = new URLSearchParams(location.search);
    if (sp.get('q')) state.q = sp.get('q');
    if (sp.get('cat')) state.cat = sp.get('cat');
    if (sp.get('scene')) state.scene = sp.get('scene');
    if (sp.get('album')) state.album = sp.get('album');
    if (sp.get('sub')) state.subType = sp.get('sub');
    if (sp.get('rep') === '1') state.onlyRep = true;
    if (sp.get('price')) state.priceRange = sp.get('price');
    if (sp.get('sort')) state.sort = sp.get('sort');
    if (state.q || state.cat || state.scene || state.album || state.onlyRep) {
      state.view = state.onlyRep && !state.q && !state.cat && !state.scene ? 'repurchased' : 'results';
    }
  } catch (e) {}
}
function syncUrlState() {
  try {
    const sp = new URLSearchParams();
    if (state.q) sp.set('q', state.q);
    if (state.cat) sp.set('cat', state.cat);
    if (state.scene) sp.set('scene', state.scene);
    if (state.album) sp.set('album', state.album);
    if (state.subType) sp.set('sub', state.subType);
    if (state.onlyRep) sp.set('rep', '1');
    if (state.priceRange) sp.set('price', state.priceRange);
    if (state.sort && state.sort !== 'relevance') sp.set('sort', state.sort);
    const qs = sp.toString();
    const nextUrl = location.pathname + (qs ? '?' + qs : '');
    history.replaceState(null, '', nextUrl);
  } catch (e) {}
}
function copyShareLink() {
  syncUrlState();
  const url = location.href;
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(url).then(() => showToast('已复制当前筛选链接')).catch(() => showToast('请直接复制浏览器地址栏'));
  } else {
    showToast('请直接复制浏览器地址栏');
  }
}

/* ---------- 工具函数 ---------- */
function esc(s) {
  return String(s || '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
}
function escapeRe(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
function highlightTerms(text, terms) {
  if (!text) return '';
  if (!terms || !terms.length) return esc(text);
  const uniq = [...new Set(terms.filter(t => t && t.length >= 1))].sort((a, b) => b.length - a.length).slice(0, 14);
  if (!uniq.length) return esc(text);
  const re = new RegExp('(' + uniq.map(escapeRe).join('|') + ')', 'gi');
  return esc(text).replace(re, '<mark>$1</mark>');
}
function makeSnippet(text, terms, maxLen = 135) {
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
  const start = Math.max(0, bestIdx - 28);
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

/* ---------- 智能查询解析 ---------- */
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
    for (const [cat, aliases] of Object.entries(CATEGORY_ALIASES)) {
      if (cat === tok || aliases.some(al => al.toLowerCase() === low || (low.length >= 2 && al.toLowerCase().includes(low) && low.length >= al.length - 1))) {
        matchedCats.add(cat);
        aliases.forEach(al => expandedTerms.add(al));
      }
    }
    for (const [sc, aliases] of Object.entries(SCENE_ALIASES)) {
      if (sc.includes(tok) || aliases.some(al => al.toLowerCase() === low || (low.length >= 2 && (low.includes(al.toLowerCase()) || al.toLowerCase().includes(low))))) {
        matchedScenes.add(sc);
        aliases.forEach(al => { expandedTerms.add(al); hlTerms.add(al); });
      }
    }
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
    raw: q, tokens,
    matchedCats: [...matchedCats],
    matchedScenes: [...matchedScenes],
    expandedTerms: [...expandedTerms],
    excludeNames: [...excludeNames],
    hlTerms: [...hlTerms]
  };
}

/* ---------- 检索与「精准 / 提及」分层 ---------- */
function runSearch() {
  const parsed = parseQuery(state.q);
  const hasQuery = parsed.raw.length > 0;
  const isSpecificItemQuery = hasQuery && parsed.matchedCats.length === 0 && parsed.matchedScenes.length === 0;

  const primaryHits = [];
  const secondaryHits = [];

  for (const p of P) {
    if (state.cat && !(p.tags || []).includes(state.cat)) continue;
    if (state.scene && !(p.scenes || []).includes(state.scene)) continue;
    if (state.album && p.album !== state.album) continue;
    if (state.onlyRep && (p.rec_count || 1) < 2) continue;
    if (!matchPriceRange(p, state.priceRange)) continue;

    if (!hasQuery) {
      primaryHits.push({ item: p, score: (p.rec_count || 1) * 10 });
      continue;
    }

    const nameLow = (p.name || '').toLowerCase();
    if (parsed.excludeNames.some(ex => nameLow.includes(ex.toLowerCase()))) continue;

    const descLow = (p.desc || '').toLowerCase();
    const subLow = (p.sub_type || '').toLowerCase();
    const artLow = (p.article_title || '').toLowerCase();
    const tags = p.tags || [];
    const scenes = p.scenes || [];

    let allTokensOk = true;
    let score = 0;
    let strongMatch = false;

    for (const tok of parsed.tokens) {
      const tLow = tok.toLowerCase();
      let tokScore = 0;

      if (nameLow.includes(tLow)) { tokScore += 120; strongMatch = true; }
      if (subLow.includes(tLow)) { tokScore += 80; strongMatch = true; }
      if (artLow.includes(tLow)) tokScore += 36;
      if (descLow.includes(tLow)) tokScore += 22;

      for (const mc of parsed.matchedCats) {
        if (tags.includes(mc)) {
          const als = CATEGORY_ALIASES[mc] || [];
          if (mc.includes(tok) || als.some(a => a.toLowerCase() === tLow || a.toLowerCase().includes(tLow))) {
            tokScore += 70; strongMatch = true;
          }
        }
      }
      for (const ms of parsed.matchedScenes) {
        if (scenes.includes(ms)) {
          const als = SCENE_ALIASES[ms] || [];
          if (ms.includes(tok) || als.some(a => tLow.includes(a.toLowerCase()) || a.toLowerCase().includes(tLow))) {
            tokScore += 55; strongMatch = true;
            if (als.some(a => artLow.includes(a.toLowerCase()))) tokScore += 45;
            else if (als.some(a => descLow.includes(a.toLowerCase()))) tokScore += 20;
          }
        }
      }
      for (const grp of TERM_SYNONYMS) {
        if (grp.triggers.some(tr => tr.toLowerCase() === tLow || tLow.includes(tr.toLowerCase()))) {
          if (grp.expand.some(ex => nameLow.includes(ex.toLowerCase()))) {
            tokScore += 95; strongMatch = true;
          } else if (grp.expand.some(ex => descLow.includes(ex.toLowerCase()))) {
            tokScore += 18;
          }
        }
      }

      if (tokScore === 0) { allTokensOk = false; break; }
      score += tokScore;
    }

    if (!allTokensOk) continue;

    // 回购次数给予适度加权（同等相关度下，多次推荐优先展示）
    score += Math.min((p.rec_count || 1) - 1, 4) * 14;
    if (parsed.raw.length >= 2 && nameLow.includes(parsed.raw.toLowerCase())) score += 45;

    if (isSpecificItemQuery && !strongMatch) {
      secondaryHits.push({ item: p, score });
    } else {
      primaryHits.push({ item: p, score });
    }
  }

  const sortFn = (a, b) => {
    const mode = (!hasQuery && state.sort === 'relevance') ? (state.onlyRep ? 'rep' : 'newest') : state.sort;
    if (mode === 'rep') {
      if ((b.item.rec_count || 1) !== (a.item.rec_count || 1)) return (b.item.rec_count || 1) - (a.item.rec_count || 1);
      return (b.item.ts || 0) - (a.item.ts || 0);
    }
    if (mode === 'relevance' && b.score !== a.score) return b.score - a.score;
    if (mode === 'price_asc') {
      const pa = a.item.min_price ?? 1e9, pb = b.item.min_price ?? 1e9;
      if (pa !== pb) return pa - pb;
    }
    if (mode === 'price_desc') {
      const pa = a.item.min_price ?? -1, pb = b.item.min_price ?? -1;
      if (pa !== pb) return pb - pa;
    }
    return (b.item.ts || 0) - (a.item.ts || 0);
  };

  primaryHits.sort(sortFn);
  secondaryHits.sort(sortFn);

  // 如果精准命中为 0，则自动把正文提及升级为主结果避免空屏
  let finalPrimary = primaryHits.map(x => x.item);
  let finalSecondary = secondaryHits.map(x => x.item);
  if (finalPrimary.length === 0 && finalSecondary.length > 0) {
    finalPrimary = finalSecondary;
    finalSecondary = [];
  }

  // 计算二级细分胶囊统计（基于精准命中的全部候选，不受当前 subType 筛选限制）
  const subCounts = {};
  finalPrimary.forEach(p => {
    if (p.sub_type) subCounts[p.sub_type] = (subCounts[p.sub_type] || 0) + 1;
  });
  const subFacets = Object.entries(subCounts).sort((a, b) => b[1] - a[1]).slice(0, 8);

  if (state.subType) {
    finalPrimary = finalPrimary.filter(p => p.sub_type === state.subType);
  }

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
    const searchBlob = ((a.excerpt || a.text || '') + ' ' + (a.item_names || '')).toLowerCase();
    let allTokensOk = true;
    let score = 0;

    for (const tok of parsed.tokens) {
      const tLow = tok.toLowerCase();
      let tokScore = 0;
      if (titleLow.includes(tLow)) tokScore += 100;
      if (searchBlob.includes(tLow)) tokScore += 32;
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
        if (searchBlob.includes(exLow)) { tokScore += 18; break; }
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
    products: finalPrimary,
    secondaryProducts: finalSecondary,
    subFacets,
    articles: artHits.map(x => x.item)
  };
}

/* ---------- 渲染导航栏 ---------- */
function renderRail() {
  document.getElementById('brandMeta').textContent = `${A.length} 篇 · ${P.length} 款好物`;
  const isHome = state.view === 'home' && !state.q && !state.cat && !state.scene && !state.album && !state.onlyRep;
  const isRep = state.onlyRep && !state.q && !state.cat && !state.scene && !state.album;
  const isAllP = state.view === 'all_products' && !state.q && !state.cat && !state.scene && !state.album && !state.onlyRep;
  const isAllA = state.view === 'all_articles' && !state.q && !state.cat && !state.scene && !state.album && !state.onlyRep;

  document.getElementById('railNav').innerHTML = `
    <div class="nav-group">
      <div class="nav-label">总览与榜单</div>
      <button class="nav-item ${isHome?'on':''}" onclick="goHome()"><span>首页发现</span></button>
      <button class="nav-item ${isRep?'on':''}" onclick="goRepurchased()"><span>博主反复回购榜</span><span class="cnt">${repurchasedCount}</span></button>
      <button class="nav-item ${isAllP?'on':''}" onclick="goAllProducts()"><span>全部好物（去重）</span><span class="cnt">${P.length}</span></button>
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
}

function renderQuickBar() {
  document.getElementById('quickBar').innerHTML =
    `<span class="quick-label">试试搜：</span>` +
    QUICK_QUERIES.map(x => `<button class="qpill ${state.q===x.q?'on':''}" onclick="quickSearch('${esc(x.q)}')">${esc(x.label)}</button>`).join('');
}

/* ---------- 买手速选指南（帮用户 3 秒决策） ---------- */
function renderQuickPicks(products) {
  if (!products || products.length < 3) return '';
  const picks = [];
  const used = new Set();

  // 1. 高频回购 / 排序第一闭眼入
  const topRep = [...products].sort((a, b) => (b.rec_count || 1) - (a.rec_count || 1))[0];
  if (topRep && (topRep.rec_count || 1) >= 2) {
    picks.push({ role: `高频回购 · 推过 ${topRep.rec_count} 次`, p: topRep });
    used.add(topRep.id);
  } else {
    picks.push({ role: '最匹配首选', p: products[0] });
    used.add(products[0].id);
  }

  // 2. 百元高性价比
  const priced = products.filter(p => !used.has(p.id) && p.min_price != null && p.min_price <= 120)
    .sort((a, b) => a.min_price - b.min_price);
  if (priced.length) {
    picks.push({ role: `百元性价比 · ¥${priced[0].min_price}`, p: priced[0] });
    used.add(priced[0].id);
  }

  // 3. 近期最新推荐
  const newest = products.filter(p => !used.has(p.id)).sort((a, b) => (b.ts || 0) - (a.ts || 0))[0];
  if (newest) {
    picks.push({ role: `最新推荐 · ${newest.date}`, p: newest });
    used.add(newest.id);
  }

  if (picks.length < 2) return '';
  return `
    <section class="quick-picks">
      <div class="qp-head">
        <span>买手速选指南（不想翻列表？先看这 ${picks.length} 个）</span>
      </div>
      <div class="qp-grid">
        ${picks.map(x => `
          <button class="qp-item" onclick="openProduct(${x.p.id})">
            <div class="qp-role">${esc(x.role)}</div>
            <div class="qp-name">${esc(x.p.name)}</div>
            <div class="qp-meta">${esc(x.p.sub_type || (x.p.tags||[])[0] || '')} · ${esc(x.p.who_for || '')}</div>
          </button>`).join('')}
      </div>
    </section>`;
}

/* ---------- 卡片模板 ---------- */
function renderProductCard(p, hlTerms) {
  const priceStr = formatPrice(p);
  const inCmp = state.compareIds.includes(p.id);
  const inWish = state.wishlistIds.includes(p.id);
  const quoteText = hlTerms && hlTerms.length ? makeSnippet(p.quote || p.desc, hlTerms, 92) : (p.quote || makeSnippet(p.desc, [], 92));
  const tagsHtml = [
    p.sub_type ? `<span class="tag-sub">${esc(p.sub_type)}</span>` : ((p.tags || [])[0] ? `<span class="tag-sub">${esc(p.tags[0])}</span>` : ''),
    ...(p.highlights || []).filter(h => !h.startsWith('博主推荐')).slice(0, 2).map(h => `<span class="tag-hl">${esc(h)}</span>`)
  ].join('');

  return `
    <article class="pcard ${inCmp?'in-compare':''}" onclick="openProduct(${p.id})">
      <div class="pcard-main">
        ${p.img ? `<img class="pcard-thumb" src="${esc(p.img)}" alt="${esc(p.name)}" referrerpolicy="no-referrer" loading="lazy" onerror="this.style.display='none'">` : ''}
        <div class="pcard-head-col">
          <div class="pcard-top">
            <div class="pcard-name">${highlightTerms(p.name, hlTerms)}</div>
            <div class="pcard-badges">
              ${(p.rec_count || 1) >= 2 ? `<span class="pcard-rep">${p.rec_count}次推荐</span>` : ''}
              ${priceStr ? `<span class="pcard-price">${esc(priceStr)}</span>` : ''}
            </div>
          </div>
          <div class="pcard-tags">${tagsHtml}</div>
        </div>
      </div>
      <div class="pcard-quote">${highlightTerms(quoteText, hlTerms)}</div>
      <div class="pcard-who">${esc(p.who_for || '')}</div>
      <div class="pcard-foot">
        <span class="pcard-art">${esc(p.date)} · ${esc(p.article_title)}</span>
        <div class="card-actions" onclick="event.stopPropagation()">
          <button class="mini-btn ${inCmp?'on':''}" onclick="toggleCompare(${p.id})">${inCmp?'已选对比':'+ 对比'}</button>
          <button class="mini-btn ${inWish?'fav-on':''}" onclick="toggleWishlist(${p.id})" title="加入心愿单">${inWish?'★':'☆'}</button>
        </div>
      </div>
    </article>`;
}

function renderArticleCard(a, hlTerms) {
  const snippet = makeSnippet(a.excerpt || a.text || '', hlTerms, 130);
  const scHtml = (a.scenes || []).slice(0, 3).map(s => `<span class="tag-hl">${esc(s)}</span>`).join('');
  const icnt = a.item_count != null ? a.item_count : (a.items || []).length;
  return `
    <article class="acard" onclick="openArticle('${esc(a.id)}', 0, null)">
      <div class="acard-title">${highlightTerms(a.title, hlTerms)}</div>
      <div class="acard-meta">
        <span>${esc(a.date)}</span>
        <span class="acard-album">${esc(a.album)}</span>
        <span>${icnt} 件好物</span>
        ${scHtml}
      </div>
      <div class="acard-snip">${highlightTerms(snippet, hlTerms)}</div>
    </article>`;
}

/* ---------- 渲染主画布 ---------- */
function renderMain() {
  const body = document.getElementById('canvasBody');
  const hasFilter = Boolean(state.q || state.cat || state.scene || state.album || state.onlyRep);

  if (state.view === 'home' && !hasFilter) {
    renderHome(body);
    return;
  }

  const res = runSearch();
  state.lastArticles = res.articles.length ? res.articles : A;
  const hlTerms = res.parsed.hlTerms;

  let activeTab = state.resultTab;
  if (!hasFilter && state.view === 'all_products') activeTab = 'products';
  if (!hasFilter && state.view === 'all_articles') activeTab = 'articles';

  let html = '';

  // 1. 智能意图条
  const intentParts = [];
  if (res.parsed.matchedCats.length) intentParts.push(`品类：<strong>${res.parsed.matchedCats.map(esc).join('、')}</strong>`);
  if (res.parsed.matchedScenes.length) intentParts.push(`场景：<strong>${res.parsed.matchedScenes.map(esc).join('、')}</strong>`);
  if (state.q && (intentParts.length || res.parsed.expandedTerms.length)) {
    const sampleExp = res.parsed.expandedTerms.filter(t => t !== state.q).slice(0, 7);
    html += `
      <div class="intent-banner">
        <div>已为你智能扩展检索「<strong>${esc(state.q)}</strong>」${intentParts.length ? ' — ' + intentParts.join(' / ') : ''}</div>
        ${sampleExp.length ? `<div class="intent-tags">${sampleExp.map(t => `<span class="intent-chip">${esc(t)}</span>`).join('')}</div>` : ''}
      </div>`;
  }

  // 2. 工具栏
  const activeFilters = [];
  if (state.onlyRep) activeFilters.push(`<span class="active-filter">反复回购榜 <button onclick="clearRep()">✕</button></span>`);
  if (state.cat) activeFilters.push(`<span class="active-filter">品类：${esc(state.cat)} <button onclick="clearCat()">✕</button></span>`);
  if (state.scene) activeFilters.push(`<span class="active-filter">场景：${esc(state.scene)} <button onclick="clearScene()">✕</button></span>`);
  if (state.album) activeFilters.push(`<span class="active-filter">专栏：${esc(state.album)} <button onclick="clearAlbum()">✕</button></span>`);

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
          <option value="relevance" ${state.sort==='relevance'?'selected':''}>综合推荐优先</option>
          <option value="rep" ${state.sort==='rep'?'selected':''}>推荐次数最多</option>
          <option value="newest" ${state.sort==='newest'?'selected':''}>最新推荐</option>
          <option value="price_asc" ${state.sort==='price_asc'?'selected':''}>价格从低到高</option>
          <option value="price_desc" ${state.sort==='price_desc'?'selected':''}>价格从高到低</option>
        </select>
        <button class="ctrl-btn" onclick="copyShareLink()">分享链接</button>
      </div>
    </div>`;

  // 3. 二级细分意图胶囊（仅当存在 >= 2 种细分类型时出现）
  if ((activeTab === 'all' || activeTab === 'products') && res.subFacets.length >= 2) {
    html += `
      <div class="subfacet-bar">
        <span class="subfacet-label">按具体用途细分：</span>
        <button class="subpill ${state.subType===''?'on':''}" onclick="setSubType('')">全部</button>
        ${res.subFacets.map(([st, cnt]) => `
          <button class="subpill ${state.subType===st?'on':''}" onclick="setSubType('${esc(st)}')">${esc(st)} (${cnt})</button>
        `).join('')}
      </div>`;
  }

  // 4. 空结果
  if (!res.products.length && !res.articles.length) {
    html += `
      <div class="empty-state">
        <h4>没有找到匹配的好物或文章</h4>
        <p>试试更简短的关键词（如“枕头”“被子”“送家长”），或清除当前筛选条件。</p>
        <button class="load-more-btn" onclick="resetAll()">返回首页</button>
      </div>`;
    body.innerHTML = html;
    return;
  }

  // 5. 买手速选指南
  if ((activeTab === 'all' || activeTab === 'products') && hasFilter && res.products.length >= 3) {
    html += renderQuickPicks(res.products);
  }

  // 6. 精准好物网格
  if ((activeTab === 'all' || activeTab === 'products') && res.products.length) {
    const limit = activeTab === 'all' ? Math.min(state.pLimit, 18) : state.pLimit;
    const shown = res.products.slice(0, limit);
    const secTitle = state.q && res.secondaryProducts.length ? '精准命中好物' : '推荐好物';
    html += `
      <div class="section-head" style="margin-top:4px">
        <h3>${secTitle}<span class="sub">共 ${res.products.length} 款（可勾选“+ 对比”同屏横评）</span></h3>
        ${activeTab === 'all' && res.products.length > limit ? `<button class="link-btn" onclick="setResultTab('products')">查看全部 ${res.products.length} 款</button>` : ''}
      </div>
      <div class="pgrid">${shown.map(p => renderProductCard(p, hlTerms)).join('')}</div>`;
    if (activeTab === 'products' && res.products.length > limit) {
      html += `<div class="load-more-wrap"><button class="load-more-btn" onclick="moreProducts()">加载更多（剩余 ${res.products.length - limit} 款）</button></div>`;
    }
  }

  // 7. 折叠的「正文顺带提及 / 相关延伸」区（彻底解决 20+ 结果看累的问题）
  if ((activeTab === 'all' || activeTab === 'products') && res.secondaryProducts.length) {
    html += `
      <div class="secondary-box">
        <button class="secondary-toggle" onclick="toggleSecondary()">
          <span>正文顺带提及 / 相关延伸（${res.secondaryProducts.length} 款，已默认折叠减少干扰）</span>
          <span>${state.showSecondary ? '收起 ▲' : '展开查看 ▼'}</span>
        </button>
        ${state.showSecondary ? `<div class="secondary-content"><div class="pgrid">${res.secondaryProducts.slice(0, 24).map(p => renderProductCard(p, hlTerms)).join('')}</div></div>` : ''}
      </div>`;
  }

  // 8. 相关文章区
  if ((activeTab === 'all' || activeTab === 'articles') && res.articles.length) {
    const limit = activeTab === 'all' ? Math.min(state.aLimit, 8) : state.aLimit;
    const shown = res.articles.slice(0, limit);
    html += `
      <div class="section-head">
        <h3>相关文章<span class="sub">共 ${res.articles.length} 篇</span></h3>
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
  const topRepurchased = P.filter(p => (p.rec_count || 1) >= 2).slice(0, 6);
  const latestArticles = A.slice(0, 6);
  body.innerHTML = `
    <section class="hero-intro">
      <div>
        <h2>买手好物检索台：找得到，更选得出</h2>
        <p>同名商品已自动聚合统计回购次数；搜单品自动区分「精准命中」与「顺带提及」，支持按用途细分、勾选 2–4 件同屏横评与心愿单收藏。</p>
      </div>
      <div class="hero-stats">
        <div class="stat-box"><div class="num">${P.length}</div><div class="lbl">去重好物</div></div>
        <div class="stat-box"><div class="num">${repurchasedCount}</div><div class="lbl">反复回购</div></div>
        <div class="stat-box"><div class="num">${A.length}</div><div class="lbl">完整文章</div></div>
      </div>
    </section>

    <div class="section-head">
      <h3>博主反复回购榜<span class="sub">被多次提及的闭眼入单品</span></h3>
      <button class="link-btn" onclick="goRepurchased()">查看全部 ${repurchasedCount} 款</button>
    </div>
    <div class="pgrid">
      ${topRepurchased.map(p => renderProductCard(p, [])).join('')}
    </div>

    <div class="section-head">
      <h3>按生活与送礼场景速查</h3>
      <span class="sub">一键调出对应场景下的商品与合集文章</span>
    </div>
    <div class="scene-grid">
      ${scenesSorted.map(s => `
        <button class="scene-card" onclick="selectScene('${esc(s)}')">
          <div class="stitle">${esc(s)}</div>
          <div class="sdesc">${esc(SCENE_HINTS[s] || '')}</div>
          <div class="smeta">${sceneCounts[s]} 款好物 · ${sceneArtCounts[s]} 篇文章</div>
        </button>`).join('')}
    </div>

    <div class="section-head">
      <h3>按商品品类浏览</h3>
      <span class="sub">12 大清晰品类</span>
    </div>
    <div class="cat-grid">
      ${catsSorted.map(c => `
        <button class="cat-card" onclick="selectCat('${esc(c)}')">
          <span class="cname">${esc(c)}</span>
          <span class="ccnt">${catCounts[c]}</span>
        </button>`).join('')}
    </div>

    <div class="section-head">
      <h3>最新专栏文章</h3>
      <button class="link-btn" onclick="goAllArticles()">浏览全部文章</button>
    </div>
    <div class="alist">
      ${latestArticles.map(a => renderArticleCard(a, [])).join('')}
    </div>`;
}

/* ---------- 同屏对比 & 心愿单 ---------- */
function toggleCompare(pid) {
  const idx = state.compareIds.indexOf(pid);
  if (idx >= 0) {
    state.compareIds.splice(idx, 1);
  } else {
    if (state.compareIds.length >= 4) {
      showToast('最多同时对比 4 件商品');
      return;
    }
    state.compareIds.push(pid);
  }
  saveCompare();
  renderMain();
}
function clearCompare() {
  state.compareIds = [];
  saveCompare();
  renderMain();
}
function updateCompareTray() {
  const tray = document.getElementById('compareTray');
  const n = state.compareIds.length;
  document.getElementById('compareInfo').textContent = `已选 ${n} 件商品（最多 4 件）`;
  tray.classList.toggle('show', n >= 1);
}
function openCompareModal() {
  const items = state.compareIds.map(id => prodById[id]).filter(Boolean);
  if (items.length < 2) {
    showToast('请至少选择 2 件商品进行对比');
    return;
  }
  const rows = [
    ['商品实拍', p => p.img ? `<img class="cmp-thumb" src="${esc(p.img)}" alt="${esc(p.name)}" referrerpolicy="no-referrer" loading="lazy" onerror="this.style.display='none'">` : '<span style="color:var(--ink-muted)">暂无图片</span>'],
    ['商品名', p => `<strong>${esc(p.name)}</strong>`],
    ['参考价格', p => formatPrice(p) ? `<span class="pcard-price">${esc(formatPrice(p))}</span>` : '<span style="color:var(--ink-muted)">原文未标价</span>'],
    ['推荐次数', p => (p.rec_count || 1) >= 2 ? `<span class="pcard-rep">被推荐 ${p.rec_count} 次</span>` : '1 次'],
    ['细分用途', p => esc(p.sub_type || (p.tags || []).join(' / ') || '—')],
    ['适合人群/场景', p => esc(p.who_for || '—')],
    ['核心卖点', p => (p.highlights || []).length ? p.highlights.map(h => `<span class="tag-hl" style="display:inline-block;margin:2px 4px 2px 0">${esc(h)}</span>`).join('') : '—'],
    ['买手一句话', p => esc(p.quote || '—')],
    ['最近推荐', p => `${esc(p.date)}<br><span style="font-size:12px;color:var(--ink-muted)">${esc(p.article_title)}</span>`],
    ['操作', p => `<button class="drawer-btn" onclick="closeCompareModal();openProduct(${p.id})">看原文评测</button>`]
  ];
  document.getElementById('compareModalBody').innerHTML = `
    <table class="cmp-table">
      <tbody>
        ${rows.map(([label, fn]) => `<tr><th>${label}</th>${items.map(p => `<td>${fn(p)}</td>`).join('')}</tr>`).join('')}
      </tbody>
    </table>`;
  document.getElementById('compareModalBg').classList.add('open');
}
function closeCompareModal() {
  document.getElementById('compareModalBg').classList.remove('open');
}

function toggleWishlist(pid) {
  const idx = state.wishlistIds.indexOf(pid);
  if (idx >= 0) {
    state.wishlistIds.splice(idx, 1);
    showToast('已移出心愿单');
  } else {
    state.wishlistIds.push(pid);
    showToast('已加入心愿单');
  }
  saveWishlist();
  renderMain();
}
function openWishlist() {
  const items = state.wishlistIds.map(id => prodById[id]).filter(Boolean);
  document.getElementById('drawerNav').innerHTML = `
    <strong style="font-size:14.5px">我的心愿单（${items.length} 件）</strong>
    ${items.length ? `<button class="drawer-btn" onclick="copyWishlistMd()">一键复制清单</button>` : ''}`;
  if (!items.length) {
    document.getElementById('drawerBody').innerHTML = `
      <div class="empty-state">
        <h4>心愿单还是空的</h4>
        <p>浏览好物时点击卡片右下角的 ☆ 即可收藏，方便后续对比或发给家人参考。</p>
      </div>`;
  } else {
    document.getElementById('drawerBody').innerHTML = `
      <div class="pgrid" style="grid-template-columns:1fr">
        ${items.map(p => renderProductCard(p, [])).join('')}
      </div>`;
  }
  openDrawerShell();
}
function copyWishlistMd() {
  const items = state.wishlistIds.map(id => prodById[id]).filter(Boolean);
  const md = items.map((p, i) => `${i + 1}. **${p.name}**${formatPrice(p) ? ' (' + formatPrice(p) + ')' : ''} — ${p.quote || p.who_for || ''}`).join('\n');
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(md).then(() => showToast('已复制 Markdown 清单'));
  } else {
    showToast('当前环境不支持自动复制');
  }
}

/* ---------- 抽屉式原文阅读器（按需懒加载 + 历次推荐切换） ---------- */
async function loadFullArticle(id) {
  if (articleCache.has(id)) return articleCache.get(id);
  const existing = byId[id];
  if (existing && existing.text) {
    articleCache.set(id, existing);
    return existing;
  }
  const resp = await fetch(`web_data/articles/${encodeURIComponent(id)}.json`);
  if (!resp.ok) throw new Error('HTTP ' + resp.status);
  const full = await resp.json();
  articleCache.set(id, full);
  return full;
}

function openProduct(pid) {
  const p = prodById[pid];
  if (!p) return;
  openArticle(p.article_id, p.no || 0, p.id);
}

function openDrawerShell() {
  document.getElementById('drawer').classList.add('open');
  document.getElementById('drawer').setAttribute('aria-hidden', 'false');
  document.getElementById('drawerBg').classList.add('open');
  document.body.style.overflow = 'hidden';
}

function formatArticleBody(text, hlTerms, focusItemNo, items = []) {
  const imgsByNo = {};
  (items || []).forEach(it => { if (it.imgs && it.imgs.length) imgsByNo[String(it.no)] = it.imgs; });
  const lines = (text || '').split('\n');
  const blocks = [];
  let curItemNo = null, curItemLines = [], introLines = [];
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
    const itemImgs = imgsByNo[String(curItemNo)] || [];
    const imgsHtml = itemImgs.length ? `<div class="item-imgs">${itemImgs.map(u => `<img src="${esc(u)}" alt="" referrerpolicy="no-referrer" loading="lazy" onerror="this.style.display='none'">`).join('')}</div>` : '';
    blocks.push(`
      <div class="item-block ${isFocus ? 'focus-item' : ''}" id="art-item-${curItemNo}">
        <div class="item-h"><span class="item-no">${esc(m ? m[1] : curItemNo)}</span><span>${highlightTerms(m ? m[2] : titleLine, hlTerms)}</span></div>
        ${imgsHtml}
        ${renderParagraphs(curItemLines.slice(1), hlTerms)}
      </div>`);
    curItemNo = null; curItemLines = [];
  };

  for (const ln of lines) {
    if (isHeading(ln)) {
      flushIntro(); flushItem();
      const m = ln.match(/^\s*(\d{1,2})\s*[、.．]\s*(.*)$/);
      curItemNo = m[1]; curItemLines = [ln];
    } else if (curItemNo !== null) curItemLines.push(ln);
    else introLines.push(ln);
  }
  flushIntro(); flushItem();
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

async function openArticle(id, focusItemNo = 0, prodId = null) {
  state.openArtId = id;
  state.focusItemNo = focusItemNo || null;
  state.openProdId = prodId;

  const list = state.lastArticles && state.lastArticles.some(x => x.id === id) ? state.lastArticles : A;
  const idx = list.findIndex(x => x.id === id);

  document.getElementById('drawerNav').innerHTML = `
    <button class="drawer-btn" id="prevArt" ${idx<=0?'disabled':''} onclick="stepArticle(-1)">上一篇</button>
    <button class="drawer-btn" id="nextArt" ${idx<0||idx>=list.length-1?'disabled':''} onclick="stepArticle(1)">下一篇</button>
    <span style="font-size:12px;color:var(--ink-muted);margin-left:4px">${idx>=0?`${idx+1} / ${list.length}`:''}</span>`;

  document.getElementById('drawerBody').innerHTML = `<div class="empty-state"><h4>正在加载文章全文…</h4></div>`;
  openDrawerShell();

  try {
    const a = await loadFullArticle(id);
    if (state.openArtId !== id) return;

    const hlTerms = parseQuery(state.q).hlTerms;
    const prod = prodId ? prodById[prodId] : null;
    const mentionsHtml = (prod && prod.mentions && prod.mentions.length >= 2) ? `
      <div class="mentions-bar">
        <div class="mentions-title">该商品共被博主推荐 ${prod.mentions.length} 次（点击切换历次评测）</div>
        <div class="mentions-list">
          ${prod.mentions.map(m => `
            <button class="mention-pill ${m.article_id===id?'on':''}" onclick="openArticle('${esc(m.article_id)}', ${Number(m.no)||0}, ${prod.id})">
              ${esc(m.date)} · ${esc(m.article_title.slice(0, 18))}${m.article_title.length>18?'…':''}
            </button>`).join('')}
        </div>
      </div>` : '';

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
      `<span class="tag-sub">${esc(a.album)}</span>`,
      ...(a.scenes || []).map(s => `<span class="tag-hl">${esc(s)}</span>`)
    ].join('');

    document.getElementById('drawerBody').innerHTML = `
      ${mentionsHtml}
      <div class="art-kicker">${badges}</div>
      <h2 class="art-h1">${esc(a.title)}</h2>
      <div class="art-meta">
        <span>${esc(a.date)}</span>
        <span>${a.chars} 字</span>
        <span>${(a.items || []).length} 件好物</span>
        <a href="${esc(a.url)}" target="_blank" rel="noopener">微信原文 ↗</a>
      </div>
      ${tocHtml}
      <div class="art-body">${formatArticleBody(a.text, hlTerms, focusItemNo, a.items || [])}</div>`;

    const scroller = document.getElementById('drawerBody');
    if (focusItemNo) setTimeout(() => jumpToItem(focusItemNo), 60);
    else scroller.scrollTo({ top: 0 });
  } catch (err) {
    document.getElementById('drawerBody').innerHTML = `<div class="empty-state"><h4>原文加载失败</h4><p>${esc(err.message)}</p></div>`;
  }
}

function stepArticle(delta) {
  const list = state.lastArticles || A;
  const idx = list.findIndex(x => x.id === state.openArtId);
  const next = list[idx + delta];
  if (next) openArticle(next.id, 0, null);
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
function closeMobileRail() { document.getElementById('rail').classList.remove('open'); }
function syncSearchInput() {
  const inp = document.getElementById('qInput');
  if (inp.value !== state.q) inp.value = state.q;
  document.getElementById('qClear').classList.toggle('show', state.q.length > 0);
}
function renderAll() {
  syncSearchInput();
  syncUrlState();
  renderRail();
  renderQuickBar();
  renderMain();
}

function resetAll() {
  state.view = 'home';
  state.q = ''; state.cat = ''; state.scene = ''; state.album = ''; state.subType = '';
  state.onlyRep = false; state.resultTab = 'all'; state.priceRange = ''; state.sort = 'relevance';
  state.showSecondary = false; state.pLimit = 30; state.aLimit = 20;
  closeMobileRail(); renderAll(); window.scrollTo({ top: 0 });
}
function goHome() { resetAll(); }
function goRepurchased() {
  state.view = 'repurchased';
  state.q = ''; state.cat = ''; state.scene = ''; state.album = ''; state.subType = '';
  state.onlyRep = true; state.resultTab = 'products'; state.sort = 'rep'; state.pLimit = 36;
  closeMobileRail(); renderAll(); window.scrollTo({ top: 0 });
}
function goAllProducts() {
  state.view = 'all_products';
  state.q = ''; state.cat = ''; state.scene = ''; state.album = ''; state.subType = '';
  state.onlyRep = false; state.resultTab = 'products'; state.pLimit = 36;
  closeMobileRail(); renderAll(); window.scrollTo({ top: 0 });
}
function goAllArticles() {
  state.view = 'all_articles';
  state.q = ''; state.cat = ''; state.scene = ''; state.album = ''; state.subType = '';
  state.onlyRep = false; state.resultTab = 'articles'; state.aLimit = 24;
  closeMobileRail(); renderAll(); window.scrollTo({ top: 0 });
}
function selectCat(c) {
  state.cat = (state.cat === c) ? '' : c;
  state.subType = ''; state.view = 'results'; state.resultTab = 'all'; state.pLimit = 30;
  closeMobileRail(); renderAll(); window.scrollTo({ top: 0 });
}
function selectScene(s) {
  state.scene = (state.scene === s) ? '' : s;
  state.subType = ''; state.view = 'results'; state.resultTab = 'all'; state.pLimit = 30;
  closeMobileRail(); renderAll(); window.scrollTo({ top: 0 });
}
function selectAlbum(al) {
  state.album = (state.album === al) ? '' : al;
  state.subType = ''; state.view = 'results'; state.resultTab = 'all'; state.pLimit = 30;
  closeMobileRail(); renderAll(); window.scrollTo({ top: 0 });
}
function clearCat() { state.cat = ''; state.subType = ''; renderAll(); }
function clearScene() { state.scene = ''; state.subType = ''; renderAll(); }
function clearAlbum() { state.album = ''; state.subType = ''; renderAll(); }
function clearRep() { state.onlyRep = false; state.sort = 'relevance'; renderAll(); }
function setSubType(st) { state.subType = st; state.pLimit = 30; syncUrlState(); renderMain(); }
function toggleSecondary() { state.showSecondary = !state.showSecondary; renderMain(); }
function quickSearch(q) {
  state.q = q; state.cat = ''; state.scene = ''; state.album = ''; state.subType = ''; state.onlyRep = false;
  state.view = 'results'; state.resultTab = 'all'; state.sort = 'relevance'; state.showSecondary = false; state.pLimit = 30;
  renderAll(); window.scrollTo({ top: 0 });
}
function setResultTab(t) { state.resultTab = t; state.pLimit = 30; state.aLimit = 20; renderMain(); }
function setSort(s) { state.sort = s; syncUrlState(); renderMain(); }
function setPriceRange(r) { state.priceRange = r; state.pLimit = 30; syncUrlState(); renderMain(); }
function moreProducts() { state.pLimit += 48; renderMain(); }
function moreArticles() { state.aLimit += 30; renderMain(); }

/* ---------- 初始化数据与事件 ---------- */
function hydrateKB(data) {
  KB = data;
  A = KB.articles || [];
  P = KB.products || [];
  byId = Object.fromEntries(A.map(a => [a.id, a]));
  prodById = Object.fromEntries(P.map(p => [p.id, p]));
  state.lastArticles = A;

  catCounts = {}; sceneCounts = {}; sceneArtCounts = {}; albumCounts = {};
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
  albumsSorted = Object.keys(albumCounts).sort((x, y) => albumCounts[y] - albumCounts[x]);
  catsSorted = (KB.categories || Object.keys(catCounts)).filter(c => catCounts[c] > 0);
  scenesSorted = (KB.scenes || Object.keys(sceneCounts)).filter(s => sceneCounts[s] > 0);
  repurchasedCount = P.filter(p => (p.rec_count || 1) >= 2).length;

  loadStorage();
  readUrlState();
  saveWishlist();
  updateCompareTray();
  renderAll();
}

let searchTimer;
const qInput = document.getElementById('qInput');
qInput.addEventListener('input', e => {
  const val = e.target.value.trim();
  document.getElementById('qClear').classList.toggle('show', val.length > 0);
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    state.q = val;
    state.subType = '';
    state.showSecondary = false;
    if (val) { state.view = 'results'; state.resultTab = 'all'; state.pLimit = 30; }
    else if (!state.cat && !state.scene && !state.album && !state.onlyRep) { state.view = 'home'; }
    syncUrlState();
    renderRail();
    renderQuickBar();
    renderMain();
  }, 120);
});
document.getElementById('qClear').onclick = () => {
  state.q = ''; state.subType = '';
  if (!state.cat && !state.scene && !state.album && !state.onlyRep) state.view = 'home';
  renderAll(); qInput.focus();
};
document.getElementById('closeDrawer').onclick = closeDrawer;
document.getElementById('drawerBg').onclick = closeDrawer;
document.getElementById('menuBtn').onclick = () => document.getElementById('rail').classList.toggle('open');

(function initTheme() {
  const saved = localStorage.getItem('xy_theme');
  const preferDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  if (saved === 'dark' || (!saved && preferDark)) document.documentElement.setAttribute('data-theme', 'dark');
  document.getElementById('themeBtn').onclick = () => {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const next = isDark ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('xy_theme', next);
  };
})();

document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    if (document.getElementById('compareModalBg').classList.contains('open')) closeCompareModal();
    else if (document.getElementById('drawer').classList.contains('open')) closeDrawer();
    else closeMobileRail();
  }
  if (e.key === '/' && document.activeElement !== qInput) {
    e.preventDefault(); qInput.focus(); qInput.select();
  }
});

(async function boot() {
  if (INLINE_KB) {
    hydrateKB(INLINE_KB);
    return;
  }
  try {
    const resp = await fetch('web_data/catalog.json');
    if (!resp.ok) throw new Error('HTTP ' + resp.status);
    const data = await resp.json();
    hydrateKB(data);
  } catch (err) {
    document.getElementById('canvasBody').innerHTML = `
      <div class="empty-state">
        <h4>目录数据加载失败</h4>
        <p>${esc(err.message)} — 请通过本地服务器或 GitHub Pages 访问，或打开离线版 宵夜的呓语-知识库.html。</p>
      </div>`;
  }
})();
</script>
</body>
</html>
"""

# 1. 线上轻量拆包版 index.html（仅 ~40KB，首屏按需 fetch web_data/catalog.json）
thin_html = TEMPLATE.replace("@@KB_DATA@@", "null")
thin_out = ROOT.parent / "index.html"
thin_out.write_text(thin_html, encoding="utf-8")

# 2. 本地双击离线单文件版 宵夜的呓语-知识库.html（内置完整数据）
full_html = TEMPLATE.replace("@@KB_DATA@@", raw)
full_out = ROOT.parent / "宵夜的呓语-知识库.html"
full_out.write_text(full_html, encoding="utf-8")

print(f"written {thin_out.name}: {thin_out.stat().st_size/1024:.1f} KB (split/lazy mode)")
print(f"written {full_out.name}: {full_out.stat().st_size/1048576:.2f} MB (offline bundle)")
