# ============================================================
# 成就系统 (70+ achievements)
# ============================================================
import sys

ACHIEVEMENTS = {}

def reg(aid, name, icon, desc, condition, hidden=False):
    ACHIEVEMENTS[aid] = {"id": aid, "name": name, "icon": icon, "desc": desc, "condition": condition, "hidden": hidden}

# === 年龄成就 ===
reg("age_18", "长大成人", "\ud83c\udf80", "活到18岁", lambda p: p.get("\u5e74\u9f84",0) >= 18)
reg("age_30", "而立之年", "\ud83c\udfd6", "过完30岁生日", lambda p: p.get("\u5e74\u9f84",0) >= 30)
reg("age_40", "不惑之年", "\ud83c\udfd9", "过完40岁生日", lambda p: p.get("\u5e74\u9f84",0) >= 40)
reg("age_50", "知命之年", "\ud83c\udfd8", "过完50岁生日", lambda p: p.get("\u5e74\u9f84",0) >= 50)
reg("age_60", "六十甲子", "\ud83d\udd06", "过完60岁生日", lambda p: p.get("\u5e74\u9f84",0) >= 60)
reg("age_70", "古稀长寿", "\ud83d\udd06", "过完70岁生日", lambda p: p.get("\u5e74\u9f84",0) >= 70)
reg("age_80", "耄耋之年", "\ud83d\udd18", "过完80岁生日", lambda p: p.get("\u5e74\u9f84",0) >= 80)
reg("age_90", "鲐背之年", "\ud83d\udd18", "过完90岁生日", lambda p: p.get("\u5e74\u9f84",0) >= 90)
reg("age_100", "百岁老人", "\ud83c\udfb6", "活到100岁", lambda p: p.get("\u5e74\u9f84",0) >= 100)
reg("century_plus", "世纪见证者", "\u23f0", "跨过100岁门槛", lambda p: p.get("\u5e74\u9f84",0) >= 100)

# === 基础属性 ===
reg("charisma_50", "讨人喜欢", "\u2b50", "魅力达到50", lambda p: p.get("\u9b45\u529b",0) >= 50)
reg("happy_50", "开心每一天", "\ud83d\ude0a", "快乐达到50", lambda p: p.get("\u5feb\u4e50",0) >= 50)
reg("first_gold", "第一桶金", "\ud83e\udd47", "财富达到100", lambda p: p.get("\u8d22\u5bcc",0) >= 100)
reg("all_attr_100", "全能超人", "🏏", "所有属性达到一定水平", lambda p: all(p.get(a,50) >= __import__("sys").modules["game_engine_base"].ATTR_NATURAL_CAPS.get(a,100)*0.5 for a in ["体力","智力","魅力","财富","快乐","健康","意志力","人脉"]))

# === 学历等级成就 ===
reg("graduate_high", "高中毕业", "\ud83c\udf97", "完成高中学业", lambda p: p.get("\u5b66\u5386\u7b49\u7ea7",0) >= 1)
reg("graduate_college", "大学毕业", "\ud83c\udf97", "完成大学学业", lambda p: p.get("\u5b66\u5386\u7b49\u7ea7",0) >= 2)
reg("graduate_master", "硕士毕业", "\ud83c\udf97", "获得硕士学位", lambda p: p.get("\u5b66\u5386\u7b49\u7ea7",0) >= 3)
reg("graduate_phd", "博士毕业", "\ud83c\udf97", "获得博士学位", lambda p: p.get("\u5b66\u5386\u7b49\u7ea7",0) >= 4)

# === 财富成就 ===
reg("car_owner", "有车一族", "\ud83d\ude9b", "财富达到100", lambda p: p.get("\u8d22\u5bcc",0) >= 100)
reg("real_estate", "买房了", "\ud83c\udf54", "财富达到300", lambda p: p.get("\u8d22\u5bcc",0) >= 300)
reg("savings_500", "小有积蓄", "\ud83c\udf5f", "财富达到500", lambda p: p.get("\u8d22\u5bcc",0) >= 500)
reg("trust_fund", "天降横财", "\ud83c\udf80", "单次获得500以上财富", lambda p: p.get("\u8d22\u5bcc",0) >= 500)
reg("broke", "破产", "\ud83c\udfb2", "财富降到负数", lambda p: p.get("\u8d22\u5bcc",0) < 0)

