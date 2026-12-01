# ============================================================
# 九大体系数据 - 属性体系模块
# ============================================================

SYSTEM_DEFINITIONS = {
    "cultivation": {
        "name": "修仙·超脱",
        "main_attr": "智力",
        "secondary_attr": "意志力",
        "weakness_attr": "人脉",
        "resource_key": "灵力值",
        "resource_name": "灵力值"
    },
    "vampire": {
        "name": "血族觉醒",
        "main_attr": "魅力",
        "secondary_attr": "体力",
        "weakness_attr": "道德",
        "resource_key": "血渴值",
        "resource_name": "血渴值"
    },
    "beast": {
        "name": "兽化变体",
        "main_attr": "体力",
        "secondary_attr": "健康",
        "weakness_attr": "智力",
        "resource_key": "兽化值",
        "resource_name": "兽化值"
    },
    "mech": {
        "name": "机械飞升",
        "main_attr": "智力",
        "secondary_attr": "财富",
        "weakness_attr": "魅力",
        "resource_key": "机械度",
        "resource_name": "机械度"
    },
    "spirit": {
        "name": "通灵·冥界",
        "main_attr": "意志力",
        "secondary_attr": "智力",
        "weakness_attr": "快乐",
        "resource_key": "灵能值",
        "resource_name": "灵能"
    },
    "art": {
        "name": "艺术通神",
        "main_attr": "魅力",
        "secondary_attr": "快乐",
        "weakness_attr": "财富",
        "resource_key": "神性",
        "resource_name": "神性"
    },
    "magic": {
        "name": "魔法奥秘",
        "main_attr": "智力",
        "secondary_attr": "魅力",
        "weakness_attr": "体力",
        "resource_key": "魔力值",
        "resource_name": "魔力"
    },
    "psychic": {
        "name": "异能觉醒",
        "main_attr": "意志力",
        "secondary_attr": "健康",
        "resource_key": "异能值",
        "resource_name": "异能值"
    },
    "faith": {
        "name": "信仰·神性",
        "main_attr": "道德",
        "secondary_attr": "魅力",
        "resource_key": "信仰力",
        "resource_name": "信仰力"
    },
}

def get_system_main_attr(system_id):
    s = SYSTEM_DEFINITIONS.get(system_id)
    return s["main_attr"] if s else None

def get_system_secondary_attr(system_id):
    s = SYSTEM_DEFINITIONS.get(system_id)
    return s["secondary_attr"] if s else None





def update_system_resource(player):
    """更新体系资源值 - 基于核心属性计算（已有资源不覆盖）"""
    main = player.get("main_system")
    if not main:
        return
    
    s = SYSTEM_DEFINITIONS.get(main)
    if not s:
        return
    
    main_attr = player.get(s["main_attr"], 50)
    sec_attr = player.get(s["secondary_attr"], 50)
    res_key = s["resource_key"]
    if res_key in player:
        return
    
    # 资源值 = 主属性 * 0.6 + 次属性 * 0.4
    resource_value = int(main_attr * 0.6 + sec_attr * 0.4)
    player[res_key] = resource_value

def update_system_resources(player):
    """更新系统资源：根据体系类型更新相应的资源值"""
    update_system_resource(player)
    systems = player.get("hidden_systems", {})
    for sys_id, sys_data in systems.items():
        if sys_id in SYSTEM_DEFINITIONS:
            main_attr = get_system_main_attr(sys_id)
            base = player.get(main_attr, 50)
            sys_data["resources"] = max(0, min(9999, int(base * 1.5 + sys_data.get("realm", 0) * 50)))

def calculate_energy(player):
    """计算通用精力值 - 对非体系玩家也适用"""
    return int(
        player.get("体力", 50) * 0.3 +
        player.get("健康", 50) * 0.3 +
        player.get("意志力", 50) * 0.2 +
        player.get("快乐", 50) * 0.2
    )
