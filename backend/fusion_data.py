# ============================================================
# 交融事件模块 - 职业与九大隐藏体系的交互
# ============================================================

FUSION_EVENTS = [
    # ===== 科技 + 修仙 =====
    {
        "id": "fusion_tech_cult_01",
        "title": "算法炼丹——智能辅助修炼",
        "path": "科技",
        "requires_system": "cultivation",
        "min_level": 2, "min_realm": 2,
        "desc": "你将数据分析技术应用到修炼中，用AI优化灵气吸收效率，发现了一套全新的修炼算法。",
        "choices": [
            {"text": "全力融合，开创修炼新范式", "effects": {"智力": 5, "职业声望": 3, "意志力": 5, "系统进度:cultivation": 30}},
            {"text": "稳扎稳打，兼顾工作和修炼", "effects": {"智力": 3, "财富": 15, "系统进度:cultivation": 15}},
            {"text": "专注本职工作，修炼随缘", "effects": {"智力": 3, "职业声望": 3, "财富": 20}},
        ]
    },
    {
        "id": "fusion_tech_cult_02",
        "title": "量子冥想系统",
        "path": "科技",
        "requires_system": "cultivation",
        "min_level": 4, "min_realm": 4,
        "desc": "你开发了一套基于量子计算的冥想辅助系统，可以精确控制灵气的流动轨迹。",
        "choices": [
            {"text": "申请专利并公开发布", "effects": {"智力": 6, "职业声望": 5, "财富": 50, "系统进度:cultivation": 40}},
            {"text": "私密使用，专注个人修炼", "effects": {"智力": 3, "系统进度:cultivation": 60, "意志力": 5}},
            {"text": "卖给大型修炼组织", "effects": {"财富": 100, "职业声望": 2, "系统进度:cultivation": 15}},
        ]
    },
    # ===== 科技 + 机械 =====
    {
        "id": "fusion_tech_mech_01",
        "title": "脑机接口突破",
        "path": "科技",
        "requires_system": "mech",
        "min_level": 3, "min_realm": 2,
        "desc": "你在神经接口技术上取得突破，机械义体与人类神经的兼容性大幅提升。",
        "choices": [
            {"text": "率先在自己身上测试", "effects": {"智力": 8, "机械度": 10, "系统进度:mech": 35, "健康": -5}},
            {"text": "动物实验验证后再推广", "effects": {"智力": 5, "职业声望": 3, "系统进度:mech": 20}},
            {"text": "撰写论文，申报专利", "effects": {"职业声望": 5, "财富": 30, "智力": 3}},
        ]
    },
    {
        "id": "fusion_tech_mech_02",
        "title": "意识上传工程",
        "path": "科技",
        "requires_system": "mech",
        "min_level": 5, "min_realm": 5,
        "desc": "你领导的团队在意识数字化上取得里程碑式进展，人类意识首次完整上传。",
        "choices": [
            {"text": "亲自成为第一个数字意识", "effects": {"智力": 10, "系统进度:mech": 80, "健康": -20, "意志力": 10}},
            {"text": "谨慎推进，逐步完善技术", "effects": {"智力": 6, "职业声望": 5, "系统进度:mech": 40, "财富": 40}},
            {"text": "将技术用于医疗康复领域", "effects": {"职业声望": 8, "道德": 10, "财富": 60, "系统进度:mech": 20}},
        ]
    },
    # ===== 商业 + 血族 =====
    {
        "id": "fusion_biz_vampire_01",
        "title": "午夜商务谈判",
        "path": "商业",
        "requires_system": "vampire",
        "min_level": 2, "min_realm": 2,
        "desc": "你发现某些商业对手其实是血族成员，夜晚的谈判桌上弥漫着微妙的血族气息。",
        "choices": [
            {"text": "利用血族身份建立特殊商业联盟", "effects": {"魅力": 5, "财富": 35, "系统进度:vampire": 25, "道德": -3}},
            {"text": "保持距离，正常商业往来", "effects": {"魅力": 3, "财富": 20, "人脉": 5}},
            {"text": "收集证据，寻找血族弱点", "effects": {"智力": 5, "意志力": 5, "系统进度:vampire": 20}},
        ]
    },
    {
        "id": "fusion_biz_vampire_02",
        "title": "暗夜连锁帝国",
        "path": "商业",
        "requires_system": "vampire",
        "min_level": 4, "min_realm": 4,
        "desc": "你创建了一个覆盖全城的夜间商业网络，血族身份反而成了商业优势。",
        "choices": [
            {"text": "打造血族专属高端品牌", "effects": {"魅力": 6, "财富": 60, "系统进度:vampire": 40, "职业声望": 5}},
            {"text": "作为普通商业帝国运营", "effects": {"财富": 80, "人脉": 8, "职业声望": 3}},
            {"text": "暗中用血族能力操纵市场", "effects": {"财富": 100, "系统进度:vampire": 30, "道德": -10}},
        ]
    },
    # ===== 商业 + 信仰 =====
    {
        "id": "fusion_biz_faith_01",
        "title": "商业布道会",
        "path": "商业",
        "requires_system": "faith",
        "min_level": 3, "min_realm": 2,
        "desc": "你的商业演讲吸引了大批追随者，他们不仅相信你的商业理念，更将你视为精神领袖。",
        "choices": [
            {"text": "将商业帝国转化为信仰组织", "effects": {"魅力": 6, "财富": 40, "系统进度:faith": 35, "职业声望": 4}},
            {"text": "区分商业和信仰，并行发展", "effects": {"魅力": 4, "财富": 25, "系统进度:faith": 20, "人脉": 5}},
            {"text": "专注商业，淡化宗教色彩", "effects": {"财富": 50, "职业声望": 3, "道德": 5}},
        ]
    },
    # ===== 创意 + 艺术 =====
    {
        "id": "fusion_creative_art_01",
        "title": "灵感的货币化",
        "path": "创意",
        "requires_system": "art",
        "min_level": 2, "min_realm": 2,
        "desc": "你的艺术作品在市场上大获成功，但你感受到商业成功对纯粹艺术创作的侵蚀。",
        "choices": [
            {"text": "拥抱商业，让艺术走进大众", "effects": {"魅力": 5, "财富": 35, "系统进度:art": 25, "职业声望": 3}},
            {"text": "坚持纯粹艺术创作", "effects": {"魅力": 8, "系统进度:art": 40, "快乐": 5}},
            {"text": "两条腿走路，商业养艺术", "effects": {"魅力": 4, "财富": 20, "系统进度:art": 20, "快乐": 3}},
        ]
    },
    {
        "id": "fusion_creative_art_02",
        "title": "跨界艺术革命",
        "path": "创意",
        "requires_system": "art",
        "min_level": 5, "min_realm": 5,
        "desc": "你将数字科技与传统艺术结合，创造出一个全新的艺术流派，震动整个艺术界。",
        "choices": [
            {"text": "全球巡回展览推广新流派", "effects": {"魅力": 8, "职业声望": 8, "财富": 60, "系统进度:art": 50}},
            {"text": "开办艺术学院传承理念", "effects": {"魅力": 6, "职业声望": 10, "道德": 8, "系统进度:art": 35}},
            {"text": "申请专利，商业化运营", "effects": {"财富": 100, "职业声望": 5, "智力": 5}},
        ]
    },
    # ===== 创意 + 魔法 =====
    {
        "id": "fusion_creative_magic_01",
        "title": "创意的魔力",
        "path": "创意",
        "requires_system": "magic",
        "min_level": 3, "min_realm": 2,
        "desc": "你发现魔法元素的排列组合本身就像一种艺术创作，创意灵感直接转化为魔法力量。",
        "choices": [
            {"text": "用创意重新诠释魔法体系", "effects": {"魅力": 5, "智力": 5, "系统进度:magic": 35, "快乐": 5}},
            {"text": "创作蕴含魔力的艺术作品", "effects": {"魅力": 6, "财富": 25, "系统进度:magic": 20, "职业声望": 3}},
            {"text": "研究魔法与创意的理论关系", "effects": {"智力": 8, "系统进度:magic": 25, "职业声望": 4}},
        ]
    },
    # ===== 体育 + 兽化 =====
    {
        "id": "fusion_sports_beast_01",
        "title": "野性训练法",
        "path": "体育",
        "requires_system": "beast",
        "min_level": 2, "min_realm": 2,
        "desc": "你将兽化后的野性力量融入常规训练中，创造出一套前所未有的高强度训练方法。",
        "choices": [
            {"text": "全力投入，突破人类极限", "effects": {"体力": 10, "系统进度:beast": 35, "健康": -5, "意志力": 5}},
            {"text": "科学训练，循序渐进", "effects": {"体力": 6, "系统进度:beast": 20, "健康": 3}},
            {"text": "将训练方法商业化", "effects": {"财富": 30, "职业声望": 5, "体力": 3}},
        ]
    },
    {
        "id": "fusion_sports_beast_02",
        "title": "兽化竞技场",
        "path": "体育",
        "requires_system": "beast",
        "min_level": 4, "min_realm": 4,
        "desc": "你参加了一个秘密的地下竞技联盟，这里的选手都是各体系的能力者，比赛没有任何规则限制。",
        "choices": [
            {"text": "全力战斗，称霸竞技场", "effects": {"体力": 12, "系统进度:beast": 50, "职业声望": 6, "健康": -10}},
            {"text": "积累经验，学习对手技巧", "effects": {"体力": 6, "意志力": 6, "系统进度:beast": 30, "智力": 3}},
            {"text": "主办比赛，做幕后操盘手", "effects": {"财富": 60, "人脉": 8, "职业声望": 4}},
        ]
    },
    # ===== 体育 + 通灵 =====
    {
        "id": "fusion_sports_spirit_01",
        "title": "意念训练法",
        "path": "体育",
        "requires_system": "spirit",
        "min_level": 3, "min_realm": 2,
        "desc": "你运用通灵能力感知身体能量的细微流动，创造出一套精神与肉体同步优化的训练体系。",
        "choices": [
            {"text": "将意念训练推广到整个体育界", "effects": {"体力": 6, "意志力": 8, "系统进度:spirit": 30, "职业声望": 5}},
            {"text": "私密训练，保持竞争优势", "effects": {"体力": 8, "系统进度:spirit": 35, "意志力": 5}},
            {"text": "结合科技设备记录训练数据", "effects": {"智力": 5, "体力": 5, "系统进度:spirit": 20, "财富": 20}},
        ]
    },
    # ===== 公务员 + 异能 =====
    {
        "id": "fusion_gov_psychic_01",
        "title": "特殊能力部门",
        "path": "公务员",
        "requires_system": "psychic",
        "min_level": 2, "min_realm": 2,
        "desc": "政府注意到你的特殊能力，邀请你加入一个秘密的超自然事件处理部门。",
        "choices": [
            {"text": "加入特殊部门，为国效力", "effects": {"意志力": 6, "职业声望": 5, "系统进度:psychic": 30, "道德": 5}},
            {"text": "保持独立，以顾问身份合作", "effects": {"意志力": 4, "人脉": 5, "系统进度:psychic": 20, "财富": 15}},
            {"text": "拒绝招揽，隐藏自己的能力", "effects": {"意志力": 5, "快乐": 3, "魅力": 3}},
        ]
    },
    # ===== 公务员 + 通灵 =====
    {
        "id": "fusion_gov_spirit_01",
        "title": "冥界司法官",
        "path": "公务员",
        "requires_system": "spirit",
        "min_level": 4, "min_realm": 4,
        "desc": "你的通灵能力让你能在调解涉及灵异的纠纷时看到真相，成为连接人间与冥界的司法桥梁。",
        "choices": [
            {"text": "建立冥界司法体系", "effects": {"意志力": 8, "职业声望": 8, "系统进度:spirit": 40, "道德": 10}},
            {"text": "低调处理，点到为止", "effects": {"意志力": 5, "系统进度:spirit": 25, "人脉": 5, "快乐": 3}},
            {"text": "撰写回忆录，名利双收", "effects": {"财富": 40, "职业声望": 5, "智力": 5}},
        ]
    },
    {
        "id": "fusion_cult_psychic_01",
        "title": "🧠 意念炼丹术",
        "path": "科技",
        "requires_system": "psychic",
        "min_level": 3,
        "min_realm": 3,
        "desc": "你将念动力与炼丹术结合，用意念控制丹火，炼出了史无前例的超级丹药。",
        "choices": [
            {"text": "全力推广新丹方", "effects": {"智力": 5, "职业声望": 3, "异能值": 10}},
            {"text": "保密配方，只为自己炼制", "effects": {"体力": 5, "健康": 5, "财富": 10}},
            {"text": "上交法师塔换取资源", "effects": {"人脉": 8, "财富": 15, "魅力": 3}}
        ]
    },
    {
        "id": "fusion_beast_faith_01",
        "title": "🕊️ 圣兽信仰",
        "path": "体育",
        "requires_system": "faith",
        "min_level": 2,
        "min_realm": 2,
        "desc": "你在修行中发现兽化之力与神性有奇妙的共鸣，你尝试将两者融合，成为神圣的野兽。",
        "choices": [
            {"text": "开创\"圣兽\"修行流派", "effects": {"体力": 8, "神性": 8, "人脉": 5}},
            {"text": "用神性压制兽性", "effects": {"意志力": 10, "道德": 5, "兽化值": -10}},
            {"text": "让兽性吞噬神性", "effects": {"体力": 5, "兽化值": 10, "魅力": 5}}
        ]
    },
    {
        "id": "fusion_magic_spirit_01",
        "title": "🏳️ 灵魂魔法",
        "path": "创意",
        "requires_system": "spirit",
        "min_level": 3,
        "min_realm": 3,
        "desc": "你在研究通灵术时意外发现，灵魂力与魔力是同源的。你可以用灵魂之力施展魔法，也可以用魔力沟通灵界。",
        "choices": [
            {"text": "创造\"灵魂魔法\"新体系", "effects": {"智力": 8, "灵能值": 10, "魔力值": 10}},
            {"text": "将发现报告给法师塔", "effects": {"人脉": 8, "财富": 10, "快乐": 3}},
            {"text": "默默研究，完善理论", "effects": {"智力": 5, "意志力": 5, "魔力值": 5}}
        ]
    },
    {
        "id": "fusion_mech_vampire_01",
        "title": "🩺 机械血脉",
        "path": "科技",
        "requires_system": "vampire",
        "min_level": 3,
        "min_realm": 3,
        "desc": "你在义体改造中发现了一种方法——将血族的恢复能力与机械义体结合，制造出了可自我修复的生化装甲。",
        "choices": [
            {"text": "将技术商业化", "effects": {"财富": 25, "职业声望": 5, "道德": -3}},
            {"text": "仅为自己装备", "effects": {"体力": 10, "机械度": 10, "血渴值": 5}},
            {"text": "公开技术帮助同族", "effects": {"人脉": 8, "道德": 8, "血渴值": -5}}
        ]
    },
    {
        "id": "fusion_art_mech_01",
        "title": "🎨 数字艺术革命",
        "path": "创意",
        "requires_system": "mech",
        "min_level": 2,
        "min_realm": 2,
        "desc": "你将脑机接口与艺术创作结合，可以直接用思维控制数字绘画工具，创作速度提升了数十倍。",
        "choices": [
            {"text": "举办数字艺术展", "effects": {"职业声望": 8, "财富": 10, "魅力": 5}},
            {"text": "开发艺术创作软件", "effects": {"智力": 8, "财富": 15, "机械度": 5}},
            {"text": "用新技术创作世纪作品", "effects": {"智力": 5, "快乐": 8, "职业声望": 10}}
        ]
    }

]