# === 爱情与社交 ===
reg("first_love", "初恋", "\ud83d\udc97", "经历初恋事件", lambda p: p.get("\u6709\u914d\u5076",False) or p.get("\u5a5a\u59fb\u5e74\u4efd",0) > 0)
reg("golden_wedding", "金婚", "\ud83d\udc92", "婚姻维持50年", lambda p: p.get("\u5a5a\u59fb\u5e74\u4efd",0) >= 50 and p.get("\u5feb\u4e50",0) > 0)
reg("retire", "光荣退休", "\ud83c\udfc4", "活到退休年龄", lambda p: p.get("\u5e74\u9f84",0) >= 60)

# === 死亡与生存 ===
reg("die_and_live", "死而复生", "\ud83d\ude4f", "体力归零后被救活", lambda p: p.get("\u4f53\u529b",50) <= 0 and p.get("\u5b58\u6d3b",True))
reg("vegetable", "植物人", "\ud83c\udf36", "体力归零但存活", lambda p: p.get("\u4f53\u529b",50) <= 0 and p.get("\u5b58\u6d3b",True))
reg("miracle", "医学奇迹", "\u2728", "在健康极低的情况下活到80岁", lambda p: p.get("\u5e74\u9f84",0)>=80 and p.get("\u5065\u5eb7",0)<=20, hidden=True)
reg("disease_resistant", "百毒不侵", "\ud83d\udee1", "从未生病活到60岁", lambda p: p.get("\u5e74\u9f84",0)>=60 and p.get("\u603b\u751f\u75c5\u6b21\u6570",0)==0, hidden=True)

# === 人格与生活方式 ===
reg("risk_taker", "冒险家", "\ud83c\udf35", "冒险值达到50", lambda p: p.get("\u5192\u9669_\u4fdd\u5b88",0) >= 50)
reg("cautious", "保守派", "\ud83d\udd1d", "保守值达到50", lambda p: p.get("\u5192\u9669_\u4fdd\u5b88",0) <= -50)
reg("introvert", "社恐", "\ud83d\ude41", "内向值达到50", lambda p: p.get("\u5916\u5411_\u5185\u5411",0) <= -50)
reg("extrovert", "社牛", "\ud83c\udf80", "外向值达到50", lambda p: p.get("\u5916\u5411_\u5185\u5411",0) >= 50)

# === 职业成就 ===
reg("first_job", "初入职场", "\ud83d\udcbc", "获得第一份正式职业", lambda p: p.get("\u804c\u4e1a\u7b49\u7ea7",0) >= 1 or p.get("\u804c\u4e1a\u58f0\u671b",0) >= 10)
reg("career_100", "职场巅峰", "\ud83c\udfaf", "职业声望达到100", lambda p: p.get("\u804c\u4e1a\u58f0\u671b",0) >= 100)
reg("fast_riser", "晋升达人", "\ud83c\udfaf", "连续3年获得晋升", lambda p: p.get("\u6700\u9ad8\u804c\u4e1a\u7b49\u7ea7",0) >= 3)
reg("industry_elite", "行业精英", "\ud83c\udf1f", "达到职业等级5+", lambda p: p.get("\u6700\u9ad8\u804c\u4e1a\u7b49\u7ea7",0) >= 5)
reg("career_shifter", "跨界高手", "\ud83d\udd00", "换过3条不同职业路线", lambda p: len(set(p.get("career_history",[]))) >= 3)
reg("wealth_free", "财富自由", "\ud83d\udcb8", "创业达到最高级", lambda p: p.get("\u521b\u4e1a\u7b49\u7ea7",0) >= 5)
reg("long_career", "长青生涯", "\ud83c\udf28", "最高职业后活到60岁", lambda p: p.get("\u5e74\u9f84",0)>=60 and p.get("\u6700\u9ad8\u804c\u4e1a","")!="")
reg("entrepreneur", "创业者", "\ud83d\ude8c", "选择创业>=2次", lambda p: p.get("\u521b\u4e1a\u6b21\u6570",0) >= 2)
reg("business_3", "连续创业", "\ud83d\ude8c", "创业3次", lambda p: p.get("\u521b\u4e1a\u6b21\u6570",0) >= 3)
reg("boss", "当老板", "\ud83d\udc48", "创业成功", lambda p: p.get("\u521b\u4e1a\u6b21\u6570",0) >= 1)

