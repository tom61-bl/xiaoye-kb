# -*- coding: utf-8 -*-
"""Step5: 把抓取结果聚合成知识库数据（文章 + 去重聚合商品 + 决策结构化字段 + 按需拆包 JSON）"""
import json, re, glob
from pathlib import Path
from datetime import datetime
from collections import defaultdict, Counter
from html.parser import HTMLParser

ROOT = Path(__file__).parent
OUT = ROOT / "data" / "articles"
RAW_DIR = ROOT / "data" / "raw"
WEB_DATA = ROOT.parent / "web_data"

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
        "精华 面霜 水乳 爽肤水 化妆水 乳液 面膜 防晒霜 防晒乳 防晒 口红 唇釉 唇膏 唇膜 素颜霜 洁面 洗面奶 眼霜 眼膜 眼油 卸妆 粉底 气垫 散粉 定妆 遮瑕 妆前 隔离 腮红 眼影 眉笔 睫毛膏 香水 护唇 祛痘 精华液 精华油 冻干 安瓶 美容仪 刮痧 喷雾",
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
        "鱼油 维生素 钙片 镁 锌 铁 叶黄素 褪黑素 辅酶Q10 氨糖 益生菌 蛋白粉 羽衣甘蓝 灵芝 孢子粉 燕窝 花胶 西洋参 阿胶 枸杞 石斛 膏药 膏药贴 药贴 护腰 腰靠 靠背 坐垫 护腕 护肩 按摩仪 按摩器 筋膜枪 颈椎按摩 眼部按摩 泡脚 艾灸 艾草 眼罩 蒸汽眼罩 眼贴 口罩 晕车贴 鼻舒宁 洗鼻 血压计 体温计 药盒 分药盒 润喉糖 爽水 止痒 保健品 口服液 补剂 营养",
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

# 二级细分类型规则（按匹配优先级排列，帮用户把同类好物按“用途”快速切片）
SUB_TYPE_RULES = [
    # 枕头细分（直接解决“买枕头不知道选哪种”）
    ("出行U型枕", ("U型枕", "U 型枕", "充气", "颈枕"), ("枕",)),
    ("办公午睡枕", ("午睡枕", "趴趴枕", "午休"), ()),
    ("家用睡眠枕", ("枕头", "睡眠枕", "护颈枕", "乳胶枕", "记忆枕", "枕芯"), ()),
    # 床品细分
    ("四件套/床单", ("四件套", "三件套", "床单", "床笠", "被套", "老粗布"), ()),
    ("被子/毯子", ("冬被", "夏凉被", "羽绒被", "蚕丝被", "空调被", "被子", "毛毯", "盖毯"), ()),
    ("凉席/睡袋", ("凉席", "睡袋", "绒垫", "床垫"), ()),
    ("毛巾/浴巾", ("浴巾", "毛巾", "干发帽"), ()),
    # 食品饮料细分
    ("水果生鲜", ("果", "梨", "桃", "榴莲", "蓝莓", "红薯", "南瓜", "牛排", "三文鱼", "虾", "肉", "鸡蛋", "火腿", "腊肉"), ()),
    ("酒水饮料", ("酒", "啤酒", "威士忌", "咖啡", "茶", "果汁", "椰子水", "鲜花水", "气泡水", "苏打水", "酸奶", "牛奶"), ()),
    ("零食烘焙", ("饼", "蛋糕", "面包", "吐司", "贝果", "馒头", "三明治", "巧克力", "坚果", "麦片", "燕麦", "奶酪", "薯片", "糖", "干", "能量棒"), ()),
    ("粮油调味", ("面条", "山药面", "大米", "酱油", "酱", "黄油", "蜂蜜", "醋"), ()),
    # 护肤彩妆细分
    ("防晒隔离", ("防晒", "隔离", "素颜霜"), ()),
    ("精华面霜", ("精华", "面霜", "水乳", "乳液", "眼霜", "喷雾", "大白罐", "油"), ()),
    ("面膜洁面", ("面膜", "洁面", "洗面奶", "卸妆", "唇膜"), ()),
    ("彩妆香氛", ("口红", "唇膏", "唇釉", "粉底", "气垫", "遮瑕", "腮红", "香水", "香薰", "香挂"), ()),
    # 洗护个护细分
    ("洗发护发", ("洗发", "护发", "发膜", "头皮", "梳"), ()),
    ("身体口腔", ("沐浴", "身体乳", "护手霜", "牙刷", "牙膏", "漱口水", "搓澡", "洗手液"), ()),
    ("纸巾湿巾", ("抽纸", "卷纸", "纸巾", "湿巾", "湿厕纸", "洗脸巾", "卫生巾"), ()),
    # 服饰鞋包细分
    ("内衣家居服", ("内衣", "文胸", "内裤", "美肤衣", "睡衣", "家居服", "浴袍", "袜", "棉绸"), ()),
    ("鞋靴配饰", ("鞋", "靴", "拖鞋", "包", "帽", "围巾", "手套", "墨镜", "项链", "耳环", "耳圈", "戒指", "珍珠", "首饰", "手表"), ()),
    ("上衣外套裤裙", ("T恤", "卫衣", "毛衣", "针织", "衬衫", "外套", "羽绒", "冲锋衣", "裤", "裙"), ()),
    # 健康保健细分
    ("护具按摩膏药", ("膏药", "药贴", "护腰", "腰靠", "护腕", "护肩", "按摩", "筋膜枪", "刮灸", "眼罩", "眼贴", "冷敷"), ()),
    ("滋补养生", ("燕窝", "花胶", "灵芝", "孢子粉", "石斛", "桃胶", "西洋参", "阿胶", "沉香"), ()),
    ("营养补剂/常备", ("鱼油", "维生素", "钙", "叶黄素", "益生菌", "氨糖", "羽衣甘蓝", "鼻舒宁", "药盒", "蛋白粉"), ()),
    # 厨房/家居/数码/出行
    ("锅具厨电", ("锅", "烤箱", "炸锅", "破壁", "电饭煲", "水壶"), ()),
    ("杯具餐具", ("杯", "碗", "盘", "餐具", "饭盒", "保鲜盒", "菜刀", "砧板"), ()),
    ("清洁收纳", ("清洁", "马桶", "洗衣", "除湿", "除螨", "粘毛", "收纳", "书架", "拖把", "垃圾袋"), ()),
    ("数码外设", ("充电", "数据线", "耳机", "音箱", "音响", "支架", "鼠标", "键盘", "挂绳", "吹风机"), ()),
    ("出行便携", ("行李箱", "一次性", "隔脏", "折叠", "露营", "雨伞", "分装"), ()),
]

