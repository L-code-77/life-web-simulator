import logging

logger = logging.getLogger(__name__)

TITLES = {
    # === 1. 成长称号 ===
    "newborn": {"id": "newborn", "name": "初来乍到", "icon": "👶", "category": "成长",
                "desc": "完成第一次人生", "condition": lambda p, _g: len(p.get("选择记录", [])) > 0,
                "effect": {"纪念": True}},
    "scholar": {"id": "scholar", "name": "小小学童", "icon": "🧒", "category": "成长",
                "desc": "7岁入学", "condition": lambda p, _g: p.get("年龄", 0) >= 7,
                "effect": {"智力": 3}},
    "teen": {"id": "teen", "name": "青春少年", "icon": "🔥", "category": "成长",
             "desc": "13岁", "condition": lambda p, _g: p.get("年龄", 0) >= 13,
             "effect": {"体力": 5}},
    "adult": {"id": "adult", "name": "成年礼", "icon": "🎓", "category": "成长",
              "desc": "18岁", "condition": lambda p, _g: p.get("年龄", 0) >= 18,
              "effect": {"体力": 2, "智力": 2, "魅力": 2}},
    "social_new": {"id": "social_new", "name": "社会新人", "icon": "💼", "category": "成长",
                   "desc": "第一份工作", "condition": lambda p, _g: p.get("当前职业", "") != "",
                   "effect": {"财富": 20}},
    "homeowner": {"id": "homeowner", "name": "有房一族", "icon": "🏠", "category": "成长",
                  "desc": "拥有房产", "condition": lambda p, _g: p.get("累计财富波动", 0) > 500,
                  "effect": {"快乐": 5}},
    "parent": {"id": "parent", "name": "为人父母", "icon": "👨‍👩‍👧", "category": "成长",
               "desc": "生儿育女", "condition": lambda p, _g: p.get("有孩子", False),
               "effect": {"快乐": 10}},
    "midlife": {"id": "midlife", "name": "知天命", "icon": "🧘", "category": "成长",
                "desc": "50岁", "condition": lambda p, _g: p.get("年龄", 0) >= 50,
                "effect": {"智力": 5}},
    "elder": {"id": "elder", "name": "古稀之年", "icon": "🍂", "category": "成长",
              "desc": "70岁", "condition": lambda p, _g: p.get("年龄", 0) >= 70,
              "effect": {"健康": 5}},
    "century": {"id": "century", "name": "世纪老人", "icon": "💯", "category": "成长",
                "desc": "100岁", "condition": lambda p, _g: p.get("年龄", 0) >= 100,
                "effect": {"全属性": 3}},
    "elderly_fitness": {"id": "elderly_fitness", "name": "老当益壮", "icon": "🏋️", "category": "成长",
                       "desc": "70岁体力依然80+", "condition": lambda p, _g: p.get("年龄", 0) >= 70 and p.get("体力", 0) >= 80,
                       "effect": {"体力": 10}},

    # === 2. 人生称号 ===
    "heroic": {"id": "heroic", "name": "见义勇为", "icon": "🦸", "category": "人生",
               "desc": "帮助他人≥30次", "condition": lambda p, _g: p.get("帮助次数", 0) >= 30,
               "effect": {"道德": 20}},
    "lifelong_learner": {"id": "lifelong_learner", "name": "活到老学到老", "icon": "📚", "category": "人生",
                         "desc": "50岁后智力仍增长", "condition": lambda p, _g: p.get("年龄", 0) >= 50 and p.get("智力", 0) > 60,
                         "effect": {"智力": 5}},
    "fitness": {"id": "fitness", "name": "健身达人", "icon": "💪", "category": "人生",
                "desc": "40岁后体力仍≥80", "condition": lambda p, _g: p.get("体力", 0) >= 80 and p.get("年龄", 0) >= 40,
                "effect": {"体力": 10}},
    "self_made": {"id": "self_made", "name": "白手起家", "icon": "💰", "category": "人生",
                  "desc": "财富从低到高", "condition": lambda p, _g: p.get("财富", 0) >= 130,
                  "effect": {"财富": 50}},
    "lucky": {"id": "lucky", "name": "幸运儿", "icon": "🍀", "category": "人生",
              "desc": "运气≥80", "condition": lambda p, _g: p.get("运气", 0) >= 55,
              "effect": {"运气": 10}},
    "peaceful": {"id": "peaceful", "name": "心灵平静", "icon": "🧘", "category": "人生",
                 "desc": "40岁后快乐仍≥80", "condition": lambda p, _g: p.get("快乐", 0) >= 80 and p.get("年龄", 0) >= 40,
                 "effect": {"意志力": 20}},
    "traveler": {"id": "traveler", "name": "世界公民", "icon": "🌍", "category": "人生",
                 "desc": "旅行次数≥5", "condition": lambda p, _g: p.get("旅行次数", 0) >= 5,
                 "effect": {"人脉": 15}},
    "reader": {"id": "reader", "name": "阅读达人", "icon": "📖", "category": "人生",
               "desc": "智力≥85", "condition": lambda p, _g: p.get("智力", 0) >= 85,
               "effect": {"智力": 8}},
    "entrepreneur": {"id": "entrepreneur", "name": "连续创业", "icon": "🚀", "category": "人生",
                    "desc": "创业3次以上", "condition": lambda p, _g: p.get("创业次数", 0) >= 3,
                    "effect": {"财富": 80}},

    # === 3. 业力称号 ===
    "karma_good": {"id": "karma_good", "name": "福德深厚", "icon": "🌟", "category": "业力",
                   "desc": "道德≥50且运气≥30", "condition": lambda p, _g: p.get("道德", 0) >= 50 and p.get("运气", 0) >= 30,
                   "effect": {"运气": 15}},
    "karma_evil": {"id": "karma_evil", "name": "恶贯满盈", "icon": "👹", "category": "业力",
                   "desc": "恶业≤-300", "condition": lambda p, _g: p.get("恶业", 0) <= -300,
                   "effect": {"体力": 20}},
    "karma_balance": {"id": "karma_balance", "name": "了却因果", "icon": "⚖️", "category": "业力",
                      "desc": "30岁后道德≥60且业力趋于平衡",
                      "condition": lambda p, _g: p.get("年龄", 0) >= 30 and abs(p.get("业力总分", 0)) <= 10 and p.get("道德", 25) >= 60,
                      "effect": {"意志力": 20}},
    "redeemed": {"id": "redeemed", "name": "浪子回头", "icon": "🔄", "category": "业力",
                 "desc": "曾造恶业，最终以善行洗刷", "condition": lambda p, _g: p.get("恶业", 0) <= -100 and p.get("道德", 0) >= 60,
                 "effect": {"道德": 20}},

    # === 4. 隐藏体系称号 ===
    "cultivator": {"id": "cultivator", "name": "修仙者", "icon": "🔮", "category": "隐藏",
                   "desc": "开启修仙体系", "condition": lambda p, _g: p.get("hidden_systems", {}).get("cultivation", {}).get("realm", 0) > 0,
                   "effect": {"智力": 5, "意志力": 5}},
    "vampire": {"id": "vampire", "name": "血族后裔", "icon": "🧛", "category": "隐藏",
                "desc": "血族觉醒", "condition": lambda p, _g: p.get("hidden_systems", {}).get("vampire", {}).get("realm", 0) > 0,
                "effect": {"魅力": 10}},
    "beast": {"id": "beast", "name": "兽化人", "icon": "🐺", "category": "隐藏",
              "desc": "兽化觉醒", "condition": lambda p, _g: p.get("hidden_systems", {}).get("beast", {}).get("realm", 0) > 0,
              "effect": {"体力": 10}},
    "mech": {"id": "mech", "name": "机械改造者", "icon": "🤖", "category": "隐藏",
             "desc": "机械觉醒", "condition": lambda p, _g: p.get("hidden_systems", {}).get("mech", {}).get("realm", 0) > 0,
             "effect": {"智力": 10}},
    "spirit": {"id": "spirit", "name": "灵媒", "icon": "👻", "category": "隐藏",
               "desc": "通灵觉醒", "condition": lambda p, _g: p.get("hidden_systems", {}).get("spirit", {}).get("realm", 0) > 0,
               "effect": {"意志力": 10}},
    "artist": {"id": "artist", "name": "艺术大师", "icon": "🎨", "category": "隐藏",
               "desc": "艺术通神入门", "condition": lambda p, _g: p.get("hidden_systems", {}).get("art", {}).get("realm", 0) > 0,
               "effect": {"魅力": 10}},
    "mage": {"id": "mage", "name": "魔法学徒", "icon": "🧙", "category": "隐藏",
             "desc": "魔法觉醒", "condition": lambda p, _g: p.get("hidden_systems", {}).get("magic", {}).get("realm", 0) > 0,
             "effect": {"智力": 5, "魅力": 5}},
    "psychic": {"id": "psychic", "name": "异能者", "icon": "🧬", "category": "隐藏",
                "desc": "异能觉醒", "condition": lambda p, _g: p.get("hidden_systems", {}).get("psychic", {}).get("realm", 0) > 0,
                "effect": {"意志力": 10}},
    "faith": {"id": "faith", "name": "求道者", "icon": "🕯️", "category": "隐藏",
              "desc": "信仰觉醒", "condition": lambda p, _g: p.get("hidden_systems", {}).get("faith", {}).get("realm", 0) > 0,
              "effect": {"道德": 10}},

    # === 5. 冒险称号 ===
    "explorer": {"id": "explorer", "name": "探索者", "icon": "🔍", "category": "冒险_保守",
                 "desc": "经历10次冒险或奇遇", "condition": lambda p, _g: p.get("冒险次数", 0) >= 10,
                 "effect": {"运气": 10}},
    "risk_taker": {"id": "risk_taker", "name": "冒险王", "icon": "🏔️", "category": "冒险_保守",
                   "desc": "冒险_保守 >= 50", "condition": lambda p, _g: p.get("冒险_保守", 0) >= 50,
                   "effect": {"体力": 10}},
    "cautious": {"id": "cautious", "name": "稳扎稳打", "icon": "🛡️", "category": "冒险_保守",
                 "desc": "冒险_保守 <= -50", "condition": lambda p, _g: p.get("冒险_保守", 0) <= -50,
                 "effect": {"智力": 8}},
    "globetrotter": {"id": "globetrotter", "name": "环球旅行家", "icon": "🌍", "category": "冒险_保守",
                    "desc": "旅行10次以上", "condition": lambda p, _g: p.get("旅行次数", 0) >= 10,
                    "effect": {"人脉": 20}},

    # === 6. 成就称号 ===
    "achiever_10": {"id": "achiever_10", "name": "成就入门", "icon": "🏅", "category": "成就",
                    "desc": "获得10个成就", "condition": lambda p, _g: len(p.get("已解锁成就", [])) >= 10,
                    "effect": {"快乐": 5}},
    "achiever_30": {"id": "achiever_30", "name": "成就达人", "icon": "🏆", "category": "成就",
                    "desc": "获得30个成就", "condition": lambda p, _g: len(p.get("已解锁成就", [])) >= 30,
                    "effect": {"全属性": 3}},
    "achiever_50": {"id": "achiever_50", "name": "成就大师", "icon": "👑", "category": "成就",
                    "desc": "获得50个成就", "condition": lambda p, _g: len(p.get("已解锁成就", [])) >= 50,
                    "effect": {"全属性": 5}},

    # === 7. 体系进阶称号 ===
    "vampire_noble": {"id": "vampire_noble", "name": "血族贵族", "icon": "🩸", "category": "体系",
                      "desc": "血族境界达到5", "condition": lambda p, _g: p.get("hidden_systems", {}).get("vampire", {}).get("realm", 0) >= 5,
                      "effect": {"魅力": 15}},
    "beast_warrior": {"id": "beast_warrior", "name": "兽血战士", "icon": "🐺", "category": "体系",
                      "desc": "兽化境界达到5", "condition": lambda p, _g: p.get("hidden_systems", {}).get("beast", {}).get("realm", 0) >= 5,
                      "effect": {"体力": 15}},
    "mech_pilot": {"id": "mech_pilot", "name": "机械先驱", "icon": "🤖", "category": "体系",
                   "desc": "机械境界达到5", "condition": lambda p, _g: p.get("hidden_systems", {}).get("mech", {}).get("realm", 0) >= 5,
                   "effect": {"智力": 15}},
    "spirit_walker": {"id": "spirit_walker", "name": "灵界行者", "icon": "👻", "category": "体系",
                      "desc": "通灵境界达到5", "condition": lambda p, _g: p.get("hidden_systems", {}).get("spirit", {}).get("realm", 0) >= 5,
                      "effect": {"意志力": 15}},
    "magic_wielder": {"id": "magic_wielder", "name": "魔法使", "icon": "🧙", "category": "体系",
                      "desc": "魔法境界达到5", "condition": lambda p, _g: p.get("hidden_systems", {}).get("magic", {}).get("realm", 0) >= 5,
                      "effect": {"智力": 10, "魅力": 5}},
    "psychic_wielder": {"id": "psychic_wielder", "name": "超能力者", "icon": "🧬", "category": "体系",
                        "desc": "异境界达到5", "condition": lambda p, _g: p.get("hidden_systems", {}).get("psychic", {}).get("realm", 0) >= 5,
                        "effect": {"意志力": 10, "健康": 5}},
    "faith_devotee": {"id": "faith_devotee", "name": "虔诚圣徒", "icon": "🕯️", "category": "体系",
                      "desc": "信仰境界达到5", "condition": lambda p, _g: p.get("hidden_systems", {}).get("faith", {}).get("realm", 0) >= 5,
                      "effect": {"道德": 15}},
    "art_genius": {"id": "art_genius", "name": "艺术天才", "icon": "🎨", "category": "体系",
                   "desc": "艺术境界达到5", "condition": lambda p, _g: p.get("hidden_systems", {}).get("art", {}).get("realm", 0) >= 5,
                   "effect": {"魅力": 15}},

    # === 8. 财富称号 ===
    "millionaire_t": {"id": "millionaire_t", "name": "百万富翁", "icon": "💰", "category": "财富",
                     "desc": "财富达到1000", "condition": lambda p, _g: p.get("财富", 0) >= 130,
                     "effect": {"财富": 30}},
    "billionaire_t": {"id": "billionaire_t", "name": "亿万富豪", "icon": "💎", "category": "财富",
                     "desc": "财富达到10000", "condition": lambda p, _g: p.get("财富", 0) >= 150,
                     "effect": {"财富": 100}},
    "philanthropist_t": {"id": "philanthropist_t", "name": "大慈善家", "icon": "🤲", "category": "财富",
                        "desc": "道德80且财富500以上", "condition": lambda p, _g: p.get("道德", 0) >= 80 and p.get("财富", 0) >= 500,
                        "effect": {"道德": 20}},

    # === 9. 属性巅峰称号 ===
    "genius_t": {"id": "genius_t", "name": "绝世天才", "icon": "🧠", "category": "巅峰",
                "desc": "智力达到150", "condition": lambda p, _g: p.get("智力", 0) >= 150,
                "effect": {"智力": 20}},
    "beauty_t": {"id": "beauty_t", "name": "倾国倾城", "icon": "💃", "category": "巅峰",
                "desc": "魅力达到150", "condition": lambda p, _g: p.get("魅力", 0) >= 150,
                "effect": {"魅力": 20}},
    "hunk_t": {"id": "hunk_t", "name": "健身冠军", "icon": "💪", "category": "巅峰",
              "desc": "体力达到150", "condition": lambda p, _g: p.get("体力", 0) >= 150,
              "effect": {"体力": 20}},
    "happy_god_t": {"id": "happy_god_t", "name": "快乐神仙", "icon": "😄", "category": "巅峰",
                   "desc": "快乐达到150", "condition": lambda p, _g: p.get("快乐", 0) >= 150,
                   "effect": {"快乐": 20}},
    "will_god_t": {"id": "will_god_t", "name": "钢铁意志", "icon": "🔥", "category": "巅峰",
                  "desc": "意志力达到150", "condition": lambda p, _g: p.get("意志力", 0) >= 150,
                  "effect": {"意志力": 20}},

    # === 10. 职业称号 ===
    "careerist_t": {"id": "careerist_t", "name": "职场精英", "icon": "👔", "category": "职业声望",
                   "desc": "职业声望达到80", "condition": lambda p, _g: p.get("职业声望", 0) >= 80,
                   "effect": {"职业声望": 10}},
    "ceo_t": {"id": "ceo_t", "name": "CEO", "icon": "👑", "category": "职业声望",
             "desc": "职业声望达到100", "condition": lambda p, _g: p.get("职业声望", 0) >= 100,
             "effect": {"职业声望": 30}},

    # === 11. 命运称号 ===
    "reborn_t": {"id": "reborn_t", "name": "重生者", "icon": "🔄", "category": "命运",
                "desc": "游戏重开3次", "condition": lambda p, _g: p.get("重开次数", 0) >= 3,
                "effect": {"运气": 10}},
    "reincarnator_t": {"id": "reincarnator_t", "name": "轮回者", "icon": "♾️", "category": "命运",
                      "desc": "游戏重开10次", "condition": lambda p, _g: p.get("重开次数", 0) >= 10,
                      "effect": {"全属性": 10}},

    # === 12. 趣味称号 ===
    "foodie_t": {"id": "foodie_t", "name": "美食家", "icon": "😋", "category": "趣味",
                "desc": "快乐达到100", "condition": lambda p, _g: p.get("快乐", 0) >= 100,
                "effect": {"快乐": 5}},
    "lazy_bones_t": {"id": "lazy_bones_t", "name": "懒骨头", "icon": "🦥", "category": "趣味",
                    "desc": "体力低于20", "condition": lambda p, _g: p.get("体力", 0) <= 20,
                    "effect": {"快乐": 3}},
    "night_owl_t": {"id": "night_owl_t", "name": "夜猫子", "icon": "🦉", "category": "趣味",
                   "desc": "完成超过50次人生选择", "condition": lambda p, _g: len(p.get("选择记录", [])) > 50,
                   "effect": {"意志力": 3}},
    "tech_guru": {"id": "tech_guru", "name": "技术大神", "icon": "💻", "category": "职业", "desc": "科技路线达到高级工程师", "condition": lambda p, _g: p.get("当前职业路径")=="科技" and p.get("科技等级",0)>=3, "effect": {"智力": 5}},
    "biz_elite": {"id": "biz_elite", "name": "商业精英", "icon": "💰", "category": "职业", "desc": "商业路线达到销售经理", "condition": lambda p, _g: p.get("当前职业路径")=="商业" and p.get("商业等级",0)>=2, "effect": {"魅力": 5}},
    "creative_star": {"id": "creative_star", "name": "创意新星", "icon": "🎨", "category": "职业", "desc": "创意路线达到高级设计师", "condition": lambda p, _g: p.get("当前职业路径")=="创意" and p.get("创意等级",0)>=3, "effect": {"快乐": 5}},
    "public_servant": {"id": "public_servant", "name": "人民公仆", "icon": "🏛️", "category": "职业", "desc": "公务员路线达到正科", "condition": lambda p, _g: p.get("当前职业路径")=="公务员" and p.get("公务员等级",0)>=2, "effect": {"道德": 5}},
    "sports_star": {"id": "sports_star", "name": "体育健将", "icon": "🏆", "category": "职业", "desc": "体育路线达到省队", "condition": lambda p, _g: p.get("当前职业路径")=="体育" and p.get("体育等级",0)>=2, "effect": {"体力": 5}},
    "startup_pioneer": {"id": "startup_pioneer", "name": "创业先锋", "icon": "🚀", "category": "职业", "desc": "创业达到工作室", "condition": lambda p, _g: p.get("当前职业路径")=="创业" and p.get("创业等级",0)>=1, "effect": {"财富": 20}},

    # === 6. 交融称号 ===
    "fusion_tech_seer": {"id": "fusion_tech_seer", "name": "数字飞升者", "icon": "💻", "category": "交融",
        "desc": "科技与修仙的道路在你身上完美融合",
        "condition": lambda p, _g: p.get("main_system")=="cultivation" and p.get("当前职业路径")=="科技" and p.get("科技等级",0)>=5, "effect": {"智力": 15, "快乐": 10}},
    "fusion_biz_nightlord": {"id": "fusion_biz_nightlord", "name": "暗夜君王", "icon": "🦇", "category": "交融",
        "desc": "白天商界巨子，夜晚血族之王",
        "condition": lambda p, _g: p.get("main_system")=="vampire" and p.get("当前职业路径")=="商业" and p.get("商业等级",0)>=5, "effect": {"魅力": 15, "财富": 50}},
    "fusion_mech_aesthete": {"id": "fusion_mech_aesthete", "name": "赛博艺术家", "icon": "🎭", "category": "交融",
        "desc": "机械与艺术在你手中交融",
        "condition": lambda p, _g: p.get("main_system")=="mech" and p.get("当前职业路径")=="创意" and p.get("创意等级",0)>=5, "effect": {"智力": 10, "魅力": 10}},
    "fusion_beast_alpha": {"id": "fusion_beast_alpha", "name": "进化先锋", "icon": "🏅", "category": "交融",
        "desc": "人类极限的突破者",
        "condition": lambda p, _g: p.get("main_system")=="beast" and p.get("当前职业路径")=="体育" and p.get("体育等级",0)>=5, "effect": {"体力": 20}},
    "fusion_psi_agent": {"id": "fusion_psi_agent", "name": "灵能特工", "icon": "🔍", "category": "交融",
        "desc": "用超能力守护普通人看不见的和平",
        "condition": lambda p, _g: p.get("main_system")=="psychic" and p.get("当前职业路径")=="公务员" and p.get("公务员等级",0)>=4, "effect": {"意志力": 15, "道德": 10}},
    "fusion_all_one": {"id": "fusion_all_one", "name": "万法归一者", "icon": "☯️", "category": "交融",
        "desc": "走过所有道路，见证万法同源",
        "condition": lambda p, _g: sum(1 for s in p.get("hidden_systems",{}).values() if s.get("realm",0)>=5)>=3 and p.get(p.get("当前职业路径","")+"等级",0)>=4, "effect": {"全属性": 10}}
}