# === 九大体系成就 ===
reg("cultivation_first", "灵根觉醒", "\ud83c\udf1d", "踏上修仙之路", lambda p: p.get("main_system")=="cultivation")
reg("cultivation_5", "筑基有成", "\u4e38", "修仙达到筑基境", lambda p: p.get("main_system")=="cultivation" and p.get("hidden_systems",{}).get("cultivation",{}).get("realm",0)>=1)
reg("cultivation_10", "金丹大成", "\ud83d\udd1b", "修仙达到金丹境", lambda p: p.get("main_system")=="cultivation" and p.get("hidden_systems",{}).get("cultivation",{}).get("realm",0)>=2)
reg("vampire_first", "血族初拥", "\ud83e\udde0", "觉醒血族血脉", lambda p: p.get("main_system")=="vampire")
reg("beast_first", "兽血沸腾", "\ud83d\udc3a", "激活兽化血脉", lambda p: p.get("main_system")=="beast")
reg("mech_first", "机械改造", "\ud83e\uddbb", "接受机械改造", lambda p: p.get("main_system")=="mech")
reg("spirit_first", "通灵者", "\ud83d\udc7b", "开启通灵之眼", lambda p: p.get("main_system")=="spirit")
reg("art_master", "艺术大师", "\ud83c\udfa8", "创作传世之作", lambda p: p.get("main_system")=="art")
reg("magic_first", "魔力觉醒", "\ud83e\udde9", "觉醒魔法天赋", lambda p: p.get("main_system")=="magic")
reg("psychic_first", "异能觉醒", "\ud83e\uddec", "觉醒异能", lambda p: p.get("main_system")=="psychic")
reg("faith_first", "初传福音", "\ud83d\udd4f", "获得第一个信徒", lambda p: p.get("main_system")=="faith")

# === 道德成就 ===
reg("evil_morality", "魔王", "\ud83d\udc07", "道德达到-100", lambda p: p.get("\u9053\u5fb7",0) <= -100)
reg("good_morality", "圣人", "\ud83d\udc07", "道德达到100", lambda p: p.get("\u9053\u5fb7",0) >= 100)



