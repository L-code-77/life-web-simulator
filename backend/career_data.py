import random

CAREER_PATHS = {
    "科技": {
        "id": "tech",
        "main_derived": "学术能力",
        "sub_attr": "智力",
        "icon": "💻",
        "levels": [
            {
                "level": 0,
                "title": "实习生",
                "main_need": 46,
                "sub_need": 70,
                "salary_ratio": 0.04,
                "base_salary": 3,
            },
            {
                "level": 1,
                "title": "初级工程师",
                "main_need": 62,
                "sub_need": 90,
                "salary_ratio": 0.06,
                "base_salary": 6,
            },
            {
                "level": 2,
                "title": "中级工程师",
                "main_need": 82,
                "sub_need": 110,
                "salary_ratio": 0.08,
                "base_salary": 8,
            },
            {
                "level": 3,
                "title": "高级工程师",
                "main_need": 105,
                "sub_need": 135,
                "salary_ratio": 0.1,
                "base_salary": 9,
            },
            {
                "level": 4,
                "title": "架构师",
                "main_need": 128,
                "sub_need": 155,
                "salary_ratio": 0.12,
                "base_salary": 11,
            },
            {
                "level": 5,
                "title": "技术总监",
                "main_need": 148,
                "sub_need": 175,
                "salary_ratio": 0.14,
                "base_salary": 15,
            },
            {
                "level": 6,
                "title": "CTO",
                "main_need": 168,
                "sub_need": 190,
                "salary_ratio": 0.16,
                "base_salary": 18,
            },
        ],
    },
    "商业": {
        "id": "business",
        "main_derived": "商业嗅觉",
        "sub_attr": "魅力",
        "icon": "📈",
        "levels": [
            {
                "level": 0,
                "title": "销售实习生",
                "main_need": 38,
                "sub_need": 55,
                "salary_ratio": 0.04,
                "base_salary": 5,
            },
            {
                "level": 1,
                "title": "销售专员",
                "main_need": 55,
                "sub_need": 70,
                "salary_ratio": 0.06,
                "base_salary": 6,
            },
            {
                "level": 2,
                "title": "销售经理",
                "main_need": 75,
                "sub_need": 90,
                "salary_ratio": 0.08,
                "base_salary": 8,
            },
            {
                "level": 3,
                "title": "区域经理",
                "main_need": 100,
                "sub_need": 115,
                "salary_ratio": 0.1,
                "base_salary": 11,
            },
            {
                "level": 4,
                "title": "营销总监",
                "main_need": 124,
                "sub_need": 135,
                "salary_ratio": 0.12,
                "base_salary": 12,
            },
            {
                "level": 5,
                "title": "销售总监",
                "main_need": 146,
                "sub_need": 157,
                "salary_ratio": 0.14,
                "base_salary": 15,
            },
            {
                "level": 6,
                "title": "CEO",
                "main_need": 164,
                "sub_need": 176,
                "salary_ratio": 0.16,
                "base_salary": 20,
            },
        ],
    },
    "创意": {
        "id": "creative",
        "main_derived": "创造力",
        "sub_attr": "智力",
        "icon": "🎨",
        "levels": [
            {
                "level": 0,
                "title": "设计实习生",
                "main_need": 44,
                "sub_need": 55,
                "salary_ratio": 0.04,
                "base_salary": 3,
            },
            {
                "level": 1,
                "title": "设计师",
                "main_need": 60,
                "sub_need": 75,
                "salary_ratio": 0.06,
                "base_salary": 5,
            },
            {
                "level": 2,
                "title": "高级设计师",
                "main_need": 80,
                "sub_need": 95,
                "salary_ratio": 0.08,
                "base_salary": 6,
            },
            {
                "level": 3,
                "title": "美术总监",
                "main_need": 102,
                "sub_need": 120,
                "salary_ratio": 0.1,
                "base_salary": 8,
            },
            {
                "level": 4,
                "title": "创意总监",
                "main_need": 124,
                "sub_need": 140,
                "salary_ratio": 0.12,
                "base_salary": 9,
            },
            {
                "level": 5,
                "title": "首席创意官",
                "main_need": 144,
                "sub_need": 160,
                "salary_ratio": 0.14,
                "base_salary": 12,
            },
            {
                "level": 6,
                "title": "创意大师",
                "main_need": 164,
                "sub_need": 180,
                "salary_ratio": 0.16,
                "base_salary": 15,
            },
        ],
    },
    "公务员": {
        "id": "civil",
        "main_derived": "社交影响力",
        "sub_attr": "道德",
        "icon": "🏛",
        "levels": [
            {
                "level": 0,
                "title": "科员",
                "main_need": 24,
                "sub_need": 20,
                "salary_ratio": 0.04,
                "base_salary": 3,
            },
            {
                "level": 1,
                "title": "副科",
                "main_need": 40,
                "sub_need": 30,
                "salary_ratio": 0.06,
                "base_salary": 5,
            },
            {
                "level": 2,
                "title": "正科",
                "main_need": 58,
                "sub_need": 42,
                "salary_ratio": 0.08,
                "base_salary": 6,
            },
            {
                "level": 3,
                "title": "副处",
                "main_need": 80,
                "sub_need": 56,
                "salary_ratio": 0.1,
                "base_salary": 8,
            },
            {
                "level": 4,
                "title": "正处",
                "main_need": 102,
                "sub_need": 68,
                "salary_ratio": 0.12,
                "base_salary": 8,
            },
            {
                "level": 5,
                "title": "厅级",
                "main_need": 124,
                "sub_need": 78,
                "salary_ratio": 0.14,
                "base_salary": 11,
            },
            {
                "level": 6,
                "title": "部级",
                "main_need": 144,
                "sub_need": 88,
                "salary_ratio": 0.16,
                "base_salary": 14,
            },
        ],
    },
    "体育": {
        "id": "sports",
        "main_derived": "战斗力",
        "sub_attr": "体力",
        "icon": "🏆",
        "levels": [
            {
                "level": 0,
                "title": "候补选手",
                "main_need": 60,
                "sub_need": 60,
                "salary_ratio": 0.04,
                "base_salary": 5,
            },
            {
                "level": 1,
                "title": "专业选手",
                "main_need": 78,
                "sub_need": 80,
                "salary_ratio": 0.06,
                "base_salary": 6,
            },
            {
                "level": 2,
                "title": "国家级选手",
                "main_need": 96,
                "sub_need": 100,
                "salary_ratio": 0.08,
                "base_salary": 9,
            },
            {
                "level": 3,
                "title": "世界级选手",
                "main_need": 118,
                "sub_need": 125,
                "salary_ratio": 0.1,
                "base_salary": 11,
            },
            {
                "level": 4,
                "title": "奥运选手",
                "main_need": 136,
                "sub_need": 146,
                "salary_ratio": 0.12,
                "base_salary": 12,
            },
            {
                "level": 5,
                "title": "传奇运动员",
                "main_need": 154,
                "sub_need": 166,
                "salary_ratio": 0.14,
                "base_salary": 17,
            },
            {
                "level": 6,
                "title": "体域巨星",
                "main_need": 174,
                "sub_need": 182,
                "salary_ratio": 0.16,
                "base_salary": 21,
            },
        ],
    },
    "创业": {
        "id": "startup",
        "main_derived": "抗压阈值",
        "sub_attr": "商业嗅觉",
        "icon": "🚀",
        "levels": [
            {
                "level": 0,
                "title": "个体户",
                "main_need": 45,
                "sub_need": 36,
                "wealth_need": 0,
                "salary_ratio": 0.04,
                "base_salary": 6,
            },
            {
                "level": 1,
                "title": "工作室",
                "main_need": 60,
                "sub_need": 52,
                "wealth_need": 80,
                "salary_ratio": 0.06,
                "base_salary": 9,
            },
            {
                "level": 2,
                "title": "小企业",
                "main_need": 78,
                "sub_need": 72,
                "wealth_need": 250,
                "salary_ratio": 0.08,
                "base_salary": 12,
            },
            {
                "level": 3,
                "title": "中型企业",
                "main_need": 100,
                "sub_need": 98,
                "wealth_need": 500,
                "salary_ratio": 0.1,
                "base_salary": 15,
            },
            {
                "level": 4,
                "title": "大型企业",
                "main_need": 124,
                "sub_need": 120,
                "wealth_need": 800,
                "salary_ratio": 0.12,
                "base_salary": 21,
            },
            {
                "level": 5,
                "title": "商业帝国",
                "main_need": 146,
                "sub_need": 142,
                "wealth_need": 1050,
                "salary_ratio": 0.14,
                "base_salary": 30,
            },
            {
                "level": 6,
                "title": "商业巨头",
                "main_need": 168,
                "sub_need": 165,
                "wealth_need": 1250,
                "salary_ratio": 0.16,
                "base_salary": 42,
            },
        ],
    },
}
CAREER_PATH_NAMES = list(CAREER_PATHS.keys())

