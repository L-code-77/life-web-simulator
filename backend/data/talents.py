# ============================================================
# 天赋系统 (60+ talents)
# ============================================================

TALENTS = {

    '先知': {
        'id': 'prophet',
        'rarity': 'SSR',
        'name': '先知',
        'icon': '👁️',
        'desc': '运气+30',
        'effects': {'luck': 30},
        'unlock_condition': '三周目+',
    },

    '千人千面': {
        'id': 'thousand_faces',
        'rarity': 'SSR',
        'name': '千人千面',
        'icon': '🎭',
        'desc': '魅力+8，社交事件收益提升',
        'effects': {'charisma': 8, 'social_bonus': 0.3},
        'unlock_condition': '魅力结局×3次',
    },

    '命运宠儿': {
        'id': 'fortunes_favorite',
        'rarity': 'SSR',
        'name': '命运宠儿',
        'icon': '🌈',
        'desc': '运气+30',
        'effects': {'luck': 30},
        'unlock_condition': '十周目+',
    },

    '完美基因': {
        'id': 'perfect_gene',
        'rarity': 'SSR',
        'name': '完美基因',
        'icon': '🧬',
        'desc': '全属性+15，衰老速度-80%',
        'effects': {'all_stats': 15, 'aging_rate': 0.2},
        'unlock_condition': '活到100岁×3次',
    },

    '时间支配者': {
        'id': 'time_master',
        'rarity': 'SSR',
        'name': '时间支配者',
        'icon': '⏰',
        'desc': '效率极高：每年职业声望+2',
        'effects': {'efficiency': 0.4},
        'unlock_condition': '解锁全部结局',
    },

    '轮回之主': {
        'id': 'reincarnation_master',
        'rarity': 'SSR',
        'name': '轮回之主',
        'icon': '🔄',
        'desc': '往世记忆：开局全属性+10',
        'effects': {'all_stats': 10},
        'unlock_condition': '五周目+',
    },

    '倾城之貌': {
        'id': 'beauty',
        'rarity': 'SR',
        'name': '倾城之貌',
        'icon': '💎',
        'desc': '魅力+25',
        'effects': {'charisma': 25},
    },

    '天才': {
        'id': 'genius',
        'rarity': 'SR',
        'name': '天才',
        'icon': '🧠',
        'desc': '智力+25，求学期间每年额外智力+1',
        'effects': {'intelligence': 25, 'academic_certain': True},
    },

    '奥运体质': {
        'id': 'olympic',
        'rarity': 'SR',
        'name': '奥运体质',
        'icon': '🏃',
        'desc': '体力+25，健康+20',
        'effects': {'stamina': 25, 'health': 20},
    },

    '强运': {
        'id': 'lucky',
        'rarity': 'SR',
        'name': '强运',
        'icon': '🍀',
        'desc': '好运常伴：每两年运气+1',
        'effects': {'luck_mult': 2},
    },

    '豪门继承': {
        'id': 'heir',
        'rarity': 'SR',
        'name': '豪门继承',
        'icon': '👑',
        'desc': '财富+500，每年额外被动收入+3',
        'effects': {'wealth': 500, 'passive_income_bonus': 0.4},
    },

    '钢铁之心': {
        'id': 'iron_heart',
        'rarity': 'SR',
        'name': '钢铁之心',
        'icon': '💪',
        'desc': '意志力+10，低落时快乐与意志力恢复更快',
        'effects': {'willpower': 10, 'happiness_resist': 0.5, 'will_resist': 0.5},
    },

    '人脉王': {
        'id': 'networker',
        'rarity': 'R',
        'name': '人脉王',
        'icon': '🌐',
        'desc': '人脉+20，社交事件收益提升',
        'effects': {'connections': 20, 'social_bonus': 0.15},
    },

    '养生达人': {
        'id': 'health_guru',
        'rarity': 'R',
        'name': '养生达人',
        'icon': '🥗',
        'desc': '健康+10，每年健康+1',
        'effects': {'health': 10, 'health_regen': 1},
    },

    '商业头脑': {
        'id': 'business_mind',
        'rarity': 'R',
        'name': '商业头脑',
        'icon': '💼',
        'desc': '投资收益更容易兑现',
        'effects': {'investment_bonus': 0.3},
    },

    '天生丽质': {
        'id': 'good_looks',
        'rarity': 'R',
        'name': '天生丽质',
        'icon': '💃',
        'desc': '魅力+15',
        'effects': {'charisma': 15},
    },

    '学者': {
        'id': 'scholar',
        'rarity': 'R',
        'name': '学者',
        'icon': '📚',
        'desc': '智力+10，学习类事件智力+2',
        'effects': {'intelligence': 10, 'study_bonus': 2},
    },

    '富二代': {
        'id': 'rich_kid',
        'rarity': 'R',
        'name': '富二代',
        'icon': '👑',
        'desc': '财富+200',
        'effects': {'wealth': 200},
    },

    '理财大师': {
        'id': 'finance_guru',
        'rarity': 'R',
        'name': '理财大师',
        'icon': '📈',
        'desc': '被动收入提升：每年财富+2',
        'effects': {'passive_income_bonus': 0.3},
    },

    '社交蝴蝶': {
        'id': 'social_butterfly2',
        'rarity': 'R',
        'name': '社交蝴蝶',
        'icon': '🦋',
        'desc': '魅力+8，社交事件人脉+3',
        'effects': {'charisma': 8, 'social_bonus': 0.4},
    },

    '社交达人': {
        'id': 'social_butterfly',
        'rarity': 'R',
        'name': '社交达人',
        'icon': '🤝',
        'desc': '人脉+20，社交事件人脉+2',
        'effects': {'connections': 20, 'social_bonus': 0.3},
    },

    '神童': {
        'id': 'prodigy',
        'rarity': 'R',
        'name': '神童',
        'icon': '🧒',
        'desc': '智力+15，18岁前每年额外智力+1、体力+1',
        'effects': {'intelligence': 15, 'childhood_bonus': 0.5},
    },

    '编程高手': {
        'id': 'programmer',
        'rarity': 'R',
        'name': '编程高手',
        'icon': '💻',
        'desc': '智力+10，从事科技工作时每年财富+3',
        'effects': {'intelligence': 10, 'tech_income_bonus': 0.3},
    },

    '自愈体质': {
        'id': 'healer',
        'rarity': 'R',
        'name': '自愈体质',
        'icon': '💚',
        'desc': '健康+10，每年健康+2，疾病更易康复',
        'effects': {'health': 10, 'health_regen': 2, 'heal_mult': 2},
    },

    '艺术天赋': {
        'id': 'artistic',
        'rarity': 'R',
        'name': '艺术天赋',
        'icon': '🎨',
        'desc': '魅力+10，艺术类事件快乐+2',
        'effects': {'charisma': 10, 'art_bonus': 2},
    },

    '语言天才': {
        'id': 'linguist',
        'rarity': 'R',
        'name': '语言天才',
        'icon': '🌍',
        'desc': '智力+10，每年额外智力+1',
        'effects': {'intelligence': 10, 'study_abroad_bonus': 2},
    },

    '语言天赋': {
        'id': 'language_talent',
        'rarity': 'R',
        'name': '语言天赋',
        'icon': '🗣️',
        'desc': '智力+8，交流时人脉+2',
        'effects': {'intelligence': 8, 'communication_bonus': 0.3},
    },

    '谈判专家': {
        'id': 'negotiator',
        'rarity': 'R',
        'name': '谈判专家',
        'icon': '🤝',
        'desc': '谈判能力强：每年职业声望+2',
        'effects': {'salary_bonus': 0.3},
    },

    '运动健将': {
        'id': 'athlete',
        'rarity': 'R',
        'name': '运动健将',
        'icon': '🏋️',
        'desc': '体力+15',
        'effects': {'stamina': 15},
    },

    '运动达人': {
        'id': 'sports_pro',
        'rarity': 'R',
        'name': '运动达人',
        'icon': '⚽',
        'desc': '体力+12，健康+8',
        'effects': {'stamina': 12, 'health': 8},
    },

    '钢铁意志': {
        'id': 'iron_will',
        'rarity': 'R',
        'name': '钢铁意志',
        'icon': '💪',
        'desc': '情绪低落时快乐恢复更快',
        'effects': {'happiness_resist': 0.5},
    },

    '音乐天才': {
        'id': 'music_genius',
        'rarity': 'R',
        'name': '音乐天才',
        'icon': '🎵',
        'desc': '魅力+12，艺术类事件快乐+2',
        'effects': {'charisma': 12, 'art_bonus': 2},
    },

    '音乐细胞': {
        'id': 'musical',
        'rarity': 'R',
        'name': '音乐细胞',
        'icon': '🎵',
        'desc': '魅力+8，艺术类事件快乐+1',
        'effects': {'charisma': 8, 'art_bonus': 1},
    },

    '快乐': {
        'id': 'optimistic',
        'rarity': 'N',
        'name': '快乐',
        'icon': '☀️',
        'desc': '快乐自然恢复+2/年',
        'effects': {'happiness_regen': 2},
    },

    '书虫': {
        'id': 'bookworm',
        'rarity': 'N',
        'name': '书虫',
        'icon': '📖',
        'desc': '智力+5',
        'effects': {'intelligence': 5},
    },

    '人缘好': {
        'id': 'popular',
        'rarity': 'N',
        'name': '人缘好',
        'icon': '🌟',
        'desc': '人脉+10，社交事件人脉+1',
        'effects': {'connections': 10, 'social_bonus': 0.15},
    },

    '会做饭': {
        'id': 'home_cook',
        'rarity': 'N',
        'name': '会做饭',
        'icon': '🍳',
        'desc': '快乐+5，财富+3',
        'effects': {'happiness': 5, 'wealth': 3},
    },

    '体弱多病': {
        'id': 'sickly',
        'rarity': 'N',
        'name': '体弱多病',
        'icon': '💊',
        'desc': '健康-15',
        'effects': {'health': -15},
        'negative': True,
    },

    '养宠物': {
        'id': 'pet_owner',
        'rarity': 'N',
        'name': '养宠物',
        'icon': '🐕',
        'desc': '快乐+2/年，魅力+3',
        'effects': {'happiness_regen': 2, 'charisma': 3},
    },

    '冒险家': {
        'id': 'adventurer',
        'rarity': 'N',
        'name': '冒险家',
        'icon': '🏔️',
        'desc': '冒险与探索带来额外财富',
        'effects': {'adventure_income_bonus': 0.3},
    },

    '冒险精神': {
        'id': 'adventurous',
        'rarity': 'N',
        'name': '冒险精神',
        'icon': '🏔️',
        'desc': '探索与冒险事件中智力+2',
        'effects': {'adventure_mult': 1.5},
    },

    '写作天赋': {
        'id': 'writer',
        'rarity': 'N',
        'name': '写作天赋',
        'icon': '✍️',
        'desc': '智力+5，魅力+5，阅读写作类事件智力+3',
        'effects': {'intelligence': 5, 'charisma': 5, 'culture_bonus': 2},
    },

    '勤劳': {
        'id': 'diligent',
        'rarity': 'N',
        'name': '勤劳',
        'icon': '🐝',
        'desc': '工作收入提升：在职时每年财富+3',
        'effects': {'work_income_bonus': 0.1},
    },

    '厨艺高手': {
        'id': 'chef',
        'rarity': 'N',
        'name': '厨艺高手',
        'icon': '👨‍🍳',
        'desc': '快乐+8，健康+3',
        'effects': {'happiness': 8, 'health': 3},
    },

    '吃货': {
        'id': 'foodie',
        'rarity': 'N',
        'name': '吃货',
        'icon': '🍜',
        'desc': '快乐+5，健康-5',
        'effects': {'happiness': 5, 'health': -5},
    },

    '善于理财': {
        'id': 'saver',
        'rarity': 'N',
        'name': '善于理财',
        'icon': '🐷',
        'desc': '财富+5，每年额外储蓄+3',
        'effects': {'wealth': 5, 'saving_bonus': 0.1},
    },

    '喜欢阅读': {
        'id': 'reader',
        'rarity': 'N',
        'name': '喜欢阅读',
        'icon': '📖',
        'desc': '智力+5，阅读类事件智力+5',
        'effects': {'intelligence': 5, 'reading_bonus': 2},
    },

    '夜猫子': {
        'id': 'night_owl',
        'rarity': 'N',
        'name': '夜猫子',
        'icon': '🐦',
        'desc': '夜里也能投入：每年智力+1',
        'effects': {'night_bonus': 0.2},
    },

    '智力': {
        'id': 'curious',
        'rarity': 'N',
        'name': '智力',
        'icon': '🔍',
        'desc': '探索与冒险事件中智力+2',
        'effects': {'adventure_mult': 2},
    },

    '幸运儿': {
        'id': 'lucky_child',
        'rarity': 'N',
        'name': '幸运儿',
        'icon': '🍀',
        'desc': '运气+5',
        'effects': {'luck': 5},
    },

    '心灵手巧': {
        'id': 'dexterous',
        'rarity': 'N',
        'name': '心灵手巧',
        'icon': '🧵',
        'desc': '智力+3，魅力+3，手工制作类事件智力+2',
        'effects': {'intelligence': 3, 'charisma': 3, 'craft_bonus': 2},
    },

    '手工达人': {
        'id': 'craftsman',
        'rarity': 'N',
        'name': '手工达人',
        'icon': '🔧',
        'desc': '智力+5，魅力+5，手工制作类事件智力+2',
        'effects': {'intelligence': 5, 'charisma': 5, 'craft_bonus': 2},
    },

    '拖延症': {
        'id': 'procrastinator',
        'rarity': 'N',
        'name': '拖延症',
        'icon': '⏳',
        'desc': '做事容易拖延：在职时每年职业声望-1',
        'effects': {'efficiency': -0.15},
        'negative': True,
    },

    '擅长唱歌': {
        'id': 'singer',
        'rarity': 'N',
        'name': '擅长唱歌',
        'icon': '🎤',
        'desc': '魅力+5，表演唱歌类事件快乐+2',
        'effects': {'charisma': 5, 'performance_bonus': 0.3},
    },

    '方向感好': {
        'id': 'good_direction',
        'rarity': 'N',
        'name': '方向感好',
        'icon': '🧭',
        'desc': '探索事件智力+1、运气+1；每年快乐+2',
        'effects': {'explore_bonus': 0.2, 'travel_bonus': 0.15},
    },

    '早起鸟': {
        'id': 'early_bird',
        'rarity': 'N',
        'name': '早起鸟',
        'icon': '🌅',
        'desc': '工作效率高：在职时每年职业声望+1',
        'effects': {'efficiency': 0.1},
    },

    '有车一族': {
        'id': 'car_owner',
        'rarity': 'N',
        'name': '有车一族',
        'icon': '🚗',
        'desc': '魅力+3，在职时每年职业声望+1',
        'effects': {'efficiency': 0.15, 'charisma': 3},
    },

    '理财能手': {
        'id': 'money_manager',
        'rarity': 'N',
        'name': '理财能手',
        'icon': '📊',
        'desc': '被动收入提升：每年财富+1',
        'effects': {'passive_income_bonus': 0.15},
    },

    '节俭': {
        'id': 'frugal',
        'rarity': 'N',
        'name': '节俭',
        'icon': '🐷',
        'desc': '消费更节省：消费类事件财富+5',
        'effects': {'cost_reduction': 0.15},
    },

    '记忆力好': {
        'id': 'good_memory',
        'rarity': 'N',
        'name': '记忆力好',
        'icon': '🧠',
        'desc': '智力+5，学习类事件智力+1',
        'effects': {'intelligence': 5, 'study_bonus': 0.15},
    },

    '路痴': {
        'id': 'direction_challenged',
        'rarity': 'N',
        'name': '路痴',
        'icon': '🧭',
        'desc': '探索时容易迷路：智力-1、运气-1',
        'effects': {'explore_penalty': -0.2},
        'negative': True,
    },

    '运动神经': {
        'id': 'sport_nerves',
        'rarity': 'N',
        'name': '运动神经',
        'icon': '🤸',
        'desc': '体力+5，体育类事件体力+2',
        'effects': {'stamina': 5, 'sport_bonus': 0.25},
    },

}

TALENT_LIST = list(TALENTS.values())

def get_random_talents(count=2, playthrough=0):
    import random
    # Fix 2/3: 始终过滤 unlock_condition
    from game_engine_base import filter_talents_by_playthrough
    filtered = filter_talents_by_playthrough(TALENT_LIST, playthrough)
    pool = [t for t in filtered["available"] if not t.get('negative')]
    locked_ids = {t.get("id","") for t in filtered.get("locked",[])}
    
    # Weight by rarity
    weights = {'SSR': 2, 'SR': 10, 'R': 35, 'N': 53}
    chosen = []
    for _ in range(count):
        available = [t for t in pool if t.get('id') not in {c.get("id") for c in chosen}]
        if not available:
            break
        total_w = sum(weights.get(t.get('rarity', 'N'), 1) for t in available)
        r = random.randint(1, total_w)
        cumulative = 0
        for t in available:
            cumulative += weights.get(t.get('rarity', 'N'), 1)
            if cumulative >= r:
                chosen.append(t)
                break
    return chosen

