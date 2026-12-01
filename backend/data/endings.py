import logging

logger = logging.getLogger(__name__)

# ============================================================
# 结局系统
# ============================================================

ENDINGS = {
    'life_winner': {
        'id': 'life_winner',
        'name': '人生赢家',
        'icon': '🌟',
        'desc': '事业有成，家庭幸福，人生圆满。',
        'condition': lambda p: p["体力"] >= 50 and p["智力"] >= 50 and p["魅力"] >= 50 and p["快乐"] >= 70 and p.get("有配偶", False) and p["健康"] >= 50,
        'score': 100,
        'category': 'general'
    },
    'literary_giant': {
        'id': 'literary_giant',
        'name': '一代文豪',
        'icon': '📖',
        'desc': '你的著作流传后世，影响了无数人。',
        'condition': lambda p: p["智力"] >= 80 and p["魅力"] >= 50,
        'score': 90,
        'category': 'general'
    },
    'business_elite': {
        'id': 'business_elite',
        'name': '商界精英',
        'icon': '🏆',
        'desc': '白手起家，打造了一个商业帝国。',
        'condition': lambda p: p["财富"] >= 120 and ((p.get("当前职业路径", "") in ["商业", "创业"] and p.get("最高职业等级", 0) >= 3) or p.get("创业次数", 0) >= 2),
        'score': 250,
        'category': 'business',
        'tier': 'career'
    },
    'civil_servant': {
        'id': 'civil_servant',
        'name': '人民公仆',
        'icon': '🏛️',
        'desc': '从基层科员一路走到部级岗位，你把一生献给了公共事务，也在制度与民生之间留下了自己的印记。',
        'condition': lambda p: p.get("当前职业路径") == "公务员" and p.get("最高职业等级", 0) >= 5,
        'score': 180,
        'category': 'government',
        'tier': 'career'
    },
    'artistic_life': {
        'id': 'artistic_life',
        'name': '艺术人生',
        'icon': '🎨',
        'desc': '用一生追求美，创造了不朽的艺术作品。',
        'condition': lambda p: p["魅力"] >= 70 and p["快乐"] >= 70 and (p.get("当前职业路径", "") in ["创意"] or p.get("main_system", "") in ["art"]),
        'score': 85,
        'category': 'general'
    },
    'healthy_longevity': {
        'id': 'healthy_longevity',
        'name': '健康长寿',
        'icon': '🏋️',
        'desc': '活到了90岁以上，身体依然硬朗。',
        'condition': lambda p: p["年龄"] >= 90 and p["健康"] >= 50,
        'score': 80,
        'category': 'general'
    },
    'die_young': {
        'id': 'die_young',
        'name': '英年早逝',
        'icon': '💔',
        'desc': '生命太短暂，还没来得及绽放就凋零了。',
        'condition': lambda p: p["年龄"] < 40,
        'score': 20,
        'category': 'general'
    },
    'ordinary_life': {
        'id': 'ordinary_life',
        'name': '平凡一生',
        'icon': '😞',
        'desc': '平平淡淡，简简单单地过完了一生。',
        'condition': lambda p: p["体力"] < 40 and p["智力"] < 40 and p["魅力"] < 40 and p["财富"] < 100,
        'score': 30,
        'category': 'general'
    },
    'fulfilled_life': {
        'id': 'fulfilled_life',
        'name': '人生圆满',
        'icon': '👑',
        'desc': '有爱人、有孩子、有事业、有健康，此生无憾。',
        'condition': lambda p: p.get("有配偶", False) and p.get("有孩子", False) and p["财富"] >= 100 and p["年龄"] >= 70,
        'score': 110,
        'category': 'general'
    },
    'dramatic_life': {
        'id': 'dramatic_life',
        'name': '跌宕人生',
        'icon': '🎭',
        'desc': '大起大落，精彩纷呈的一生。',
        'condition': lambda p: p.get("财富波动", 0) >= 500,
        'score': 70,
        'category': 'general'
    },
    'all_rounder': {
        'id': 'all_rounder',
        'name': '全能选手',
        'icon': '🏅',
        'desc': '各个方面都很出色，真正的人生赢家。',
        'condition': lambda p: p["体力"] >= 70 and p["智力"] >= 70 and p["魅力"] >= 70 and p["财富"] >= 100 and p["快乐"] >= 70 and p["健康"] >= 70,
        'score': 150,
        'category': 'general'
    },
    'lonely_end': {
        'id': 'lonely_end',
        'name': '孤独终老',
        'icon': '💀',
        'desc': '一个人走完了这一生。',
        'condition': lambda p: not p.get("有配偶", True) and not p.get("有孩子", True) and p["魅力"] < 30,
        'score': 20,
        'category': 'general'
    },
    'saint': {
        'id': 'saint',
        'name': '圣人',
        'icon': '😇',
        'desc': '一生行善，被世人铭记。',
        'condition': lambda p: p.get("道德", 0) >= 50,
        'score': 90,
        'category': 'general'
    },
    'villain': {
        'id': 'villain',
        'name': '恶贯满盈',
        'icon': '👿',
        'desc': '为了成功不择手段，留下了争议的一生。',
        'condition': lambda p: p.get("道德", 0) <= -20,
        'score': 50,
        'category': 'general'
    },
    'scientific_pioneer': {
        'id': 'scientific_pioneer',
        'name': '科学先驱',
        'icon': '🔬',
        'desc': '你的科学发现改变了世界。',
        'condition': lambda p: p.get("智力", 0) >= 85 and p.get("学历", 0) >= 3,
        'score': 95,
        'category': 'general'
    },
    'academic_elite': {
        'id': 'academic_elite',
        'name': '学术精英',
        'icon': '🎓',
        'desc': '你在学术领域取得了卓越成就，论文被广泛引用，成为学界翘楚。',
        'condition': lambda p: p.get("\u667a\u529b", 0) >= 95 and p.get("\u5b66\u5386", 0) >= 3 and p.get("\u5f53\u524d\u804c\u4e1a\u8def\u5f84", "") in ["\u79d1\u6280", "\u5b66\u672f"],
        'score': 180,
        'category': 'general'
    },
    'century_life': {
        'id': 'century_life',
        'name': '百岁老人',
        'icon': '🎂',
        'desc': '活了一个世纪，见证了时代的变迁。',
        'condition': lambda p: p["年龄"] >= 100,
        'score': 80,
        'category': 'general'
    },
    'feisheng': {
        'id': 'feisheng',
        'name': '飞升仙界',
        'icon': '🌈',
        'desc': '修炼圆满，破碎虚空，飞升仙界，与天地同寿。',
        'condition': lambda p: p.get("hidden_systems",{}).get("cultivation",{}).get("realm",0) >= 8,
        'score': 500,
        'category': 'cultivation'
    },
    'zouhuorumo': {
        'id': 'zouhuorumo',
        'name': '走火入魔',
        'icon': '☠️',
        'desc': '修炼出了岔子，被心魔吞噬，灰飞烟灭。',
        'condition': lambda p: p.get("hidden_systems", {}).get("cultivation", {}).get("realm", 0) >= 1 and p.get("健康", 0) <= 0,
        'score': 60,
        'category': 'cultivation'
    },
    'vampire_lord': {
        'id': 'vampire_lord',
        'name': '血族亲王',
        'icon': '👑',
        'desc': '统一血族，成为至高无上的血族亲王。',
        'condition': lambda p: p.get("hidden_systems", {}).get("vampire", {}).get("realm", 0) >= 8,
        'score': 400,
        'category': 'vampire'
    },
    'beast_king': {
        'id': 'beast_king',
        'name': '万兽之主',
        'icon': '🐺',
        'desc': '兽化终极，统御万兽，成为远古兽神。',
        'condition': lambda p: p.get("hidden_systems",{}).get("beast",{}).get("realm",0) >= 8,
        'score': 400,
        'category': 'beast'
    },
    'god_king': {
        'id': 'god_king',
        'name': '神王降临',
        'icon': '☀️',
        'desc': '信徒遍布世界，飞升神国，成为真神。',
        'condition': lambda p: p.get("hidden_systems",{}).get("faith",{}).get("realm",0) >= 8,
        'score': 450,
        'category': 'faith'
    },

    
    # === 职业专属结局 ===
    'tech_guru': {
        'id': 'tech_guru', 'name': '技术大神', 'icon': '💻',
        'desc': '你在科技领域达到了顶峯，成为了行业内公认的技术大神。',
        'condition': lambda p: p.get("当前职业路径", "") == "科技" and p.get("最高职业等级", 0) >= 4 and p.get("智力", 0) >= 80,
        'score': 220,
        'category': 'tech', 'tier': 'career'
    },
    'creative_genius': {
        'id': 'creative_genius', 'name': '创意天才', 'icon': '🎨',
        'desc': '你的创意改变了行业的面貌，成为了一代设计宗师。',
        'condition': lambda p: p.get("当前职业路径", "") == "创意" and p.get("最高职业等级", 0) >= 3 and p.get("魅力", 0) >= 75,
        'score': 220,
        'category': 'creative', 'tier': 'career'
    },
# === 体系专属结局 ===
    'mech_god': {
        'id': 'mech_god',
        'name': '机械飞升',
        'icon': '🤖',
        'desc': '抛弃肉体，意识上传，成为永恒的数字生命。',
        'condition': lambda p: p.get("hidden_systems",{}).get("mech",{}).get("realm",0) >= 8,
        'score': 450,
        'category': 'mech'
    },
    'spirit_judge': {
        'id': 'spirit_judge',
        'name': '冥界主宰',
        'icon': '👻',
        'desc': '掌控冥界法则，成为轮回的主宰者。',
        'condition': lambda p: p.get("hidden_systems",{}).get("spirit",{}).get("realm",0) >= 8,
        'score': 420,
        'category': 'spirit'
    },
    'art_legend': {
        'id': 'art_legend',
        'name': '艺术之神',
        'icon': '🎨',
        'desc': '你的艺术作品超越了时间的界限，成为了永恒的美。',
        'condition': lambda p: p.get("hidden_systems",{}).get("art",{}).get("realm",0) >= 8,
        'score': 400,
        'category': 'art'
    },
    'magic_god': {
        'id': 'magic_god',
        'name': '魔法之神',
        'icon': '🧙',
        'desc': '掌握了魔法的终极奥秘，成为了传说中的魔法之神。',
        'condition': lambda p: p.get("hidden_systems",{}).get("magic",{}).get("realm",0) >= 8,
        'score': 450,
        'category': 'magic'
    },
    'psychic_overlord': {
        'id': 'psychic_overlord',
        'name': '规则改写者',
        'icon': '🧬',
        'desc': '你的念力强大到可以改写物理法则，成为了新世界的神。',
        'condition': lambda p: p.get("hidden_systems",{}).get("psychic",{}).get("realm",0) >= 8,
        'score': 430,
        'category': 'psychic'
    },

    # === 人生境遇结局 ===
    
    # === 低阶体系专属结局（realm 3-5） ===
    'cultivation_apprentice': {
        'id': 'cultivation_apprentice', 'name': '修道者', 'icon': '☯️',
        'desc': '你踏上了修仙之路，虽未飞升，也已超脱凡俗。',
        'condition': lambda p: p.get("hidden_systems", {}).get("cultivation", {}).get("realm", 0) >= 3,
        'score': 120,
        'category': 'cultivation', 'tier': 'system'
    },
    'vampire_noble': {
        'id': 'vampire_noble', 'name': '血族贵族', 'icon': '🧛',
        'desc': '你在血族中获得了地位，成为了永夜中的贵族。',
        'condition': lambda p: p.get("hidden_systems", {}).get("vampire", {}).get("realm", 0) >= 3,
        'score': 120,
        'category': 'vampire', 'tier': 'system'
    },
    'beast_warrior': {
        'id': 'beast_warrior', 'name': '兽血战士', 'icon': '🐺',
        'desc': '你体内的兽血已经觉醒，拥有了超越常人的力量。',
        'condition': lambda p: p.get("hidden_systems", {}).get("beast", {}).get("realm", 0) >= 3,
        'score': 120,
        'category': 'beast', 'tier': 'system'
    },
    'mech_pilot': {
        'id': 'mech_pilot', 'name': '机械改造者', 'icon': '🤖',
        'desc': '你的身体经过了机械改造，已超越了人类极限。',
        'condition': lambda p: p.get("hidden_systems", {}).get("mech", {}).get("realm", 0) >= 3,
        'score': 120,
        'category': 'mech', 'tier': 'system'
    },
    'spirit_medium': {
        'id': 'spirit_medium', 'name': '灵界使者', 'icon': '👻',
        'desc': '你掌握了通灵之力，成为了生与死之间的桥梁。',
        'condition': lambda p: p.get("hidden_systems", {}).get("spirit", {}).get("realm", 0) >= 3,
        'score': 120,
        'category': 'spirit', 'tier': 'system'
    },
    'art_master': {
        'id': 'art_master', 'name': '艺术大师', 'icon': '🎨',
        'desc': '你的艺术造诣达到了常人难以企及的高度。',
        'condition': lambda p: p.get("hidden_systems", {}).get("art", {}).get("realm", 0) >= 3,
        'score': 120,
        'category': 'art', 'tier': 'system'
    },
    'magic_wizard': {
        'id': 'magic_wizard', 'name': '魔法师', 'icon': '🧙',
        'desc': '你掌握了魔法的奥秘，成为了真正的魔法师。',
        'condition': lambda p: p.get("hidden_systems", {}).get("magic", {}).get("realm", 0) >= 3,
        'score': 120,
        'category': 'magic', 'tier': 'system'
    },
    'psychic_adept': {
        'id': 'psychic_adept', 'name': '超能力者', 'icon': '🧠',
        'desc': '你的异能已经觉醒，拥有了超凡的精神力量。',
        'condition': lambda p: p.get("hidden_systems", {}).get("psychic", {}).get("realm", 0) >= 3,
        'score': 120,
        'category': 'psychic', 'tier': 'system'
    },
    'faith_follower': {
        'id': 'faith_follower', 'name': '虔诚信徒', 'icon': '✝️',
        'desc': '你的信仰坚定，已经感受到了神恩的降临。',
        'condition': lambda p: p.get("hidden_systems", {}).get("faith", {}).get("realm", 0) >= 3,
        'score': 120,
        'category': 'faith', 'tier': 'system'
    },
'rags_to_riches': {
        'id': 'rags_to_riches',
        'name': '逆袭人生',
        'icon': '🚀',
        'desc': '从一贫如洗到家财万贯，你的逆袭故事激励了无数人。',
        'condition': lambda p: p.get("财富", 0) >= 500 and p.get("累计财富波动", 0) >= 800 and p.get("最高职业等级", 0) >= 2,
        'score': 250,
        'category': 'general'
    },
    'fallen_aristocrat': {
        'id': 'fallen_aristocrat',
        'name': '家道中落',
        'icon': '📉',
        'desc': '曾经风光无限，晚年却散尽家财，只剩一身名声。',
        'condition': lambda p: p.get("财富", 0) <= 10 and p.get("职业声望", 0) >= 60,
        'score': 25,
        'category': 'general'
    },
    'big_family': {
        'id': 'big_family',
        'name': '天伦之乐',
        'icon': '👨‍👩‍👧‍👦',
        'desc': '子女绕膝，伴侣相伴，晚年安宁，此生无憾。',
        'condition': lambda p: p.get("孩子数量", 0) >= 1 and p.get("有配偶", False) and p.get("年龄", 0) >= 60 and p.get("快乐", 0) >= 70,
        'score': 85,
        'category': 'general'
    },
    'forever_alone': {
        'id': 'forever_alone',
        'name': '孤寡一生',
        'icon': '🥀',
        'desc': '一生独行，无人陪伴。',
        'condition': lambda p: not p.get("有配偶", False) and not p.get("有孩子", False) and p.get("年龄", 0) >= 60,
        'score': 15,
        'category': 'general'
    },
    'wanderer': {
        'id': 'wanderer',
        'name': '四海为家',
        'icon': '🌍',
        'desc': '一生漂泊，走遍了世界各个角落。',
        'condition': lambda p: p.get("旅行次数", 0) >= 10,
        'score': 75,
        'category': 'general'
    },
    'criminal_lord': {
        'id': 'criminal_lord',
        'name': '地下皇帝',
        'icon': '💀',
        'desc': '游走于灰色地带，建立了自己的地下帝国。',
        'condition': lambda p: p.get("道德", 0) <= -20 and p.get("财富", 0) >= 100,
        'score': 60,
        'category': 'general'
    },
    'philanthropist': {
        'id': 'philanthropist',
        'name': '大慈善家',
        'icon': '🤲',
        'desc': '一生行善，捐出了巨额财富回报社会。',
        'condition': lambda p: p.get("道德", 0) >= 50 and p.get("财富", 0) >= 100,
        'score': 110,
        'category': 'general'
    },
    'recluse': {
        'id': 'recluse',
        'name': '隐士高人',
        'icon': '🏔️',
        'desc': '远离尘世，隐居山林，找到了内心的平静。',
        'condition': lambda p: p.get("快乐", 0) >= 70 and p.get("人脉", 0) <= 20,
        'score': 70,
        'category': 'general'
    },
    'gambler': {
        'id': 'gambler',
        'name': '赌徒人生',
        'icon': '🎲',
        'desc': '一生都在赌博，大起大落，精彩刺激。',
        'condition': lambda p: abs(p.get("累计财富波动", 0)) >= 3000,
        'score': 55,
        'category': 'general'
    },
    'eternal_student': {
        'id': 'eternal_student',
        'name': '终身学习者',
        'icon': '📚',
        'desc': '活到老学到老，知识是你一生的追求。',
        'condition': lambda p: p.get("学历", 0) >= 5,
        'score': 80,
        'category': 'general'
    },
    "tech_mogul": {"id": "tech_mogul", "name": "科技巨头", "icon": "💻", "desc": "从一行行代码开始，最终站上了科技行业的顶峰。你的产品改变了数百万人的生活方式。", "condition": lambda p: p.get("当前职业路径")=="科技" and p.get("最高职业等级",0)>=6 and p.get("财富",0)>=50, "score": 95, "category": "tech", "tier": "career"},
    "creative_master": {"id": "creative_master", "name": "创意大师", "icon": "🎨", "desc": "你的创意改变了行业的美学标准，作品成为教科书级别的经典。", "condition": lambda p: p.get("当前职业路径")=="创意" and p.get("最高职业等级",0)>=5 and p.get("职业声望",0)>=20, "score": 85, "category": "creative", "tier": "career"},
    "sports_legend": {"id": "sports_legend", "name": "体育传奇", "icon": "🏆", "desc": "汗水与荣耀交织的职业生涯，你成为了一个时代的体育符号。", "condition": lambda p: p.get("当前职业路径")=="体育" and p.get("最高职业等级",0)>=5 and p.get("体力",0)>=120, "score": 90, "category": "sports", "tier": "career"},
    "biz_empire": {"id": "biz_empire", "name": "商业帝国", "icon": "🚀", "desc": "白手起家，用智慧和胆识建立了一个横跨多个领域的商业帝国。", "condition": lambda p: p.get("当前职业路径")=="创业" and p.get("最高职业等级",0)>=5 and p.get("财富",0)>=100, "score": 100, "category": "business", "tier": "career"},
    "slash_youth": {"id": "slash_youth", "name": "斜杠青年", "icon": "🎭", "desc": "多重身份，多样人生。你没有选择一条固定的路，而是活出了无限可能。", "condition": lambda p: (p.get("兼职中",False) or p.get("当前职业路径","")=="") and p.get("最高职业等级",0)<=1 and not p.get("main_system"), "score": 15, "category": "general"},
}


