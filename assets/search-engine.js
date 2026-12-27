/* Xiaoye KB — Pre-indexed Client-Side Search Engine (Browser + Node.js) */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) {
    module.exports = api;
  }
  root.XiaoyeSearch = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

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

  // Pre-compile lowercase alias tables once at module load
  const CAT_ENTRIES = Object.entries(CATEGORY_ALIASES).map(([cat, aliases]) => ({
    cat,
    catLow: cat.toLowerCase(),
    aliases,
    aliasesLow: aliases.map(a => a.toLowerCase())
  }));
  const CAT_BY_NAME = Object.fromEntries(CAT_ENTRIES.map(e => [e.cat, e]));

  const SCENE_ENTRIES = Object.entries(SCENE_ALIASES).map(([sc, aliases]) => ({
    sc,
    scLow: sc.toLowerCase(),
    aliases,
    aliasesLow: aliases.map(a => a.toLowerCase())
  }));
  const SCENE_BY_NAME = Object.fromEntries(SCENE_ENTRIES.map(e => [e.sc, e]));

  const SYN_ENTRIES = TERM_SYNONYMS.map(grp => ({
    triggersLow: grp.triggers.map(t => t.toLowerCase()),
    expand: grp.expand,
    expandLow: grp.expand.map(e => e.toLowerCase()),
    excludeLow: (grp.excludeName || []).map(x => x.toLowerCase())
  }));

  function matchPriceRange(p, range) {
    if (!range) return true;
    if (p.min_price == null) return false;
    if (range === '0-50') return p.min_price <= 50;
    if (range === '50-150') return p.min_price > 50 && p.min_price <= 150;
    if (range === '150-300') return p.min_price > 150 && p.min_price <= 300;
    if (range === '300+') return p.min_price > 300;
    return true;
  }

  function buildSearchIndex(articles, products) {
    const pIdx = (products || []).map(p => ({
      item: p,
      nameLow: (p.name || '').toLowerCase(),
      subLow: (p.sub_type || '').toLowerCase(),
      artLow: (p.article_title || '').toLowerCase(),
      descLow: (p.desc || '').toLowerCase(),
      tagsSet: new Set(p.tags || []),
      scenesSet: new Set(p.scenes || []),
      rec: p.rec_count || 1,
      ts: p.ts || 0
    }));

    const aIdx = (articles || []).map(a => ({
      item: a,
      titleLow: (a.title || '').toLowerCase(),
      blobLow: ((a.excerpt || a.text || '') + ' ' + (a.item_names || '')).toLowerCase(),
      tagsSet: new Set(a.tags || []),
      scenesSet: new Set(a.scenes || []),
      ts: a.ts || 0
    }));

    return { products: pIdx, articles: aIdx };
  }

  const parseCache = new Map();

  function parseQuery(rawQ) {
    const q = (rawQ || '').trim();
    if (!q) {
      return {
        raw: '', rawLow: '', tokens: [], tokenMeta: [],
        matchedCats: [], matchedScenes: [],
        expandedTerms: [], expandedLow: [], excludeLow: [], hlTerms: []
      };
    }
    if (parseCache.has(q)) return parseCache.get(q);

    const tokens = q.split(/[\s,，、/+]+/).filter(Boolean);
    const matchedCats = new Set();
    const matchedScenes = new Set();
    const expandedTerms = new Set();
    const excludeLow = new Set();
    const hlTerms = new Set(tokens);

    const inspect = (tok) => {
      const low = tok.toLowerCase();
      for (let i = 0; i < CAT_ENTRIES.length; i++) {
        const ce = CAT_ENTRIES[i];
        if (ce.cat === tok || ce.aliasesLow.some(al => al === low || (low.length >= 2 && al.includes(low) && low.length >= al.length - 1))) {
          matchedCats.add(ce.cat);
          for (let j = 0; j < ce.aliases.length; j++) expandedTerms.add(ce.aliases[j]);
        }
      }
      for (let i = 0; i < SCENE_ENTRIES.length; i++) {
        const se = SCENE_ENTRIES[i];
        if (se.sc.includes(tok) || se.aliasesLow.some(al => al === low || (low.length >= 2 && (low.includes(al) || al.includes(low))))) {
          matchedScenes.add(se.sc);
          for (let j = 0; j < se.aliases.length; j++) {
            expandedTerms.add(se.aliases[j]);
            hlTerms.add(se.aliases[j]);
          }
        }
      }
      for (let i = 0; i < SYN_ENTRIES.length; i++) {
        const grp = SYN_ENTRIES[i];
        if (grp.triggersLow.some(tr => tr === low || low.includes(tr))) {
          for (let j = 0; j < grp.expand.length; j++) {
            expandedTerms.add(grp.expand[j]);
            hlTerms.add(grp.expand[j]);
          }
          for (let j = 0; j < grp.excludeLow.length; j++) excludeLow.add(grp.excludeLow[j]);
        }
      }
    };

    inspect(q);
    for (let i = 0; i < tokens.length; i++) inspect(tokens[i]);

    const matchedCatsArr = [...matchedCats];
    const matchedScenesArr = [...matchedScenes];
    const expandedArr = [...expandedTerms];

    // Precompute per-token matchers so inner search loops do zero allocation/lowercasing
    const tokenMeta = tokens.map(tok => {
      const tLow = tok.toLowerCase();
      const catHits = [];
      for (let i = 0; i < matchedCatsArr.length; i++) {
        const mc = matchedCatsArr[i];
        const ce = CAT_BY_NAME[mc];
        if (mc.includes(tok) || ce.aliasesLow.some(a => a === tLow || a.includes(tLow))) {
          catHits.push(mc);
        }
      }
      const sceneHits = [];
      for (let i = 0; i < matchedScenesArr.length; i++) {
        const ms = matchedScenesArr[i];
        const se = SCENE_BY_NAME[ms];
        if (ms.includes(tok) || se.aliasesLow.some(a => tLow.includes(a) || a.includes(tLow))) {
          sceneHits.push(se);
        }
      }
      const synHits = [];
      for (let i = 0; i < SYN_ENTRIES.length; i++) {
        const grp = SYN_ENTRIES[i];
        if (grp.triggersLow.some(tr => tr === tLow || tLow.includes(tr))) {
          synHits.push(grp);
        }
      }
      return { tok, tLow, catHits, sceneHits, synHits };
    });

    const result = {
      raw: q,
      rawLow: q.toLowerCase(),
      tokens,
      tokenMeta,
      matchedCats: matchedCatsArr,
      matchedScenes: matchedScenesArr,
      expandedTerms: expandedArr,
      expandedLow: expandedArr.map(e => e.toLowerCase()),
      excludeLow: [...excludeLow],
      hlTerms: [...hlTerms]
    };

    if (parseCache.size > 128) parseCache.clear();
    parseCache.set(q, result);
    return result;
  }

  function runSearch(index, state) {
    const parsed = parseQuery(state.q);
    const hasQuery = parsed.raw.length > 0;
    const isSpecificItemQuery = hasQuery && parsed.matchedCats.length === 0 && parsed.matchedScenes.length === 0;

    const pArr = index.products;
    const aArr = index.articles;
    const cat = state.cat || '';
    const scene = state.scene || '';
    const album = state.album || '';
    const onlyRep = Boolean(state.onlyRep);
    const priceRange = state.priceRange || '';
    const sortMode = (!hasQuery && (state.sort || 'relevance') === 'relevance')
      ? (onlyRep ? 'rep' : 'newest')
      : (state.sort || 'relevance');

    const primaryHits = [];
    const secondaryHits = [];
    const excl = parsed.excludeLow;
    const tMeta = parsed.tokenMeta;
    const tLen = tMeta.length;

    for (let i = 0; i < pArr.length; i++) {
      const entry = pArr[i];
      const p = entry.item;
      if (cat && !entry.tagsSet.has(cat)) continue;
      if (scene && !entry.scenesSet.has(scene)) continue;
      if (album && p.album !== album) continue;
      if (onlyRep && entry.rec < 2) continue;
      if (priceRange && !matchPriceRange(p, priceRange)) continue;

      if (!hasQuery) {
        primaryHits.push({ item: p, score: entry.rec * 10, rec: entry.rec, ts: entry.ts });
        continue;
      }

      const nameLow = entry.nameLow;
      let excluded = false;
      for (let e = 0; e < excl.length; e++) {
        if (nameLow.includes(excl[e])) { excluded = true; break; }
      }
      if (excluded) continue;

      const descLow = entry.descLow;
      const subLow = entry.subLow;
      const artLow = entry.artLow;

      let allTokensOk = true;
      let score = 0;
      let strongMatch = false;

      for (let t = 0; t < tLen; t++) {
        const tm = tMeta[t];
        const tLow = tm.tLow;
        let tokScore = 0;

        if (nameLow.includes(tLow)) { tokScore += 120; strongMatch = true; }
        if (subLow.includes(tLow)) { tokScore += 80; strongMatch = true; }
        if (artLow.includes(tLow)) tokScore += 36;
        if (descLow.includes(tLow)) tokScore += 22;

        for (let c = 0; c < tm.catHits.length; c++) {
          if (entry.tagsSet.has(tm.catHits[c])) {
            tokScore += 70;
            strongMatch = true;
          }
        }
        for (let s = 0; s < tm.sceneHits.length; s++) {
          const se = tm.sceneHits[s];
          if (entry.scenesSet.has(se.sc)) {
            tokScore += 55;
            strongMatch = true;
            let inArt = false;
            for (let k = 0; k < se.aliasesLow.length; k++) {
              if (artLow.includes(se.aliasesLow[k])) { inArt = true; break; }
            }
            if (inArt) {
              tokScore += 45;
            } else {
              for (let k = 0; k < se.aliasesLow.length; k++) {
                if (descLow.includes(se.aliasesLow[k])) { tokScore += 20; break; }
              }
            }
          }
        }
        for (let g = 0; g < tm.synHits.length; g++) {
          const exLow = tm.synHits[g].expandLow;
          let inName = false;
          for (let k = 0; k < exLow.length; k++) {
            if (nameLow.includes(exLow[k])) { inName = true; break; }
          }
          if (inName) {
            tokScore += 95;
            strongMatch = true;
          } else {
            for (let k = 0; k < exLow.length; k++) {
              if (descLow.includes(exLow[k])) { tokScore += 18; break; }
            }
          }
        }

        if (tokScore === 0) { allTokensOk = false; break; }
        score += tokScore;
      }

      if (!allTokensOk) continue;

      score += Math.min(entry.rec - 1, 4) * 14;
      if (parsed.rawLow.length >= 2 && nameLow.includes(parsed.rawLow)) score += 45;

      const hit = { item: p, score, rec: entry.rec, ts: entry.ts };
      if (isSpecificItemQuery && !strongMatch) secondaryHits.push(hit);
      else primaryHits.push(hit);
    }

    const sortFn = (a, b) => {
      if (sortMode === 'rep') {
        if (b.rec !== a.rec) return b.rec - a.rec;
        return b.ts - a.ts;
      }
      if (sortMode === 'relevance' && b.score !== a.score) return b.score - a.score;
      if (sortMode === 'price_asc') {
        const pa = a.item.min_price ?? 1e9;
        const pb = b.item.min_price ?? 1e9;
        if (pa !== pb) return pa - pb;
      }
      if (sortMode === 'price_desc') {
        const pa = a.item.min_price ?? -1;
        const pb = b.item.min_price ?? -1;
        if (pa !== pb) return pb - pa;
      }
      return b.ts - a.ts;
    };

    primaryHits.sort(sortFn);
    secondaryHits.sort(sortFn);

    let finalPrimary = primaryHits.map(x => x.item);
    let finalSecondary = secondaryHits.map(x => x.item);
    if (finalPrimary.length === 0 && finalSecondary.length > 0) {
      finalPrimary = finalSecondary;
      finalSecondary = [];
    }

    const subCounts = {};
    for (let i = 0; i < finalPrimary.length; i++) {
      const st = finalPrimary[i].sub_type;
      if (st) subCounts[st] = (subCounts[st] || 0) + 1;
    }
    const subFacets = Object.entries(subCounts).sort((a, b) => b[1] - a[1]).slice(0, 8);

    if (state.subType) {
      finalPrimary = finalPrimary.filter(p => p.sub_type === state.subType);
    }

    // 2. Article search
    const artHits = [];
    const expLow = parsed.expandedLow;
    const mcArr = parsed.matchedCats;
    const msEntries = parsed.matchedScenes.map(ms => SCENE_BY_NAME[ms]).filter(Boolean);

    for (let i = 0; i < aArr.length; i++) {
      const entry = aArr[i];
      const a = entry.item;
      if (cat && !entry.tagsSet.has(cat)) continue;
      if (scene && !entry.scenesSet.has(scene)) continue;
      if (album && a.album !== album) continue;

      if (!hasQuery) {
        artHits.push({ item: a, score: 1, ts: entry.ts });
        continue;
      }

      const titleLow = entry.titleLow;
      const blobLow = entry.blobLow;
      let allTokensOk = true;
      let score = 0;

      for (let t = 0; t < tLen; t++) {
        const tLow = tMeta[t].tLow;
        let tokScore = 0;
        if (titleLow.includes(tLow)) tokScore += 100;
        if (blobLow.includes(tLow)) tokScore += 32;
        for (let c = 0; c < mcArr.length; c++) {
          if (entry.tagsSet.has(mcArr[c])) tokScore += 50;
        }
        for (let s = 0; s < msEntries.length; s++) {
          const se = msEntries[s];
          if (entry.scenesSet.has(se.sc)) {
            tokScore += 55;
            for (let k = 0; k < se.aliasesLow.length; k++) {
              if (titleLow.includes(se.aliasesLow[k])) { tokScore += 95; break; }
            }
          }
        }
        for (let e = 0; e < expLow.length; e++) {
          if (titleLow.includes(expLow[e])) { tokScore += 60; break; }
          if (blobLow.includes(expLow[e])) { tokScore += 18; break; }
        }
        if (tokScore === 0) { allTokensOk = false; break; }
        score += tokScore;
      }
      if (!allTokensOk) continue;
      artHits.push({ item: a, score, ts: entry.ts });
    }

    artHits.sort((a, b) => {
      if (hasQuery && (state.sort || 'relevance') === 'relevance' && b.score !== a.score) return b.score - a.score;
      return b.ts - a.ts;
    });

    return {
      parsed,
      products: finalPrimary,
      secondaryProducts: finalSecondary,
      subFacets,
      articles: artHits.map(x => x.item)
    };
  }

  return {
    CATEGORY_ALIASES,
    SCENE_ALIASES,
    SCENE_HINTS,
    TERM_SYNONYMS,
    matchPriceRange,
    buildSearchIndex,
    parseQuery,
    runSearch
  };
});
