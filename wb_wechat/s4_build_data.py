# -*- coding: utf-8 -*-
"""Step5: 把抓取结果聚合成知识库数据（文章 + 商品条目 + 品类/场景标签）"""
import json, re, glob
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).parent
OUT = ROOT / "data" / "articles"

ITEM_RE = re.compile(r"^\s*(\d{1,2})\s*[、.．]\s*(.{1,40})$")

# 12 大品类：区分「商品名强匹配词」与「描述辅助词」，避免正文随口提及导致误分类
CATEGORIES = [
    (
        "床品家纺",
        "床单 床笠 四件套 被套 被子 夏凉被 羽绒被 蚕丝被 空调被 枕头 午睡枕 护颈枕 趴趴枕 睡眠枕 U型枕 枕套 枕芯 凉席 毛毯 盖毯 睡袋 靠垫 靠枕 抱枕 床垫 床品 寝具 浴巾 毛巾 沙发垫 隔脏 老粗布 纱三件套",
        "床上四件套 床单被套 凉感面料 纯棉床单 被芯 枕芯 颈椎枕 乳胶枕 记忆棉 盖毯 亲肤透气 裸睡 亚朵深睡",
    ),
    (
        "服饰鞋包",
        "T恤 短袖 长袖 卫衣 毛衣 针织 衬衫 外套 夹克 羽绒服 棉服 冲锋衣 马甲 风衣 大衣 长裤 短裤 裤子 牛仔裤 休闲裤 运动裤 机能裤 阔腿裤 弯刀裤 半裙 连衣裙 半身裙 内衣 文胸 内裤 袜子 睡衣 家居服 打底衫 吊带 浴袍 运动鞋 跑鞋 拖鞋 乐福鞋 雪地靴 靴子 凉鞋 帆布鞋 德训鞋 背包 托特包 双肩包 斜挎包 手提包 围巾 手套 帽子 冷帽 棒球帽 渔夫帽 腰带 皮带 防晒衣 防晒服 墨镜 太阳镜 项链 戒指 耳环 耳圈 耳钉 手链 手镯 珍珠 首饰 饰品 胸针 腕表 手表",
        "版型 显瘦 穿搭 尺码 面料 羊皮毛一体 羊绒 羊毛 桑蚕丝 纯银 925银 显高 百搭 上身",
    ),
    (
        "食品饮料",
        "水果 零食 饼干 巧克力 咖啡 挂耳 浓缩液 茶包 茶叶 莓茶 绿茶 红茶 乌龙茶 奶茶 花茶 果汁 椰子水 鲜花水 气泡水 苏打水 可乐 啤酒 红酒 白酒 威士忌 梅酒 米酒 清酒 葡萄酒 起泡酒 坚果 腰果 核桃 巴旦木 干果 红枣 葡萄干 牛排 牛仔骨 牛肉 牛肉酱 猪肉 羊肉 鸡肉 大虾 虾仁 三文鱼 海鲜 黄油 奶酪 芝士 大米 杂粮 面条 挂面 意面 酱油 醋 辣椒酱 调味 酸奶 牛奶 蛋糕 面包 碱水 吐司 贝果 馒头 包子 饺子 汤圆 月饼 粽子 石榴 猕猴桃 蓝莓 水蜜桃 芋头 秋月梨 梨 桃 苹果 橙子 柚子 芒果 牛油果 荔枝 榴莲 樱桃 车厘子 草莓 红薯 地瓜 玉米 蜂蜜 果冻 果酱 麦片 燕麦 豆腐 鸡蛋 火腿 腊肉 香肠 烤肠 冰激凌 冰淇淋 雪糕 糖果 薯片 锅巴 卤味 鸭脖 凤爪 螺蛳粉 泡面 自热",
        "配料表 口感 甜度 入口 回甘 鲜嫩 多汁 咸香 烘焙 产地 现摘 速冻 加热即食 零食 好吃 下饭",
    ),
    (
        "护肤彩妆",
        "精华 面霜 水乳 爽肤水 化妆水 乳液 面膜 防晒霜 防晒乳 防晒 口红 唇釉 唇膏 唇膜 素颜霜 洁面 洗面奶 眼霜 眼膜 眼油 卸妆 粉底 气垫 散粉 定妆 遮瑕 妆前 隔离 腮红 眼影 眉笔 睫毛膏 香水 护唇 祛痘 精华液 精华油 冻干 安瓶 美容仪 刮痧",
        "抗老 玻尿酸 烟酰胺 维C A醇 敏感肌 干皮 油皮 混油 保湿 补水 美白 提亮 淡纹 抗氧化 肤感",
    ),
    (
        "洗护个护",
        "洗发水 洗发露 护发素 发膜 护发精油 头皮 沐浴露 沐浴油 身体乳 磨砂膏 护手霜 洗手液 香皂 肥皂 牙膏 牙刷 电动牙刷 冲牙器 漱口水 牙线 刮胡刀 剃须刀 卫生巾 护垫 安睡裤 纸巾 抽纸 卷纸 湿巾 湿厕纸 棉柔巾 洗脸巾 绵柔巾 发绳 发圈 发箍 梳子 气垫梳 干发帽 浴球 搓澡 止汗 除臭 足膜",
        "控油 蓬松 防脱 去屑 留香 起泡 温和 清洁力 口腔 护龈 干爽",
    ),
    (
        "家居日用",
        "清洁剂 除油 洁厕 抹布 鱼鳞布 除湿 干燥剂 洗衣液 洗衣凝珠 留香珠 柔顺剂 衣物消毒 除螨 抗静电 拖把 扫把 垃圾袋 垃圾桶 除味 除臭 粘毛器 滚筒 收纳盒 收纳袋 收纳架 置物架 书架 夹缝架 衣架 挂钩 香薰 香挂 蜡烛 扩香 无火香薰 摆件 花瓶 台灯 小夜灯 地垫 门垫 窗帘 拖鞋架 鞋盒 雨伞 晴雨伞 扇子 电风扇 暖风机 加湿器 除湿机 空气净化 驱蚊 蚊香 花露水 驱虫 杀虫 胶带 剪刀",
        "居家 卫生间 浴室 衣柜 玄关 桌面 收纳 省空间 去污 除菌 除霉 粘毛 留香 租房",
    ),
    (
        "厨房厨具",
        "炒锅 煎锅 不粘锅 雪平锅 大肚锅 砂锅 炖锅 汤锅 蒸锅 奶锅 锅具 菜刀 水果刀 剪刀 菜板 砧板 餐具 餐盘 盘子 碗 筷子 勺子 叉子 水杯 玻璃杯 马克杯 咖啡杯 保温杯 随行杯 吸管杯 保鲜盒 饭盒 便当盒 密封罐 调味罐 烤箱 电饭煲 空气炸锅 破壁机 豆浆机 咖啡机 榨汁机 电水壶 养生壶 净水器 滤水壶 蒸笼 锅铲 汤勺 洗菜盆 沥水篮 洗洁精 洗碗机 保鲜膜 保鲜袋 烘焙纸 锡纸 厨房纸",
        "不粘 导热 电磁炉 明火 食品级 304不锈钢 316不锈钢 微波炉 洗碗机 保温 保冷 密封不漏",
    ),
    (
        "健康保健",
        "鱼油 维生素 钙片 镁 锌 铁 叶黄素 褪黑素 辅酶Q10 氨糖 益生菌 蛋白粉 羽衣甘蓝 灵芝 孢子粉 燕窝 花胶 西洋参 阿胶 枸杞 石斛 膏药 膏药贴 护腰 腰靠 靠背 坐垫 按摩仪 按摩器 筋膜枪 颈椎按摩 眼部按摩 泡脚 艾灸 艾草 眼罩 蒸汽眼罩 口罩 晕车贴 鼻舒宁 洗鼻 血压计 体温计 药盒 分药盒 润喉糖 爽水 止痒 保健品 口服液 补剂 营养",
        "膳食纤维 免疫力 助眠 缓解疲劳 颈椎 腰椎 关节 护眼 气血 滋补 养生 调理 贴手腕 久坐",
    ),
    (
        "数码家电",
        "充电宝 移动电源 数据线 快充 充电器 充电头 插排 排插 插座 转换器 转接头 耳机 蓝牙耳机 降噪耳机 音箱 音响 手机壳 手机支架 电脑支架 支架 键盘 鼠标 鼠标垫 硬盘 U盘 扩展坞 摄像头 录音笔 电子书 阅读器 吹风机 卷发棒 直发梳 电动牙刷 剃须刀 挂烫机 熨斗 吸尘器 扫地机 除螨仪 投影仪 打印机 拍立得 相机 麦克风",
        "蓝牙 降噪 续航 快充 Type-C 磁吸 无线 音质 像素 接口 功率",
    ),
    (
        "出行装备",
        "行李箱 拉杆箱 登机箱 收纳包 分装瓶 洗漱包 压缩袋 一次性内裤 一次性床单 一次性浴巾 一次性用品 旅行装 便携 露营 帐篷 折叠椅 蛋卷桌 野餐垫 充气床 登山 徒步 冲锋 遮阳 晴雨伞 雨衣 防晒帽 颈枕 U型枕 护颈 护照包 卡包 折叠水壶 折叠衣架 晾衣绳",
        "出差 旅行 旅游 露营 酒店 洁癖 飞机 高铁 轻便 折叠 便携 不占地",
    ),
    (
        "母婴宠物",
        "宝宝 儿童 婴儿 幼童 小朋友 奶瓶 纸尿裤 湿巾 辅食 玩具 积木 绘本 故事书 童装 书包 文具 学生 孕妇 产后 哺乳 猫粮 狗粮 猫砂 宠物 零食 猫罐头 逗猫 牵引绳 除臭",
        "小朋友 熊孩子 宝妈 亲子 适龄 启蒙 宠物 猫咪 狗狗",
    ),
    (
        "礼物文创",
        "礼盒 伴手礼 礼物 手账 笔记本 钢笔 签字笔 日历 台历 书签 拼图 乐高 积木 盲盒 摆件 雕塑 相框 冰箱贴 贺卡 鲜花 永生花 盆栽 绿植 香薰礼盒 唱片 黑胶 书 图书",
        "送人 仪式感 包装精致 礼盒装 伴手礼 纪念日 乔迁 贺卡",
    ),
]