DERIVED_SCALE = 200   # 派生属性统一量纲：满值 200 = 该路线理论极限

def _norm_attr(value, attr):
    """把某个属性归一化到 0~1（相对该属性的起点/上限），
    使量纲差 12 倍的属性（快乐 0~200 与财富 50~3000）可以公平加权。"""
    from game_engine_base import ATTR_NATURAL_CAPS, ATTR_FLOORS
    cap = ATTR_NATURAL_CAPS.get(attr)
    if not cap:
        return max(0.0, min(1.0, float(value)))
    lo = ATTR_FLOORS.get(attr, 0)
    span = float(cap - lo) or 1.0
    return max(0.0, min(1.0, (float(value) - lo) / span))

def calc_derived_stats(player):
    n = lambda a: _norm_attr(player.get(a, 0), a)
    edu = min(1.0, max(0.0, float(player.get("学历", 0)) / 6.0))
    prest = min(1.0, max(0.0, float(player.get("职业声望", 0)) / 120.0))
    return {
        "学术能力": int(DERIVED_SCALE * (0.50 * n("智力") + 0.25 * n("意志力") + 0.25 * edu)),
        "战斗力": int(DERIVED_SCALE * (0.55 * n("体力") + 0.25 * n("意志力") + 0.20 * n("健康"))),
        "商业嗅觉": int(DERIVED_SCALE * (0.30 * n("智力") + 0.25 * n("魅力") + 0.25 * n("人脉") + 0.20 * n("财富"))),
        "社交影响力": int(DERIVED_SCALE * (0.40 * n("魅力") + 0.35 * n("人脉") + 0.25 * prest)),
        "创造力": int(DERIVED_SCALE * (0.40 * n("智力") + 0.30 * n("快乐") + 0.30 * n("运气"))),
        "抗压阈值": int(DERIVED_SCALE * (0.50 * n("意志力") + 0.30 * n("体力") + 0.20 * n("健康"))),
    }