def get_eligible_fusion_events(player, career_path=None, main_sys=None):
    """获取符合玩家条件的交融事件"""
    if career_path is None:
        career_path = player.get("\u5f53\u524d\u804c\u4e1a\u8def\u5f84", "")
    if main_sys is None:
        main_sys = player.get("main_system")
    if not career_path or not main_sys:
        return []
    career_lv = player.get(career_path + "等级", 0)
    sys_data = player.get("hidden_systems", {}).get(main_sys, {})
    realm = sys_data.get("realm", 0)
    eligible = []
    for e in FUSION_EVENTS:
        if e["path"] != career_path:
            continue
        if e.get("requires_system") != main_sys:
            continue
        if career_lv < e.get("min_level", 0):
            continue
        if realm < e.get("min_realm", 0):
            continue
        eligible.append(e)
    return eligible


def apply_fusion_bonus(player):
    """年度交融增益：职业等级加速修炼"""
    career_path = player.get("当前职业路径", "")
    main_sys = player.get("main_system")
    if not career_path or not main_sys:
        return
    career_lv = player.get(career_path + "等级", 0)
    if career_lv < 1:
        return
    sys_data = player.get("hidden_systems", {}).get(main_sys, {})
    if not sys_data:
        return
    # 职业等级加成：Lv2→+4/年, Lv3→+6/年, ..., Lv6→+12/年
    bonus = career_lv * 2
    sys_data["progress"] = sys_data.get("progress", 0) + bonus
    player["hidden_systems"][main_sys] = sys_data