# 10 大生活与送礼场景（同时用于商品和文章打标 + 搜索扩展）
SCENES = [
    (
        "送长辈/家长",
        "家长 父母 爸妈 爸爸 妈妈 母亲 父亲 长辈 老人 老年人 中老年 婆婆 公公 岳母 岳父 爷爷 奶奶 外婆 外公 姥姥 姥爷 母亲节 父亲节 家里人 孝敬",
    ),
    (
        "送闺蜜/朋友",
        "闺蜜 朋友 姐妹 同事 伴娘 女生礼物 好友 互送 聚会 闺蜜礼物 女性朋友",
    ),
    (
        "送伴侣/男生",
        "男友 男朋友 老公 先生 男生礼物 男士礼物 女友 女朋友 老婆 对象 伴侣 情人节 七夕 520 结婚 婚礼 新婚",
    ),
    (
        "送礼/节日/乔迁",
        "送礼 礼物 礼盒 伴手礼 乔迁 搬家 新居 生日 纪念日 圣诞 新年 过年 年货 中秋 端午 走心 体面 送人 礼物灵感 送礼灵感",
    ),
    (
        "打工人/办公",
        "打工人 上班 办公 工位 办公室 通勤 午睡 午休 加班 久坐 职场 提神 摸鱼 开工",
    ),
    (
        "睡眠/护颈",
        "睡眠 助眠 失眠 深睡 护颈 颈椎 落枕 枕头 午睡枕 眼罩 熬夜 打呼噜 睡得好",
    ),
    (
        "出行/旅游/露营",
        "出行 出差 旅行 旅游 度假 露营 酒店 飞机 高铁 暑期 便携 一次性 洁癖",
    ),
    (
        "居家/提升幸福感",
        "居家 租房 独居 幸福感 卧室 浴室 卫生间 客厅 厨房 宅家 生活品质 提升",
    ),
    (
        "送小孩/宝妈",
        "送娃 宝宝 小孩 小朋友 儿童 熊孩子 六一 儿童节 宝妈 孕妇 新生儿 满月 孩子",
    ),
    (
        "百元性价比",
        "百元 100元 几十块 平价 性价比 便宜 划算 秒杀 50-200 100块 200元",
    ),
]