# 决策亮点标签规则（从商品描述中提炼 2~3 个一眼扫到的买手亮点）
HIGHLIGHT_RULES = [
    ("酒店同款", ("五星酒店", "酒店同款", "亚朵", "希尔顿", "万豪")),
    ("山姆/大牌同源", ("山姆", "某姆", "同源", "代工厂", "供应商", "外贸")),
    ("反复回购", ("回购", "复购", "买过好几次", "无限回购", "空瓶", "一直买")),
    ("配料干净", ("配料表", "无添加", "0添加", "零添加", "有机", "纯度100%")),
    ("A类亲肤", ("A类", "裸感", "亲肤", "纯棉", "桑蚕丝", "天丝", "莫代尔")),
    ("护颈/支撑好", ("护颈", "支撑", "颈椎", "不塌", "护腰", "人体工学")),
    ("便携/可折叠", ("便携", "折叠", "充气", "轻便", "不占地", "随身")),
    ("体面礼盒", ("礼盒", "送人", "体面", "包装精致", "走心", "伴手礼")),
    ("可水洗/好打理", ("水洗", "机洗", "好打理", "免洗", "一次性")),
    ("凉感/透气", ("凉感", "冰丝", "透气", "不闷", "控温")),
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


def norm_product_key(name):
    s = re.sub(r"[￥¥]\s?\d+(?:\.\d+)?|\d+(?:\.\d+)?\s*(?:元|块钱|块)", "", name or "")
    s = re.sub(r"[（(][^）)]{1,10}[）)]", "", s)
    s = re.sub(r"[\s·•\-—_、。，,.;；:：!！?？/＆&|｜]+", "", s).lower()
    return s or (name or "").strip().lower()


def tag_categories(name, desc, album=""):
    n = name or ""
    d = (desc or "")[:360]
    scored = []
    for cat, name_kws, desc_kws in CATEGORIES:
        score = 0
        for kw in name_kws.split():
            if kw in n:
                score += 10 + min(len(kw), 4)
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
    if any(k in n for k in ("碗", "杯", "餐具", "鞋", "衣", "裤", "裙", "套装")):
        scored = [
            (sc, cat)
            for sc, cat in scored
            if cat != "床品家纺" or any(bk in n for bk in ("床", "被", "枕", "席", "毯", "睡袋"))
        ]
        if not scored:
            return []
    top_score = scored[0][0]
    if top_score >= 10:
        return [cat for sc, cat in scored if sc >= 6][:2]
    return [cat for sc, cat in scored[:2]]


def tag_scenes(text, title="", album=""):
    t = text or ""
    ht = (title or "") + " " + (album or "")
    hits = []
    for scene, kws in SCENES:
        kw_list = kws.split()
        if any(kw in ht for kw in kw_list) or any(kw in t for kw in kw_list):
            hits.append(scene)
    return hits[:4]


def detect_sub_type(name, desc):
    n = name or ""
    nd = n + " " + (desc or "")[:120]
    for label, kws, req_all in SUB_TYPE_RULES:
        if req_all and not all(r in n for r in req_all):
            continue
        if any(k in n for k in kws):
            return label
    for label, kws, req_all in SUB_TYPE_RULES:
        if req_all and not all(r in nd for r in req_all):
            continue
        if any(k in nd for k in kws):
            return label
    return ""


def extract_highlights(name, desc, min_price, rec_count):
    txt = (name or "") + " " + (desc or "")
    out = []
    if rec_count >= 2:
        out.append(f"博主推荐{rec_count}次")
    for label, kws in HIGHLIGHT_RULES:
        if any(k in txt for k in kws):
            out.append(label)
        if len(out) >= 3:
            break
    if min_price is not None and min_price <= 100 and len(out) < 3:
        out.append("百元内")
    return out[:3]


def extract_who_for(name, desc, scenes):
    txt = (name or "") + " " + (desc or "")[:300]
    if any(k in txt for k in ("午睡", "趴睡", "工位", "上班", "办公室", "久坐")):
        return "适合办公/午休/久坐党"
    if any(k in txt for k in ("爸妈", "父母", "长辈", "老人", "妈妈", "爸爸", "外婆")):
        return "适合送爸妈/长辈自用"
    if any(k in txt for k in ("出差", "旅行", "酒店", "洁癖", "露营", "飞机", "高铁")):
        return "适合出差/旅行/露营"
    if any(k in txt for k in ("颈椎", "落枕", "失眠", "助眠", "深睡", "睡眠")):
        return "适合重睡眠/护颈需求"
    if any(k in txt for k in ("敏感肌", "干皮", "油皮", "敏肌")):
        return "适合对应肤质日常护理"
    if any(k in txt for k in ("送礼", "礼物", "闺蜜", "乔迁", "体面", "礼盒")):
        return "适合走心送礼/自用两相宜"
    if any(k in txt for k in ("宝宝", "儿童", "小孩", "小朋友", "孕")):
        return "适合亲子/儿童家庭"
    if scenes:
        return f"适合{scenes[0]}场景"
    return "日常高口碑实用好物"


def extract_quote(desc):
    """提取最具信息量的一句买手评价，跳过“点击链接/之前推过”等客套句。"""
    if not desc:
        return ""
    clean = re.sub(r"\s+", " ", desc).strip()
    sents = re.split(r"(?<=[。！？!?])", clean)
    skip_re = re.compile(r"(点击|小程序|团购|链接|下单|扫码|微信|公众号|往期|传送门|评论区|券后|拍下)")
    best = ""
    for s in sents:
        s = s.strip()
        if len(s) < 12:
            continue
        if skip_re.search(s) and len(s) < 35:
            continue
        best = s
        # 优先选带明确评价词的句子
        if any(k in s for k in ("推荐", "好用", "舒服", "适合", "值得", "回购", "口感", "质感", "支撑", "性价比", "顶", "香", "软", "滑", "实用")):
            break
    if not best:
        best = clean
    return best[:78] + ("…" if len(best) > 78 else "")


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


class _WxImageExtractor(HTMLParser):
    """按原文 DOM 顺序提取每条商品标题下方的实拍图片。"""
    def __init__(self):
        super().__init__()
        self.in_js = False
        self.depth = 0
        self.skip = 0
        self.events = []
        self.cur_text = []

    def flush_text(self):
        t = "".join(self.cur_text).replace("\u200b", "").replace("\xa0", " ")
        t = re.sub(r"[ \t]+", " ", t).strip()
        if t:
            self.events.append(("text", t))
        self.cur_text = []

    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        if not self.in_js and ad.get("id") == "js_content":
            self.in_js = True
            self.depth = 1
            return
        if not self.in_js:
            return
        self.depth += 1
        if tag in ("script", "style", "svg"):
            self.skip += 1
            return
        if self.skip:
            return
        if tag in ("section", "p", "div", "br", "li", "h1", "h2", "h3", "h4", "blockquote"):
            self.flush_text()
        if tag == "img":
            src = ad.get("data-src") or ad.get("src") or ""
            if src.startswith("//"):
                src = "https:" + src
            if "mmbiz.qpic.cn" in src:
                self.flush_text()
                self.events.append(("img", {
                    "src": src,
                    "w": ad.get("data-w", ""),
                    "ratio": ad.get("data-ratio", ""),
                    "type": ad.get("data-type", ""),
                }))

    def handle_endtag(self, tag):
        if not self.in_js:
            return
        if tag in ("script", "style", "svg") and self.skip:
            self.skip -= 1
        if not self.skip and tag in ("section", "p", "div", "li", "h1", "h2", "h3", "h4", "blockquote"):
            self.flush_text()
        self.depth -= 1
        if self.depth <= 0:
            self.flush_text()
            self.in_js = False

    def handle_data(self, data):
        if self.in_js and not self.skip:
            self.cur_text.append(data)


def _is_good_product_img(meta, boilerplate_urls):
    src = meta["src"]
    if src in boilerplate_urls:
        return False
    try:
        if meta["w"] and float(meta["w"]) < 240:
            return False
    except ValueError:
        pass
    try:
        if meta["ratio"]:
            r = float(meta["ratio"])
            # 过滤极端长条分隔线或超长截图
            if r < 0.35 or r > 2.3:
                return False
    except ValueError:
        pass
    return True


def build_image_index():
    """扫描 raw/*.html，过滤全库高频装饰图，提取每篇文章每个编号条目的图片列表。"""
    if not RAW_DIR.exists():
        return {}
    raw_files = sorted(RAW_DIR.glob("*.html"))
    url_art_count = Counter()
    raw_cache = {}
    for f in raw_files:
        s = f.read_text(encoding="utf-8", errors="ignore")
        raw_cache[f.stem] = s
        for u in set(re.findall(r'data-src="(https://mmbiz\.qpic\.cn/[^"]+)"', s)):
            url_art_count[u] += 1
    boilerplate = {u for u, c in url_art_count.items() if c >= 3}

    img_map = {}
    for msgid, html_str in raw_cache.items():
        parser = _WxImageExtractor()
        parser.feed(html_str)
        by_no = {}
        cur_no = None
        for kind, val in parser.events:
            if kind == "text":
                hit = is_item_line(val)
                if hit:
                    cur_no = hit[0]
                    by_no.setdefault(cur_no, [])
                elif cur_no is not None and re.search(r"(往期|上期|传送门|Vol\s|「.*」$|点击)", val) and len(val) < 40:
                    cur_no = None
            elif kind == "img" and cur_no is not None:
                if _is_good_product_img(val, boilerplate):
                    by_no[cur_no].append(val)

        # 每条商品优先选非 gif 的清晰图，最多保留 3 张
        clean_by_no = {}
        for no, metas in by_no.items():
            non_gif = [m["src"] for m in metas if m.get("type") != "gif"]
            chosen = non_gif if non_gif else [m["src"] for m in metas]
            if chosen:
                clean_by_no[no] = chosen[:3]
        img_map[msgid] = clean_by_no
    return img_map


def build():
    arts = []
    for f in sorted(glob.glob(str(OUT / "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        if not d.get("text"):
            continue
        arts.append(d)

    arts.sort(key=lambda x: x.get("ts") or 0, reverse=True)
    img_index = build_image_index()

    articles, raw_products = [], []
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
            item_imgs = img_index.get(a["msgid"], {}).get(it["no"], [])
            for tg in tags:
                art_cat_counts[tg] = art_cat_counts.get(tg, 0) + 1
            clean_items.append({
                "no": it["no"],
                "name": it["name"],
                "desc": desc,
                "prices": prices,
                "tags": tags,
                "scenes": scenes,
                "imgs": item_imgs,
            })
            raw_products.append({
                "no": it["no"],
                "name": it["name"],
                "desc": desc,
                "prices": prices[:4],
                "article_id": a["msgid"],
                "article_title": a["title"],
                "date": (a.get("date") or "")[:10],
                "album": a.get("album", ""),
                "ts": a.get("ts") or 0,
                "tags": tags,
                "scenes": scenes,
                "imgs": item_imgs,
            })

        art_scenes = tag_scenes(a["text"][:1500], a["title"], a.get("album", ""))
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

    # ---------- 去重聚合（相同商品合并为 1 条主记录 + 多次推荐时间线） ----------
    grouped = defaultdict(list)
    for rp in raw_products:
        grouped[norm_product_key(rp["name"])].append(rp)

    products = []
    pid = 0
    for key, grp in grouped.items():
        grp.sort(key=lambda x: x["ts"], reverse=True)
        # 选最新且最完整的名称
        primary = grp[0]
        # 合并所有出现过的价格、品类、场景
        all_prices = []
        all_tags = []
        all_scenes = []
        all_desc_parts = []
        mentions = []
        seen_art = set()
        best_img = ""
        for g in grp:
            if not best_img and g.get("imgs"):
                best_img = g["imgs"][0]
            for pr in g["prices"]:
                if pr not in all_prices:
                    all_prices.append(pr)
            for tg in g["tags"]:
                if tg not in all_tags:
                    all_tags.append(tg)
            for sc in g["scenes"]:
                if sc not in all_scenes:
                    all_scenes.append(sc)
            all_desc_parts.append(g["desc"])
            art_key = (g["article_id"], g["no"])
            if art_key not in seen_art:
                seen_art.add(art_key)
                mentions.append({
                    "article_id": g["article_id"],
                    "article_title": g["article_title"],
                    "date": g["date"],
                    "no": g["no"],
                    "album": g["album"],
                    "quote": extract_quote(g["desc"]),
                })

        nums = []
        for pr in all_prices:
            try:
                fv = float(pr)
                if fv > 0:
                    nums.append(fv)
            except ValueError:
                pass
        min_price = min(nums) if nums else None
        combined_desc = "\n".join(all_desc_parts)
        rec_count = len(mentions)
        sub_type = detect_sub_type(primary["name"], combined_desc)
        highlights = extract_highlights(primary["name"], combined_desc, min_price, rec_count)
        who_for = extract_who_for(primary["name"], combined_desc, all_scenes)
        quote = extract_quote(primary["desc"])

        pid += 1
        products.append({
            "id": pid,
            "no": primary["no"],
            "name": primary["name"],
            "img": best_img,
            "quote": quote,
            "who_for": who_for,
            "highlights": highlights,
            "sub_type": sub_type,
            "desc": combined_desc[:420],
            "prices": all_prices[:4],
            "min_price": min_price,
            "rec_count": rec_count,
            "mentions": mentions,
            "article_id": primary["article_id"],
            "article_title": primary["article_title"],
            "date": primary["date"],
            "album": primary["album"],
            "ts": primary["ts"],
            "tags": all_tags[:2],
            "scenes": all_scenes[:4],
        })

    products.sort(key=lambda x: (-x["rec_count"], -x["ts"]))

    built_date = datetime.now().strftime("%Y-%m-%d")
    categories_list = [c[0] for c in CATEGORIES]
    scenes_list = [s[0] for s in SCENES]

    # 1. 完整单文件数据（供本地离线 HTML 使用）
    full_payload = {
        "account": "宵夜的呓语",
        "built": built_date,
        "raw_product_count": len(raw_products),
        "categories": categories_list,
        "scenes": scenes_list,
        "articles": articles,
        "products": products,
    }
    (ROOT / "data" / "kb.json").write_text(
        json.dumps(full_payload, ensure_ascii=False), encoding="utf-8"
    )

    # 2. 线上按需拆包数据（供 GitHub Pages 秒开首屏 + 按需加载原文）
    WEB_DATA.mkdir(parents=True, exist_ok=True)
    art_dir = WEB_DATA / "articles"
    art_dir.mkdir(parents=True, exist_ok=True)

    article_summaries = []
    for a in articles:
        clean_excerpt = re.sub(r"\s+", " ", a["text"]).strip()[:200]
        article_summaries.append({
            "id": a["id"],
            "title": a["title"],
            "date": a["date"],
            "ts": a["ts"],
            "album": a["album"],
            "url": a["url"],
            "chars": a["chars"],
            "tags": a["tags"],
            "scenes": a["scenes"],
            "item_count": len(a["items"]),
            "excerpt": clean_excerpt,
            "item_names": " ".join(it["name"] for it in a["items"]),
        })
        (art_dir / f"{a['id']}.json").write_text(
            json.dumps(a, ensure_ascii=False), encoding="utf-8"
        )

    catalog_payload = {
        "account": "宵夜的呓语",
        "built": built_date,
        "raw_product_count": len(raw_products),
        "categories": categories_list,
        "scenes": scenes_list,
        "articles": article_summaries,
        "products": products,
    }
    catalog_path = WEB_DATA / "catalog.json"
    catalog_path.write_text(
        json.dumps(catalog_payload, ensure_ascii=False), encoding="utf-8"
    )

    rep_cnt = sum(1 for p in products if p["rec_count"] >= 2)
    with_img = sum(1 for p in products if p.get("img"))
    print(f"articles={len(articles)} raw_products={len(raw_products)} unique_products={len(products)} repurchased={rep_cnt} with_img={with_img}")
    print(f"catalog.json={catalog_path.stat().st_size/1024:.1f} KB (split articles={len(articles)} files)")
    return full_payload


if __name__ == "__main__":
    build()