def check_titles(player):
    """Check all titles and return earned ones"""
    titles_earned = []
    existing = player.get('已获得称号', [])
    # Snapshot attrs before any title effects to prevent chain-trigger
    snapshot = {k: player.get(k, 50) for k in ["体力","智力","魅力","财富","快乐","健康","道德","意志力","人脉","运气","学历","职业声望"]}
    for tid, tdata in TITLES.items():
        try:
            cond = tdata.get('condition', None)
            if cond is None:
                continue
            if tid in existing:
                continue
            # Use snapshot for condition check
            p_check = dict(player)
            p_check.update(snapshot)
            if cond(p_check, None):
                titles_earned.append(tid)
                # 已死亡的角色不再结算属性奖励，避免尸体属性被称号重新抬高
                if player.get('存活', True):
                    apply_title_effects(player, tid)
        except Exception:
            logger.debug("称号条件求值失败: %s", tid, exc_info=True)
    return titles_earned


def apply_title_effects(player, title_id):
    """Apply permanent attribute bonuses from a title"""
    tdata = TITLES.get(title_id, {})
    effect = tdata.get('effect', tdata.get('effects', {}))
    if not effect:
        return player
    for attr, val in effect.items():
        if attr == '\u5168\u5c5e\u6027':  # 全属性
            for a in ['\u4f53\u529b','\u667a\u529b','\u9b45\u529b','\u5feb\u4e50','\u5065\u5eb7','\u610f\u5fd7\u529b','\u9053\u5fb7','\u8fd0\u6c14']:
                player[a] = player.get(a, 50) + val
        else:
            player[attr] = player.get(attr, 50) + val
    return player