def can_promote(player, path_name):
    path = CAREER_PATHS.get(path_name)
    if not path: return False, "未知路径"
    levels = path["levels"]
    if isinstance(levels, dict):
        level_key = path_name + "等级"
        current = int(player.get(level_key, 0))
        levels_list = [levels[k] for k in sorted(levels.keys(), key=int)]
    else:
        level_key = path_name + "等级"
        current = int(player.get(level_key, 0))
        levels_list = levels
    if current >= len(levels_list) - 1:
        return False, "已达最高等级"
    next_lv = levels_list[current + 1]
    derived = calc_derived_stats(player)
    main_need = next_lv.get("main_need", 999)
    sub_attr = path.get("sub_attr", "")
    sub_need = next_lv.get("sub_need", 999)
    derived_val = derived.get(path["main_derived"], 0)
    sub_val = derived.get(sub_attr, player.get(sub_attr, 0))
    wealth_need = next_lv.get("wealth_need", 0)
    if wealth_need and player.get("财富", 0) < wealth_need:
        return False, "财富还需%d点" % (wealth_need - player.get("财富", 0))
    if derived_val >= main_need and sub_val >= sub_need:
        # Cooldown: at least 4 years between promotions
        last_promo = player.get(path_name + "_last_promotion", 0)
        current_age = player.get("年龄", 0)
        if current_age - last_promo < 4:
            return False, "最近已经晋升过，请稍候"
        return True, "符合晋升条件"
    return False, "条件不足: %s需%d(当前%d), %s需%d(当前%d)" % (
        path["main_derived"], main_need, derived_val, sub_attr, sub_need, sub_val)