PRICE_RE = re.compile(r"[￥¥]\s?(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)\s*(?:元|块钱|块)")


def extract_prices(text):
    ps = []
    for m in PRICE_RE.finditer(text or ""):
        v = m.group(1) or m.group(2)
        if v:
            try:
                fv = float(v)
                if 0.5 <= fv <= 50000 and v not in ps:
                    ps.append(v)
            except ValueError:
                pass
    return ps[:4]


def tag_categories(name, desc, album=""):
    """优先依据商品名判定主品类，避免正文随口提及造成跨品类噪音。"""
    n = name or ""
    d = (desc or "")[:360]
    scored = []
    for cat, name_kws, desc_kws in CATEGORIES:
        score = 0
        for kw in name_kws.split():
            if kw in n:
                score += 10 + min(len(kw), 4)
        # 描述词只在较强命中时计分，且权重远低于商品名
        desc_hits = 0
        for kw in name_kws.split():
            if kw in d:
                desc_hits += 1
        for kw in desc_kws.split():
            if kw in d:
                desc_hits += 1
        if desc_hits >= 2:
            score += min(desc_hits * 2, 8)
        elif desc_hits == 1 and score == 0:
            score += 2
        if score > 0:
            scored.append((score, cat))

    # 专栏兜底
    if not scored:
        if album == "服装推荐":
            scored.append((5, "服饰鞋包"))
        elif album == "好酒推荐":
            scored.append((5, "食品饮料"))
        elif album == "出行好物":
            scored.append((5, "出行装备"))
        elif album == "送礼灵感":
            scored.append((4, "礼物文创"))

    scored.sort(key=lambda x: -x[0])
    if not scored:
        return []
    # 针对“四件套/三件套”防误判：若商品名含碗/杯/餐具或服装词，移除床品家纺
    if any(k in n for k in ("碗", "杯", "餐具", "鞋", "衣", "裤", "裙", "套装")):
        scored = [(sc, cat) for sc, cat in scored if cat != "床品家纺" or any(bk in n for bk in ("床", "被", "枕", "席", "毯", "睡袋"))]
        if not scored:
            return []
    top_score = scored[0][0]
    # 若商品名已有明确命中(>=10)，只保留高分主品类及次高相关性品类(>=6)，过滤掉偶发低分(2)噪音
    if top_score >= 10:
        return [cat for sc, cat in scored if sc >= 6][:2]
    return [cat for sc, cat in scored[:2]]