def determine_ending(player_data):
    # 主动选择飞升/登神的玩家直接进入对应终极结局，不再参与随机池。
    _asc = player_data.get("ascension_chosen")
    if _asc and _asc in ENDINGS:
        return ENDINGS[_asc]
    # 交融结局优先：高境+高职业的玩家可能已经接受交融事件，
    # 或在年度结算时累积了待结算标记。拒绝过交融事件的玩家不参与该分支。
    fusion_id = player_data.get("fusion_ending_chosen")
    if not fusion_id and not player_data.get("fusion_ending_declined", False):
        fusion_id = player_data.get("pending_fusion_ending")
    if fusion_id:
        from fusion_data import FUSION_ENDINGS
        fusion_ending = FUSION_ENDINGS.get(fusion_id)
        if fusion_ending:
            return dict(fusion_ending, category="fusion", tier="fusion")

    endings_met = []
    for eid, ending in ENDINGS.items():
        try:
            if ending["condition"](player_data):
                endings_met.append(ending)
        except Exception:
            logger.debug("结局条件求值失败: %s", eid, exc_info=True)
    if not endings_met:
        return ENDINGS["ordinary_life"]
    import random
    # Tiered priority: system endings > career endings > general endings
    main_sys = player_data.get("main_system")
    career_path = player_data.get("当前职业路径", "")
    system_ids = ["feisheng","zouhuorumo","vampire_lord","beast_king","mech_god","spirit_judge","art_legend","magic_god","psychic_overlord","god_king",
                    "cultivation_apprentice","vampire_noble","beast_warrior","mech_pilot","spirit_medium","art_master","magic_wizard","psychic_adept","faith_follower"]
    career_ids = ["business_elite","biz_empire","tech_guru","tech_mogul","creative_master","creative_genius","sports_legend","civil_servant","rags_to_riches","academic_elite"]
    system_endings = []
    career_endings = []
    general_endings = []
    for e in endings_met:
        eid = e.get("id","")
        if eid in system_ids and main_sys:
            system_endings.append(e)
        elif eid in career_ids and career_path:
            career_endings.append(e)
        else:
            general_endings.append(e)
    # 同一体系/同一职业若有多个条件同时成立，只保留分数最高的那一个。
    # 否则满境界玩家可能被随机抽回低阶结局（如血祖抽成血族骑士）。
    if system_endings:
        _best = max(e.get("score", 0) for e in system_endings)
        system_endings = [e for e in system_endings if e.get("score", 0) == _best]
    if career_endings:
        _best = max(e.get("score", 0) for e in career_endings)
        career_endings = [e for e in career_endings if e.get("score", 0) == _best]
    # System + Career = same tier 1; General = tier 2
    tier1 = system_endings + career_endings
    tier2 = general_endings
    # 体系/职业玩家排除消极通用结局
    if main_sys or career_path:
        realm = player_data.get('hidden_systems', {}).get(main_sys, {}).get('realm', 0) if main_sys else 0
        exclude = ['ordinary_life','lonely_end','forever_alone','die_young','fallen_aristocrat']
        if main_sys or realm >= 3:
            tier2 = [e for e in tier2 if e.get('id','') not in exclude]
    if (main_sys or career_path) and tier1:
        # 20%概率使用通用结局池，增加结局多样性
        if tier2 and random.random() < 0.20:
            pool = tier2
        else:
            pool = tier1
    else:
        pool = tier2
    if not pool:
        # A system/career player may have all matched general endings filtered
        # out by the negative-ending rule above. Fall back instead of leaving
        # an empty pool for random.choices().
        pool = tier1 or tier2 or [ENDINGS["ordinary_life"]]
    pool.sort(key=lambda e: e.get("score", 0), reverse=True)
    top3 = pool[:3]
    weights = [max(1, e.get("score", 1)) for e in top3]
    return random.choices(top3, weights=weights, k=1)[0]


def calculate_score(player_data, ending):
    base = ending.get("score", 100)
    bonus = 0
    bonus += max(0, player_data.get("体力", 50) - 50) // 10
    bonus += max(0, player_data.get("智力", 50) - 50) // 10
    bonus += max(0, player_data.get("魅力", 50) - 50) // 10
    bonus += max(0, player_data.get("财富", 50)) // 100
    bonus += max(0, player_data.get("快乐", 50) - 50) // 10
    bonus += max(0, player_data.get("健康", 50) - 50) // 10
    bonus += max(0, player_data.get("年龄", 0) - 50) // 5
    # Hidden system bonus
    main = player_data.get('main_system')
    if main:
        realm = player_data.get('hidden_systems', {}).get(main, {}).get('realm', 0)
        bonus += realm * 20
    if player_data.get("有孩子", False): bonus += 10
    if player_data.get("有配偶", False): bonus += 10
    return base + bonus