def apply_promotion(player, path_name):
    path = CAREER_PATHS.get(path_name)
    if not path: return
    levels = path["levels"]
    level_key = path_name + "等级"
    current = int(player.get(level_key, 0))
    if isinstance(levels, dict):
        levels_list = [levels[k] for k in sorted(levels.keys(), key=int)]
    else:
        levels_list = levels
    if current >= len(levels_list) - 1:
        return
    next_lv = levels_list[current + 1]
    player[level_key] = current + 1
    # 冷却时间只在真正晋升后写入，避免 can_promote 作为只读判断时产生副作用。
    player[path_name + "_last_promotion"] = player.get("年龄", 0)
    player["当前职业"] = next_lv["title"]
    player["最高职业等级"] = max(player.get("最高职业等级", 0), current + 1)
    player["职业声望"] = player.get("职业声望", 0) + 5
    # Career attribute bonuses per promotion
    _career_bonus = {
        "科技": {"智力": 2, "财富": 5},
        "商业": {"魅力": 2, "财富": 8},
        "创意": {"魅力": 2, "快乐": 2},
        "公务员": {"道德": 2, "人脉": 3},
        "体育": {"体力": 3, "健康": 2},
        "创业": {"财富": 10, "意志力": 2}
    }
    _bonus = _career_bonus.get(path_name, {})
    for _ba, _bv in _bonus.items():
        player[_ba] = player.get(_ba, 50) + _bv
    # 称号检查
    from data.titles import check_titles
    new_titles = check_titles(player)
    for tid in new_titles:
        if tid not in player.get("已获得称号", []):
            player["已获得称号"].append(tid)

def pay_salary(player):
    """年度工资 = 该职级基础工资 × 3.0 × (0.6 ~ 1.0 的绩效系数)。

    绩效系数由"归一化主派生属性"决定，因此：
      - 不再出现"工资 = 现有财富 × 比例"的指数增长（旧实现导致财富顶格）
      - 涨薪来自职级晋升与属性成长，是可控的线性积累
    """
    path_name = player.get("当前职业路径", "")
    if not path_name: return
    path = CAREER_PATHS.get(path_name)
    if not path: return
    level_key = path_name + "等级"
    current = int(player.get(level_key, 0))
    levels = path["levels"]
    if isinstance(levels, dict):
        levels_list = [levels[k] for k in sorted(levels.keys(), key=int)]
    else:
        levels_list = levels
    if current >= len(levels_list):
        return
    lv_data = levels_list[current]
    base = lv_data.get("base_salary")
    if base is None:
        base = max(1, int(round(lv_data.get("salary_ratio", 0.05) * 40)))
    perf = calc_derived_stats(player).get(path["main_derived"], 0) / float(DERIVED_SCALE)
    perf = max(0.0, min(1.0, perf))
    # 工资是普通人的主要财富来源。旧版单次 1~18 的工资无法覆盖
    # 生活成本与家庭事件支出，导致终局财富长期贴地。这里保持
    # “职级越高工资越高”的线性关系，同时给出年度上限防止溢出。
    salary = int(round(base * 3.0 * (0.6 + 0.4 * perf)))
    salary = max(3, min(salary, 120))
    player["财富"] = player.get("财富", 50) + salary