def get_fusion_income_mult(player):
    """体系境界加成职业收入"""
    main_sys = player.get("main_system")
    if not main_sys:
        return 1.0
    sys_data = player.get("hidden_systems", {}).get(main_sys, {})
    realm = sys_data.get("realm", 0)
    if realm < 2:
        return 1.0
    # realm2→1.1x, realm3→1.15x, ..., realm9→1.45x
    return 1.0 + realm * 0.05


def check_fusion_ending(player):
    """检查玩家是否达成交融结局"""
    career_path = player.get("当前职业路径", "")
    career_lv = player.get(career_path + "等级", 0) if career_path else 0
    main_sys = player.get("main_system")
    sys_data = player.get("hidden_systems", {}).get(main_sys, {}) if main_sys else {}
    realm = sys_data.get("realm", 0)

    # 科技修仙者：科技Lv≥5 + cultivation realm≥8
    if career_path == "科技" and career_lv >= 3 and main_sys == "cultivation" and realm >= 5:
        return "fusion_tech_immortal"
    # 暗夜商业帝国：商业Lv≥5 + vampire realm≥7
    if career_path == "商业" and career_lv >= 3 and main_sys == "vampire" and realm >= 5:
        return "fusion_biz_vampire_lord"
    # 机械美学家：创意Lv≥5 + mech realm≥7
    if career_path == "创意" and career_lv >= 3 and main_sys == "mech" and realm >= 5:
        return "fusion_mech_artist"
    # 超越极限：体育Lv≥5 + beast realm≥7
    if career_path == "体育" and career_lv >= 3 and main_sys == "beast" and realm >= 5:
        return "fusion_beast_athlete"
    # 灵能特工：公务员Lv≥4 + psychic realm≥6
    if career_path == "公务员" and career_lv >= 3 and main_sys == "psychic" and realm >= 5:
        return "fusion_psychic_officer"
    # 万法归一：任意职业Lv≥4 + 任意3个体系realm≥5
    all_systems = player.get("hidden_systems", {})
    sys_at_5 = sum(1 for s in all_systems.values() if s.get("realm", 0) >= 5)
    if career_lv >= 4 and sys_at_5 >= 3:
        return "fusion_all_master"
    return None


