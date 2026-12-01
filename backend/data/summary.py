# ============================================================
# 人生总结生成器
# ============================================================

def generate_life_summary(player):
    name = player.get("name", "你")
    age = player.get("年龄", 0)
    # 飞升/交融结局不是“死亡”。待定交融结局在角色死亡时同样会被
    # determine_ending 采用，因此这里也要覆盖 pending 且未被拒绝的情况。
    _fusion_pending = (player.get("pending_fusion_ending")
                       and not player.get("fusion_ending_declined", False))
    if player.get("ascension_chosen") or player.get("fusion_ending_chosen") or _fusion_pending:
        parts = [f"{name}在{age}岁完成了此生的终极蜕变，踏入超凡之境。"]
    else:
        parts = [f"{name}的一生走到了尽头，享年{age}岁。"]
    
    if age >= 100: parts.append("你见证了整整一个世纪的变迁，是真正的世纪老人。")
    elif age >= 90: parts.append("你度过了漫长的九十余载人生，积累了丰厚的人生智慧。")
    elif age >= 80: parts.append("你走过了八十年的风雨历程，留下了许多珍贵的回忆。")
    elif age >= 70: parts.append("你活过了古稀之年，人生经历丰富多彩。")
    elif age >= 60: parts.append("你度过了花甲之年，体验了人生的酸甜苦辣。")
    elif age >= 50: parts.append("你走过了知天命之年，对自己的人生有了深刻的理解。")
    elif age >= 40: parts.append("你度过了不惑之年，在人生的道路上有过欢笑也有过泪水。")
    elif age >= 30: parts.append("你走过了而立之年，虽然生命短暂但也活出了自己的精彩。")
    elif age >= 18: parts.append("你的人生刚刚开始就匆匆结束，令人扼腕叹息。")
    else: parts.append("你还没来得及好好看看这个世界就离开了。")
    
    career = player.get("当前职业", "")
    wealth = player.get("财富", 0)
    if career: parts.append(f"你曾从事{career}工作，在职场上留下了自己的印记。")
    if wealth >= 10000: parts.append(f"你积累了巨额的财富（{wealth}），可谓富可敌国。")
    elif wealth >= 1000: parts.append(f"你积累了可观的财富（{wealth}），生活富足。")
    elif wealth >= 200: parts.append(f"你拥有一定的财富（{wealth}），生活安稳。")
    elif wealth < 0: parts.append("你背负着债务离开人世，令人唏嘘。")
    
    has_spouse = player.get("有配偶", False)
    has_child = player.get("有孩子", False)
    children = player.get("孩子数量", 0)
    if has_spouse and has_child: parts.append(f"你拥有一个幸福的家庭，与伴侣相濡以沫，育有{children}个孩子。")
    elif has_spouse: parts.append("你找到了人生的伴侣，相互扶持走过了人生路。")
    elif has_child: parts.append(f"你育有{children}个孩子，他们是你生命的延续。")
    else: parts.append("你独自走完了一生，没有组建自己的家庭。")
    
    morality = player.get("道德", 0)
    if morality >= 80: parts.append("你一生行善积德，堪称圣人，被世人铭记。")
    elif morality <= -50: parts.append("你为达目的不择手段，留下了恶名。")
    
    main_sys = player.get("main_system")
    systems = player.get("hidden_systems", {})
    if main_sys:
        sys_names = {"cultivation": "修仙", "vampire": "血族", "beast": "兽化", "mech": "机械", "spirit": "通灵", "art": "艺术", "magic": "魔法", "psychic": "异能", "faith": "信仰"}
        sn = sys_names.get(main_sys, main_sys)
        realm = systems.get(main_sys, {}).get("realm", 0)
        if realm >= 9: parts.append(f"你在{sn}之道上达到了登峰造极的境界，成为了传说。")
        elif realm >= 5: parts.append(f"你在{sn}领域取得了非凡的成就。")
        elif realm >= 1: parts.append(f"你窥探到了{sn}的奥秘。")
    
    ts = max(0, player.get("体力",0)) + max(0, player.get("智力",0)) + max(0, player.get("魅力",0)) + max(0, player.get("财富",0)) // 10 + max(0, player.get("快乐",0)) + max(0, player.get("健康",0))
    if ts >= 800: parts.append("你的一生堪称完美，是真正的人生赢家。")
    elif ts >= 500: parts.append("你的人生丰富多彩，没有虚度光阴。")
    elif ts >= 300: parts.append("你的人生有起有落，但总的来说是充实而有意义的。")
    else: parts.append("你的人生或许平凡，但平凡中也有属于自己的光芒。")
    
    return "".join(parts)