CAREER_EVENTS = [
    {
        "id": "career_tech_00",
        "title": "日常开发任务",
        "path": "科技",
        "min_level": 0,
        "desc": "你接到了一个新的开发任务。",
        "choices": [
            {
                "text": "高效完成",
                "effects": {
                    "智力": 1,
                    "职业声望": 2,
                },
            },
            {
                "text": "仔细审查需求再动手",
                "effects": {
                    "智力": 1,
                    "人脉": 2,
                },
            },
            {
                "text": "加班加点做到完美",
                "effects": {
                    "智力": 1,
                    "职业声望": 4,
                    "体力": -2,
                },
            },
        ],
    },
    {
        "id": "career_tech_01",
        "title": "攻克技术难关",
        "path": "科技",
        "min_level": 1,
        "desc": "一个技术难题摆在你面前。",
        "choices": [
            {
                "text": "查阅资料独立解决",
                "effects": {
                    "智力": 2,
                    "职业声望": 4,
                },
            },
            {
                "text": "请教资深同事",
                "effects": {
                    "人脉": 2,
                    "智力": 1,
                },
            },
        ],
    },
    {
        "id": "career_tech_02",
        "title": "项目上线",
        "path": "科技",
        "min_level": 2,
        "desc": "你的项目即将上线。",
        "choices": [
            {
                "text": "严格测试再上线",
                "effects": {
                    "职业声望": 4,
                    "智力": 1,
                },
            },
            {
                "text": "按时上线后续修补",
                "effects": {
                    "职业声望": -2,
                    "快乐": 1,
                },
            },
        ],
    },
    {
        "id": "career_tech_03",
        "title": "裁员危机",
        "path": "科技",
        "min_level": 0,
        "desc": "公司传出裁员消息。",
        "choices": [
            {
                "text": "展示价值争取留下",
                "effects": {
                    "智力": 1,
                    "职业声望": 4,
                    "体力": -2,
                },
            },
            {
                "text": "寻找下家跳槽",
                "effects": {
                    "人脉": 2,
                    "财富": 5,
                },
            },
        ],
    },
    {
        "id": "career_tech_04",
        "title": "跳槽机会",
        "path": "科技",
        "min_level": 2,
        "desc": "猎头给你带来了一个跳槽机会。",
        "choices": [
            {
                "text": "接受挑战",
                "effects": {
                    "财富": 10,
                    "职业声望": 4,
                },
            },
            {
                "text": "留在原公司",
                "effects": {
                    "人脉": 2,
                    "快乐": 1,
                },
            },
        ],
    },
    {
        "id": "career_biz_01",
        "title": "大客户签约",
        "path": "商业",
        "min_level": 0,
        "desc": "一个重要的客户等待你签约。",
        "choices": [
            {
                "text": "全力拿下这个客户",
                "effects": {
                    "财富": 10,
                    "职业声望": 4,
                },
            },
            {
                "text": "稳扎稳打维护关系",
                "effects": {
                    "人脉": 2,
                    "快乐": 1,
                },
            },
        ],
    },
    {
        "id": "career_biz_02",
        "title": "市场竞争",
        "path": "商业",
        "min_level": 1,
        "desc": "竞争对手推出新产品。",
        "choices": [
            {
                "text": "分析对手制定策略",
                "effects": {
                    "智力": 2,
                    "职业声望": 4,
                },
            },
            {
                "text": "加大营销投入",
                "effects": {
                    "财富": -8,
                    "职业声望": 2,
                },
            },
        ],
    },
    {
        "id": "career_biz_03",
        "title": "团队拉拢",
        "path": "商业",
        "min_level": 1,
        "desc": "有人试图挖走你的团队成员。",
        "choices": [
            {
                "text": "提高待遇留住人才",
                "effects": {
                    "财富": -10,
                    "人脉": 4,
                },
            },
            {
                "text": "放手让员工选择",
                "effects": {
                    "道德": 1,
                    "人脉": -2,
                },
            },
        ],
    },
    {
        "id": "career_biz_04",
        "title": "商务谈判",
        "path": "商业",
        "min_level": 2,
        "desc": "一场重要的商务谈判。",
        "choices": [
            {
                "text": "强势主导谈判",
                "effects": {
                    "魅力": 4,
                    "财富": 8,
                },
            },
            {
                "text": "寻求双赢方案",
                "effects": {
                    "人脉": 4,
                    "道德": 1,
                },
            },
            {
                "text": "以退为进",
                "effects": {
                    "智力": 1,
                    "财富": 3,
                },
            },
        ],
    },
    {
        "id": "career_biz_05",
        "title": "年度业绩考核",
        "path": "商业",
        "min_level": 2,
        "desc": "年度业绩考核到来。",
        "choices": [
            {
                "text": "冲刺业绩达标",
                "effects": {
                    "职业声望": 6,
                    "体力": -3,
                },
            },
            {
                "text": "如实汇报业绩",
                "effects": {
                    "道德": 3,
                    "快乐": 1,
                },
            },
            {
                "text": "适当美化数据",
                "effects": {
                    "职业声望": 4,
                    "道德": -4,
                },
            },
        ],
    },
    {
        "id": "career_cre_00",
        "title": "创意提案",
        "path": "创意",
        "min_level": 0,
        "desc": "你需要提交一个创意方案。",
        "choices": [
            {
                "text": "大胆创新",
                "effects": {
                    "智力": 1,
                    "职业声望": 2,
                },
            },
            {
                "text": "参考经典案例",
                "effects": {
                    "智力": 1,
                    "人脉": 2,
                },
            },
            {
                "text": "团队头脑风暴",
                "effects": {
                    "人脉": 2,
                    "快乐": 1,
                },
            },
        ],
    },
    {
        "id": "career_cre_01",
        "title": "灵感爆发",
        "path": "创意",
        "min_level": 1,
        "desc": "你突然有了一个绝妙的创意。",
        "choices": [
            {
                "text": "立即投入创作",
                "effects": {
                    "智力": 2,
                    "快乐": 1,
                },
            },
            {
                "text": "记录下来再完善",
                "effects": {
                    "智力": 1,
                    "职业声望": 4,
                },
            },
        ],
    },
    {
        "id": "career_cre_02",
        "title": "客户投诉",
        "path": "创意",
        "min_level": 1,
        "desc": "客户对方案不满意。",
        "choices": [
            {
                "text": "免费修改直到满意",
                "effects": {
                    "人脉": 2,
                    "财富": -5,
                },
            },
            {
                "text": "坚持原方案解释理念",
                "effects": {
                    "意志力": 3,
                    "职业声望": 2,
                },
            },
        ],
    },
    {
        "id": "career_cre_03",
        "title": "作品获奖",
        "path": "创意",
        "min_level": 2,
        "desc": "你的作品获得了行业奖项。",
        "choices": [
            {
                "text": "趁热打铁推出新作",
                "effects": {
                    "职业声望": 6,
                    "财富": 8,
                },
            },
            {
                "text": "低调继续创作",
                "effects": {
                    "智力": 1,
                    "快乐": 1,
                },
            },
        ],
    },
    {
        "id": "career_cre_04",
        "title": "作品展览",
        "path": "创意",
        "min_level": 2,
        "desc": "你的作品展览顺利举办。",
        "choices": [
            {
                "text": "全力宣传扩大影响",
                "effects": {
                    "职业声望": 6,
                    "财富": 5,
                },
            },
            {
                "text": "专注作品质量",
                "effects": {
                    "智力": 1,
                    "快乐": 2,
                },
            },
            {
                "text": "与同行交流心得",
                "effects": {
                    "人脉": 4,
                    "魅力": 2,
                },
            },
        ],
    },
    {
        "id": "career_civ_01",
        "title": "综合考核",
        "path": "公务员",
        "min_level": 0,
        "desc": "年度综合考核开始了。",
        "choices": [
            {
                "text": "认真准备考核",
                "effects": {
                    "智力": 1,
                    "职业声望": 2,
                },
            },
            {
                "text": "正常发挥即可",
                "effects": {
                    "快乐": 1,
                    "道德": 1,
                },
            },
        ],
    },
    {
        "id": "career_civ_02",
        "title": "下基层调研",
        "path": "公务员",
        "min_level": 1,
        "desc": "组织安排你下基层调研。",
        "choices": [
            {
                "text": "深入基层了解实情",
                "effects": {
                    "人脉": 2,
                    "道德": 1,
                },
            },
            {
                "text": "完成调研报告即可",
                "effects": {
                    "智力": 1,
                    "快乐": 1,
                },
            },
        ],
    },
    {
        "id": "career_civ_03",
        "title": "政策论证",
        "path": "公务员",
        "min_level": 1,
        "desc": "参与重要政策的论证。",
        "choices": [
            {
                "text": "深入调研科学论证",
                "effects": {
                    "智力": 2,
                    "职业声望": 4,
                },
            },
            {
                "text": "参考上级意见",
                "effects": {
                    "人脉": 2,
                    "快乐": 1,
                },
            },
        ],
    },
    {
        "id": "career_civ_04",
        "title": "群众来访",
        "path": "公务员",
        "min_level": 2,
        "desc": "群众来访反映问题。",
        "choices": [
            {
                "text": "耐心倾听积极解决",
                "effects": {
                    "道德": 3,
                    "人脉": 2,
                },
            },
            {
                "text": "按流程处理",
                "effects": {
                    "智力": 1,
                    "快乐": 1,
                },
            },
            {
                "text": "推诿敷衍",
                "effects": {
                    "快乐": 1,
                    "道德": -5,
                },
            },
        ],
    },
    {
        "id": "career_civ_05",
        "title": "晋升考试",
        "path": "公务员",
        "min_level": 2,
        "desc": "关键的晋升考试。",
        "choices": [
            {
                "text": "全力备考",
                "effects": {
                    "智力": 2,
                    "职业声望": 6,
                    "体力": -2,
                },
            },
            {
                "text": "正常发挥",
                "effects": {
                    "快乐": 1,
                    "道德": 1,
                },
            },
            {
                "text": "找关系疏通",
                "effects": {
                    "财富": -10,
                    "职业声望": 4,
                    "道德": -5,
                },
            },
        ],
    },
    {
        "id": "career_spt_01",
        "title": "重要比赛",
        "path": "体育",
        "min_level": 0,
        "desc": "一场重要比赛即将到来。",
        "choices": [
            {
                "text": "全力训练备战",
                "effects": {
                    "体力": 6,
                    "职业声望": 4,
                },
            },
            {
                "text": "调整状态保持冷静",
                "effects": {
                    "快乐": 1,
                    "意志力": 3,
                },
            },
        ],
    },
    {
        "id": "career_spt_02",
        "title": "受伤恢复",
        "path": "体育",
        "min_level": 1,
        "desc": "训练中不慎受伤。",
        "choices": [
            {
                "text": "积极康复治疗",
                "effects": {
                    "健康": 2,
                    "意志力": 3,
                },
            },
            {
                "text": "带伤坚持训练",
                "effects": {
                    "体力": 6,
                    "健康": -5,
                },
            },
        ],
    },
    {
        "id": "career_spt_03",
        "title": "退役选择",
        "path": "体育",
        "min_level": 2,
        "desc": "你面临着退役的选择。",
        "choices": [
            {
                "text": "转型做教练",
                "effects": {
                    "人脉": 2,
                    "快乐": 1,
                },
            },
            {
                "text": "彻底退役读书深造",
                "effects": {
                    "智力": 2,
                    "学历": 2,
                },
            },
        ],
    },
    {
        "id": "career_spt_04",
        "title": "日常训练",
        "path": "体育",
        "min_level": 0,
        "desc": "日常艰苦训练。",
        "choices": [
            {
                "text": "突破极限训练",
                "effects": {
                    "体力": 6,
                    "健康": -3,
                },
            },
            {
                "text": "科学训练保持状态",
                "effects": {
                    "健康": 2,
                    "快乐": 1,
                },
            },
            {
                "text": "偷懒休息",
                "effects": {
                    "快乐": 2,
                    "体力": -2,
                },
            },
        ],
    },
    {
        "id": "career_spt_05",
        "title": "代言合同",
        "path": "体育",
        "min_level": 2,
        "desc": "品牌方找上门来谈代言。",
        "choices": [
            {
                "text": "接受代言赚取收入",
                "effects": {
                    "财富": 15,
                    "职业声望": 4,
                },
            },
            {
                "text": "谨慎选择品牌",
                "effects": {
                    "道德": 1,
                    "人脉": 2,
                },
            },
            {
                "text": "专注比赛婉拒代言",
                "effects": {
                    "意志力": 6,
                    "快乐": 1,
                },
            },
        ],
    },
    {
        "id": "career_stp_01",
        "title": "融资成功",
        "path": "创业",
        "min_level": 0,
        "desc": "你的创业项目获得了融资。",
        "choices": [
            {
                "text": "扩大团队加速发展",
                "effects": {
                    "财富": 10,
                    "人脉": 2,
                },
            },
            {
                "text": "谨慎使用资金",
                "effects": {
                    "智力": 1,
                    "快乐": 1,
                },
            },
        ],
    },
    {
        "id": "career_stp_02",
        "title": "合伙人纠纷",
        "path": "创业",
        "min_level": 1,
        "desc": "合伙人与你产生分歧。",
        "choices": [
            {
                "text": "协商解决问题",
                "effects": {
                    "人脉": 2,
                    "智力": 1,
                },
            },
            {
                "text": "坚持己见独自决策",
                "effects": {
                    "意志力": 3,
                    "人脉": -2,
                },
            },
        ],
    },
    {
        "id": "career_stp_03",
        "title": "市场波动",
        "path": "创业",
        "min_level": 1,
        "desc": "市场环境突变。",
        "choices": [
            {
                "text": "调整战略应对变化",
                "effects": {
                    "智力": 2,
                    "职业声望": 4,
                },
            },
            {
                "text": "缩减支出保守经营",
                "effects": {
                    "财富": 5,
                    "快乐": -1,
                },
            },
        ],
    },
    {
        "id": "career_stp_04",
        "title": "产品上线",
        "path": "创业",
        "min_level": 2,
        "desc": "你的产品即将上线。",
        "choices": [
            {
                "text": "完美主义延期上线",
                "effects": {
                    "职业声望": 4,
                    "财富": -5,
                },
            },
            {
                "text": "快速迭代先发优势",
                "effects": {
                    "财富": 8,
                    "智力": 1,
                },
            },
            {
                "text": "邀请内测收集反馈",
                "effects": {
                    "人脉": 4,
                    "智力": 1,
                },
            },
        ],
    },
    {
        "id": "career_stp_05",
        "title": "竞争对手",
        "path": "创业",
        "min_level": 2,
        "desc": "竞争对手推出类似产品。",
        "choices": [
            {
                "text": "差异化竞争",
                "effects": {
                    "智力": 2,
                    "职业声望": 4,
                },
            },
            {
                "text": "价格战抢占市场",
                "effects": {
                    "财富": -10,
                    "人脉": 2,
                },
            },
            {
                "text": "收购竞争对手",
                "effects": {
                    "财富": -20,
                    "职业声望": 6,
                },
            },
        ],
    },
    {
        "id": "career_tech_05",
        "title": "技术债务爆炸",
        "path": "科技",
        "min_level": 1,
        "choices": [
            {
                "text": "加班重构，彻底解决问题",
                "effects": {
                    "体力": -3,
                    "智力": 1,
                    "职业声望": 6,
                    "快乐": -2,
                },
            },
            {
                "text": "打补丁先上线，以后再说",
                "effects": {
                    "职业声望": -4,
                    "快乐": 1,
                    "智力": -1,
                },
            },
            {
                "text": "推倒重来，采用新技术栈",
                "effects": {
                    "智力": 3,
                    "财富": -10,
                    "体力": -2,
                },
            },
        ],
    },
    {
        "id": "career_biz_06",
        "title": "商业机密泄露",
        "path": "商业",
        "min_level": 2,
        "choices": [
            {
                "text": "启动危机公关，追查内鬼",
                "effects": {
                    "智力": 2,
                    "人脉": 2,
                    "财富": -10,
                },
            },
            {
                "text": "主动公开部分数据止损",
                "effects": {
                    "道德": 3,
                    "职业声望": -4,
                    "人脉": -4,
                },
            },
            {
                "text": "暗中收购爆料方",
                "effects": {
                    "财富": -20,
                    "智力": 1,
                    "道德": -5,
                },
            },
        ],
    },
    {
        "id": "career_cre_06",
        "title": "版权官司",
        "path": "创意",
        "min_level": 2,
        "choices": [
            {
                "text": "聘请顶级律师应诉",
                "effects": {
                    "财富": -15,
                    "智力": 1,
                    "职业声望": 4,
                },
            },
            {
                "text": "庭外和解",
                "effects": {
                    "财富": -8,
                    "快乐": -1,
                    "人脉": 2,
                },
            },
            {
                "text": "反诉对方抄袭",
                "effects": {
                    "意志力": 8,
                    "财富": -10,
                    "道德": -3,
                },
            },
        ],
    },
    {
        "id": "career_civ_06",
        "title": "腐败调查",
        "path": "公务员",
        "min_level": 3,
        "choices": [
            {
                "text": "配合调查，举报同僚",
                "effects": {
                    "道德": 5,
                    "人脉": -6,
                    "职业声望": 6,
                },
            },
            {
                "text": "保持沉默，明哲保身",
                "effects": {
                    "快乐": -2,
                    "道德": -4,
                    "职业声望": -4,
                },
            },
            {
                "text": "收集证据，一举扳倒腐败集团",
                "effects": {
                    "意志力": 8,
                    "健康": -5,
                    "人脉": -4,
                },
            },
        ],
    },
    {
        "id": "career_spt_06",
        "title": "禁赛危机",
        "path": "体育",
        "min_level": 2,
        "choices": [
            {
                "text": "上诉体育仲裁委员会",
                "effects": {
                    "意志力": 6,
                    "财富": -8,
                    "职业声望": 4,
                },
            },
            {
                "text": "承认错误接受处罚",
                "effects": {
                    "道德": 4,
                    "职业声望": -6,
                    "快乐": -2,
                },
            },
            {
                "text": "转战国外联赛",
                "effects": {
                    "人脉": 4,
                    "财富": 5,
                    "魅力": 2,
                },
            },
        ],
    },
    {
        "id": "career_stp_06",
        "title": "现金流断裂",
        "path": "创业",
        "min_level": 2,
        "choices": [
            {
                "text": "寻找新的投资者",
                "effects": {
                    "人脉": 4,
                    "财富": 20,
                    "快乐": -2,
                },
            },
            {
                "text": "大幅裁员缩减成本",
                "effects": {
                    "道德": -5,
                    "财富": 5,
                    "快乐": -2,
                },
            },
            {
                "text": "卖房卖车渡过难关",
                "effects": {
                    "财富": 10,
                    "意志力": 8,
                    "健康": -5,
                },
            },
        ],
    },
]

PART_TIME_JOBS = [
    {
        "text": "外卖骑手",
        "effects": {
            "体力": 6,
            "财富": 15,
        },
    },
    {
        "text": "家教",
        "effects": {
            "智力": 1,
            "财富": 10,
        },
    },
    {
        "text": "自媒体写稿",
        "effects": {
            "快乐": 1,
            "财富": 8,
        },
    },
    {
        "text": "兼职店员",
        "effects": {
            "人脉": 1,
            "财富": 12,
        },
    },
]