# === 体系进阶成就 ===
reg("sys_cultivation_3", "筑基修士", "🔮", "修仙达到筑基境以上", lambda p: p.get("hidden_systems",{}).get("cultivation",{}).get("realm",0) >= 2)
reg("sys_cultivation_5", "元婴大能", "🔮", "修仙达到元婴境", lambda p: p.get("hidden_systems",{}).get("cultivation",{}).get("realm",0) >= 4)
reg("sys_cultivation_9", "飞升成仙", "🌟", "修仙飞升，超脱凡尘", lambda p: p.get("hidden_systems",{}).get("cultivation",{}).get("realm",0) >= 9)
reg("sys_vampire_3", "血族骑士", "🦇", "血族达到骑士阶", lambda p: p.get("hidden_systems",{}).get("vampire",{}).get("realm",0) >= 3)
reg("sys_vampire_5", "血族公爵", "🦇", "血族达到公爵阶", lambda p: p.get("hidden_systems",{}).get("vampire",{}).get("realm",0) >= 5)
reg("sys_vampire_9", "血祖降临", "🌟", "成为血族之祖", lambda p: p.get("hidden_systems",{}).get("vampire",{}).get("realm",0) >= 9)
reg("sys_beast_3", "兽王觉醒", "🐾", "兽化达到兽王阶", lambda p: p.get("hidden_systems",{}).get("beast",{}).get("realm",0) >= 3)
reg("sys_beast_5", "领主级兽化", "🐾", "兽化达到领主阶", lambda p: p.get("hidden_systems",{}).get("beast",{}).get("realm",0) >= 5)
reg("sys_beast_9", "万兽之主", "🌟", "成为万兽之主", lambda p: p.get("hidden_systems",{}).get("beast",{}).get("realm",0) >= 9)
reg("sys_mech_3", "半机械体", "⚙️", "机械改造达到半机械阶", lambda p: p.get("hidden_systems",{}).get("mech",{}).get("realm",0) >= 3)
reg("sys_mech_5", "智能融合", "⚙️", "机械改造达到智能融合阶", lambda p: p.get("hidden_systems",{}).get("mech",{}).get("realm",0) >= 5)
reg("sys_mech_9", "宇宙意志", "🌟", "意识与宇宙融为一体", lambda p: p.get("hidden_systems",{}).get("mech",{}).get("realm",0) >= 9)
reg("sys_spirit_3", "驱灵师", "👻", "通灵达到驱灵师阶", lambda p: p.get("hidden_systems",{}).get("spirit",{}).get("realm",0) >= 3)
reg("sys_spirit_5", "灵魂掌控", "👻", "通灵达到灵魂掌控阶", lambda p: p.get("hidden_systems",{}).get("spirit",{}).get("realm",0) >= 5)
reg("sys_spirit_9", "轮回主宰", "🌟", "成为冥界之主", lambda p: p.get("hidden_systems",{}).get("spirit",{}).get("realm",0) >= 9)
reg("sys_art_3", "艺术大师", "🎨", "艺术达到大师阶", lambda p: p.get("hidden_systems",{}).get("art",{}).get("realm",0) >= 3)
reg("sys_art_5", "传奇艺术家", "🎨", "艺术达到传奇阶", lambda p: p.get("hidden_systems",{}).get("art",{}).get("realm",0) >= 5)
reg("sys_art_9", "理型之主", "🌟", "成为艺术之神", lambda p: p.get("hidden_systems",{}).get("art",{}).get("realm",0) >= 9)
reg("sys_magic_3", "大法师", "✨", "魔法达到大法师阶", lambda p: p.get("hidden_systems",{}).get("magic",{}).get("realm",0) >= 3)
reg("sys_magic_5", "魔导师", "✨", "魔法达到魔导师阶", lambda p: p.get("hidden_systems",{}).get("magic",{}).get("realm",0) >= 5)
reg("sys_magic_9", "创世法师", "🌟", "成为创世法师", lambda p: p.get("hidden_systems",{}).get("magic",{}).get("realm",0) >= 9)
reg("sys_psychic_3", "念力大师", "🧠", "异能达到念力大师阶", lambda p: p.get("hidden_systems",{}).get("psychic",{}).get("realm",0) >= 3)
reg("sys_psychic_5", "现实扭曲", "🧠", "异能达到现实扭曲阶", lambda p: p.get("hidden_systems",{}).get("psychic",{}).get("realm",0) >= 5)
reg("sys_psychic_9", "规则改写", "🌟", "成为规则改写者", lambda p: p.get("hidden_systems",{}).get("psychic",{}).get("realm",0) >= 9)
reg("sys_faith_3", "主教", "✝️", "信仰达到主教阶", lambda p: p.get("hidden_systems",{}).get("faith",{}).get("realm",0) >= 3)
reg("sys_faith_5", "圣者", "✝️", "信仰达到圣者阶", lambda p: p.get("hidden_systems",{}).get("faith",{}).get("realm",0) >= 5)
reg("sys_faith_9", "成神", "🌟", "登临神座", lambda p: p.get("hidden_systems",{}).get("faith",{}).get("realm",0) >= 9)