FUSION_ENDINGS = {
    "fusion_tech_immortal": {
        "id": "fusion_tech_immortal",
        "name": "科技修仙者",
        "icon": "💻",
        "desc": "你用量子计算机推演天道，用AI优化灵气循环。代码与符箓在你手中合为一体，你开创了修炼的全新范式——数字飞升。",
        "score": 200
    },
    "fusion_biz_vampire_lord": {
        "id": "fusion_biz_vampire_lord",
        "name": "暗夜商业帝国",
        "icon": "🦇",
        "desc": "白天你是商界巨子，夜晚你是血族之王。你用商业手段扩张血族势力，用血族能力巩固商业帝国，两个世界在你脚下臣服。",
        "score": 200
    },
    "fusion_mech_artist": {
        "id": "fusion_mech_artist",
        "name": "机械美学家",
        "icon": "🎭",
        "desc": "冰冷的机械与炽热的艺术在你手中交融。你的每一件作品都是机械与美学的完美结合，重新定义了人类对艺术的认知。",
        "score": 180
    },
    "fusion_beast_athlete": {
        "id": "fusion_beast_athlete",
        "name": "超越极限",
        "icon": "🏅",
        "desc": "你打破了所有人类运动记录，因为——你早已不是纯粹的人类。野兽的力量与人类的意志在你身上完美共存，你是进化的先锋。",
        "score": 180
    },
    "fusion_psychic_officer": {
        "id": "fusion_psychic_officer",
        "name": "灵能特工",
        "icon": "🔍",
        "desc": "政府最高机密档案中记载着你的代号。你用超能力破获了常人无法想象的案件，维护着普通人永远不知道的暗处和平。",
        "score": 160
    },
    "fusion_all_master": {
        "id": "fusion_all_master",
        "name": "万法归一",
        "icon": "☯️",
        "desc": "你走过了所有道路，最终发现万法同源。职业与修炼、科技与玄学、世俗与超凡——这一切都只是通向终极真理的不同路径。",
        "score": 250
    },
}