def tag_scenes(text, title="", album=""):
    """同时结合条目文本、文章标题和专栏名识别适用场景。"""
    t = text or ""
    ht = (title or "") + " " + (album or "")
    hits = []
    for scene, kws in SCENES:
        kw_list = kws.split()
        # 标题/专栏命中直接归入该场景（例如《40个送爸妈的新年礼物清单》里的每一件商品都属于送长辈/家长）
        if any(kw in ht for kw in kw_list) or any(kw in t for kw in kw_list):
            hits.append(scene)
    return hits[:4]


def is_item_line(ln):
    if len(ln) > 42:
        return None
    m = ITEM_RE.match(ln)
    if not m:
        return None
    name = m.group(2).strip(" 　、。，,.")
    if len(name) < 2 or re.fullmatch(r"[\d\s.、]+", name):
        return None
    return int(m.group(1)), name


def build():
    arts = []
    for f in sorted(glob.glob(str(OUT / "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        if not d.get("text"):
            continue
        arts.append(d)

    arts.sort(key=lambda x: x.get("ts") or 0, reverse=True)

    articles, products, pid = [], [], 0
    for a in arts:
        lines = a["text"].split("\n")
        items, cur = [], None
        for ln in lines:
            hit = is_item_line(ln)
            if hit:
                if cur:
                    items.append(cur)
                cur = {"no": hit[0], "name": hit[1], "desc": []}
            elif cur is not None:
                if re.search(r"(往期|上期|传送门|Vol\s|「.*」$|点击)", ln) and len(ln) < 40:
                    items.append(cur)
                    cur = None
                    continue
                cur["desc"].append(ln)
        if cur:
            items.append(cur)

        clean_items = []
        art_cat_counts = {}
        for it in items:
            desc = "\n".join(it["desc"]).strip()
            if len(desc) < 8:
                continue
            prices = extract_prices(it["name"] + " " + desc)
            tags = tag_categories(it["name"], desc, a.get("album", ""))
            scenes = tag_scenes(it["name"] + " " + desc, a["title"], a.get("album", ""))
            for tg in tags:
                art_cat_counts[tg] = art_cat_counts.get(tg, 0) + 1
            clean_items.append({
                "no": it["no"],
                "name": it["name"],
                "desc": desc,
                "prices": prices,
                "tags": tags,
                "scenes": scenes,
            })
            pid += 1
            products.append({
                "id": pid,
                "no": it["no"],
                "name": it["name"],
                "desc": desc[:240],
                "prices": prices[:4],
                "article_id": a["msgid"],
                "article_title": a["title"],
                "date": (a.get("date") or "")[:10],
                "album": a.get("album", ""),
                "ts": a.get("ts") or 0,
                "tags": tags,
                "scenes": scenes,
            })

        art_scenes = tag_scenes(a["text"][:1500], a["title"], a.get("album", ""))
        # 合并文章下所有商品的顶级场景
        for it in clean_items:
            for sc in it["scenes"]:
                if sc not in art_scenes and len(art_scenes) < 5:
                    art_scenes.append(sc)
        art_cats = [k for k, _ in sorted(art_cat_counts.items(), key=lambda x: -x[1])[:4]]
        if not art_cats:
            art_cats = tag_categories(a["title"], a["text"][:500], a.get("album", ""))

        articles.append({
            "id": a["msgid"],
            "title": a["title"],
            "date": (a.get("date") or "")[:10],
            "ts": a.get("ts") or 0,
            "album": a.get("album", ""),
            "url": a["url"],
            "chars": len(a["text"]),
            "tags": art_cats,
            "scenes": art_scenes,
            "items": clean_items,
            "text": a["text"],
        })

    payload = {
        "account": "宵夜的呓语",
        "built": datetime.now().strftime("%Y-%m-%d"),
        "categories": [c[0] for c in CATEGORIES],
        "scenes": [s[0] for s in SCENES],
        "articles": articles,
        "products": products,
    }
    (ROOT / "data" / "kb.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8"
    )

    untagged = sum(1 for p in products if not p["tags"])
    no_scene = sum(1 for p in products if not p["scenes"])
    print(f"articles={len(articles)} products={len(products)} untagged={untagged} no_scene={no_scene}")
    by_cat = {}
    for p in products:
        for t in p["tags"]:
            by_cat[t] = by_cat.get(t, 0) + 1
    print("Categories:", dict(sorted(by_cat.items(), key=lambda x: -x[1])))
    by_sc = {}
    for p in products:
        for s in p["scenes"]:
            by_sc[s] = by_sc.get(s, 0) + 1
    print("Scenes:", dict(sorted(by_sc.items(), key=lambda x: -x[1])))
    return payload


if __name__ == "__main__":
    build()