# === 职业进阶成就 ===
reg("career_tech_3", "技术骨干", "💻", "科技路线达到高级工程师", lambda p: p.get("科技等级",0) >= 3)
reg("career_tech_6", "技术领袖", "💻", "科技路线达到CTO", lambda p: p.get("科技等级",0) >= 6)
reg("career_biz_3", "营销专家", "📊", "商业路线达到销售经理", lambda p: p.get("商业等级",0) >= 3)
reg("career_biz_6", "商界巨子", "📊", "商业路线达到CEO", lambda p: p.get("商业等级",0) >= 6)
reg("career_creative_3", "设计新锐", "🎨", "创意路线达到高级设计师", lambda p: p.get("创意等级",0) >= 3)
reg("career_creative_6", "创意教父", "🎨", "创意路线达到首席创意官", lambda p: p.get("创意等级",0) >= 6)
reg("career_gov_3", "中层干部", "🏛️", "公务员路线达到处级", lambda p: p.get("公务员等级",0) >= 3)
reg("career_gov_6", "高级官员", "🏛️", "公务员路线达到部级", lambda p: p.get("公务员等级",0) >= 6)
reg("career_sport_3", "专业运动员", "⚽", "体育路线达到省队水平", lambda p: p.get("体育等级",0) >= 3)
reg("career_sport_6", "传奇运动员", "⚽", "体育路线达到传奇级", lambda p: p.get("体育等级",0) >= 6)
reg("career_startup_3", "创业新贵", "🚀", "创业达到企业级", lambda p: p.get("创业等级",0) >= 3)
reg("career_startup_6", "商业帝国", "🚀", "创业达到商业帝国级", lambda p: p.get("创业等级",0) >= 6)

# === 结局相关成就 ===
reg("ending_collector", "百味人生", "🎭", "解锁过3种不同结局", lambda p: len(p.get("已解锁结局", [])) >= 3, hidden=True)
reg("ng_plus_3", "三世轮回", "🔄", "完成3周目游戏", lambda p: p.get("重开次数", 0) >= 3, hidden=True)
reg("ng_plus_10", "十世修行", "♾️", "完成10周目游戏", lambda p: p.get("重开次数", 0) >= 10, hidden=True)

# === 融合成就 ===
reg("fusion_sys_career", "道器合一", "⚡", "任意体系realm>=6且职业等级>=5", lambda p: (
    sum(1 for s in p.get("hidden_systems",{}).values() if s.get("realm",0) >= 6) >= 1
    and p.get(p.get("当前职业路径","")+"等级",0) >= 5
))

ACHIEVEMENT_LIST = list(ACHIEVEMENTS.values())


# ===== 交融成就 =====
reg("fusion_trigger", "初识交融", "🔗", "触发第一次职业与体系的交融事件",
    lambda p: p.get("已触发交融事件", False))
reg("fusion_dual", "双修达人", "⚡", "职业等级达Lv4且体系境界达realm5",
    lambda p: p.get(p.get("当前职业路径","")+"等级", 0) >= 4 and
             p.get("hidden_systems",{}).get(p.get("main_system",""),{}).get("realm",0) >= 5)
reg("fusion_collector", "交融收藏家", "💎", "触发过3种不同的交融事件",
    lambda p: len(p.get("已触发交融事件列表", [])) >= 3)
reg("fusion_legend", "交融传奇", "👑", "达成任意一个交融结局",
    lambda p: p.get("当前结局","") in [
        "fusion_tech_immortal","fusion_biz_vampire_lord","fusion_mech_artist",
        "fusion_beast_athlete","fusion_psychic_officer","fusion_all_master"
    ])

def check_achievements(player, unlocked=None):
    if unlocked is None:
        unlocked = []
    new_ones = []
    unlocked_set = set(unlocked)
    for aid, ach in ACHIEVEMENTS.items():
        if aid in unlocked_set:
            continue
        cond = ach["condition"]
        try:
            if callable(cond) and cond(player):
                new_ones.append(aid)
        except:
            pass
    return new_ones
