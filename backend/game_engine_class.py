# ============================================================
# GameEngine 类 - 游戏主引擎
# ============================================================
from game_engine_base import *
from career_data import CAREER_PATHS, CAREER_PATH_NAMES, CAREER_EVENTS, PART_TIME_JOBS, calc_derived_stats
from fusion_data import get_eligible_fusion_events, apply_fusion_bonus, get_fusion_income_mult, check_fusion_ending, FUSION_ENDINGS
import copy
import random


def _deep_merge(dst, src):
    """递归合并字典，用于 hidden_systems 这类嵌套状态的效果。"""
    for key, value in src.items():
        if isinstance(value, dict) and isinstance(dst.get(key), dict):
            _deep_merge(dst[key], value)
        else:
            dst[key] = value
    return dst


class GameEngine:
    def __init__(self, player_data=None):
        if player_data: self.player = player_data
        else: self.player = create_player("玩家")
        self._current_event = None
        self._side_events = []

    # ---- 事件冷却：同一事件在窗口期内不重复下发 ----
    COOLDOWN_NORMAL = 10
    COOLDOWN_HIDDEN = 8
    COOLDOWN_CAREER = 6
    COOLDOWN_REPEATABLE = 3

    def _cooldown_span(self, event):
        tags = event.get("tags") or []
        if "high_realm" in tags:
            return 10
        if "repeatable" in tags:
            return self.COOLDOWN_REPEATABLE
        if "hidden" in tags:
            return self.COOLDOWN_HIDDEN
        if "career" in tags or "fusion" in tags:
            return self.COOLDOWN_CAREER
        return self.COOLDOWN_NORMAL

    def is_event_cooling(self, event, age=None, span=None):
        """该事件是否仍处于冷却期"""
        eid = event.get("id") if isinstance(event, dict) else event
        if not eid:
            return False
        last = (self.player.get("_event_cooldown") or {}).get(eid)
        if last is None:
            return False
        age = self.player.get("年龄", 0) if age is None else age
        if span is None:
            span = self._cooldown_span(event)
        return age - last < span

    def mark_event_used(self, event, age=None):
        """记录事件最近一次下发年龄"""
        eid = event.get("id") if isinstance(event, dict) else event
        if not eid:
            return
        age = self.player.get("年龄", 0) if age is None else age
        self.player.setdefault("_event_cooldown", {})[eid] = age

    def start_new_game(self, name="玩家", talents_list=None, playthrough_stats=None):
        self.player = create_player(name)

        if playthrough_stats:
            from game_engine_base import apply_ng_bonus
            apply_ng_bonus(self.player, playthrough_stats)
        from data.talents import get_random_talents
        # Calculate playthrough count from stats
        _pt = 0
        if playthrough_stats:
            _pt = playthrough_stats.get('累计重开次数', playthrough_stats.get('playthrough', 0))
        try:
            _pt = max(0, int(_pt))
        except (TypeError, ValueError):
            _pt = 0
        _pt = min(_pt, 999)
        self.player['重开次数'] = _pt
        self.player['累计重开次数'] = _pt
        if talents_list:
            apply_talents(self.player, talents_list)
        else:
            t = get_random_talents(2, playthrough=_pt)
            apply_talents(self.player, t)
        self._current_event = None
        self._side_events = []
        self.player["出生事件已触发"] = False
        from data.systems import update_system_resources, calculate_energy
        update_system_resources(self.player)
        self.player["精力"] = calculate_energy(self.player)
        return self.player

    def _random_birth_event(self, variant_index=None):
        """生成出生事件变体 - 每局游戏第一次事件"""
        variants = [
            {
                "id": "birth_01",
                "title": "🌟 降生",
                "desc": "伴随着一声响亮的啼哭，你来到了这个世界。护士阿姨笑着说：'是个健康的宝宝！'",
                "tags": ["birth", "life"],
                "choices": [
                    {"text": "哇哇大哭，宣告到来", "effects": {"体力": 5, "健康": 5}},
                    {"text": "安静地睁开眼睛", "effects": {"智力": 3, "魅力": 3}},
                    {"text": "紧紧握住妈妈的手指", "effects": {"意志力": 5, "人脉": 5}}
                ]
            },
            {
                "id": "birth_02",
                "title": "🌅 黎明初生",
                "desc": "黎明时分，第一缕阳光照进产房，你迎着晨光出生了。接生医生惊叹：'这孩子挑了个好时辰！'",
                "tags": ["birth", "life"],
                "choices": [
                    {"text": "迎着阳光微笑", "effects": {"快乐": 8, "魅力": 5}},
                    {"text": "好奇地打量世界", "effects": {"智力": 5, "意志力": 3}},
                    {"text": "舒舒服服地睡着了", "effects": {"体力": 5, "健康": 3}}
                ]
            },
            {
                "id": "birth_03",
                "title": "🎆 午夜星辰",
                "desc": "深夜，产房外的星空格外璀璨。你仿佛带着星辰之力，在午夜时分降临人间。",
                "tags": ["birth", "life"],
                "choices": [
                    {"text": "对星空眨眨眼", "effects": {"运气": 5, "魅力": 3}},
                    {"text": "用力蹬蹬小腿", "effects": {"体力": 5, "意志力": 5}},
                    {"text": "安静地聆听心跳声", "effects": {"智力": 3, "健康": 3}}
                ]
            },
            {
                "id": "birth_04",
                "title": "🌸 春暖花开",
                "desc": "春天来了，窗外桃花盛开。在鸟语花香中，你来到了这个世界，一切都是那么美好。",
                "tags": ["birth", "life"],
                "choices": [
                    {"text": "高兴地手舞足蹈", "effects": {"快乐": 8, "魅力": 3}},
                    {"text": "好奇地看着花瓣", "effects": {"智力": 5, "运气": 3}},
                    {"text": "在花香中安睡", "effects": {"健康": 5, "体力": 3}}
                ]
            },
            {
                "id": "birth_05",
                "title": "⛈️ 风雨中诞生",
                "desc": "雷雨交加的夜晚，你伴随着雷鸣闪电降生。接生医生擦了把汗：'真是一个顽强的小家伙！'",
                "tags": ["birth", "life"],
                "choices": [
                    {"text": "不畏惧地大声哭喊", "effects": {"意志力": 8, "体力": 5}},
                    {"text": "顽强地握住拳头", "effects": {"健康": 5, "意志力": 5}},
                    {"text": "在雷声中安心吃奶", "effects": {"快乐": 5, "健康": 3}}
                ]
            },
            {
                "id": "birth_06",
                "title": "❄️ 冰雪聪明",
                "desc": "冬日的第一场雪中，你出生了。窗外的雪花静静飘落，洁白无瑕，你睁着明亮的眼睛看着这个世界。",
                "tags": ["birth", "life"],
                "choices": [
                    {"text": "好奇地看着雪花", "effects": {"智力": 8, "魅力": 5}},
                    {"text": "在暖炉旁安心躺着", "effects": {"健康": 5, "体力": 3}},
                    {"text": "对着家人咯咯笑", "effects": {"快乐": 5, "人脉": 5}}
                ]
            },
        ]
        if not isinstance(variant_index, int):
            variant_index = self.player.get("_pending_birth_index")
        if not isinstance(variant_index, int) or not 0 <= variant_index < len(variants):
            variant_index = random.randrange(len(variants))
            self.player["_pending_birth_index"] = variant_index
        return variants[variant_index]

    def pick_hidden_event(self, age, exclude):
        """从隐藏事件池中选一个可触发的"""
        from data.events import (HIDDEN_EVENTS, check_event_requirements,
                                 realm_tier_matches)
        from game_engine_base import get_event_system, check_hidden_triggers
        # 全局体系触发判定：一半人生可觉醒体系，另一半保持纯凡人路线
        if not self.player.get("main_system") and "_系统骰子" not in self.player:
            self.player["_系统骰子"] = random.random() < 0.50  # 50%概率可触发体系
        if not self.player.get("main_system") and not self.player.get("_系统骰子", True):
            return None
        pool = []

        for e in HIDDEN_EVENTS:
            eid = e.get("id", "")
            if eid in exclude and "repeatable" not in (e.get("tags") or []):
                continue
            # M3: 未触发体系时，需智力或魅力≥30才有资格触发
            if not self.player.get("main_system"):
                if self.player.get("智力", 50) < 25 and self.player.get("魅力", 50) < 25:
                    continue
            min_a = e.get("min_age", 0)
            max_a = e.get("max_age", 200)
            if not (min_a <= age <= max_a): continue
            _completed = set(self.player.get("completed_events", [])) | set(self.player.get("已见过事件ID", []))
            if not check_event_requirements(e, self.player, _completed):
                continue
            if not realm_tier_matches(e, self.player):
                continue
            if self.is_event_cooling(e, age):
                continue
            if not check_hidden_triggers(self.player, eid, 0): continue
            if self.player.get('switch_cooldown'):
                ev_sys = get_event_system(eid)
                if ev_sys and ev_sys == self.player.get('secondary_system'):
                    continue
            pool.append(e)
        if not pool:
            return None
        # 已锁定体系：每回合 40% 放行，避免体系事件在开局数年内被一次性抽空
        if self.player.get("main_system") and random.random() > 0.40:
            return None

        best_sys = self.player.get("main_system")
        if not best_sys:
            # 未锁定：按体系归一化权重，让九个体系的觉醒机会均等
            sys_totals = {}
            for e in pool:
                _s = get_event_system(e.get("id", "")) or "_other"
                sys_totals[_s] = sys_totals.get(_s, 0.0) + e.get("weight", 5)
            weights = []
            for e in pool:
                _s = get_event_system(e.get("id", "")) or "_other"
                w = e.get("weight", 5) / max(sys_totals.get(_s, 1.0), 1e-6)
                weights.append(w)
        else:
            weights = []
            for e in pool:
                w = e.get("weight", 5)
                if get_event_system(e.get("id", "")) == best_sys:
                    w *= 3
                weights.append(w)
        return random.choices(pool, weights=weights, k=1)[0]

    # 高境界体系模板：同一模板整轮只用一次；全部用过后需间隔 15 年才可复用最久未用者
    SYSTEM_ICONS = {"cultivation": "永生", "vampire": "血族", "beast": "兽化",
                    "mech": "机械", "spirit": "通灵", "art": "艺术",
                    "magic": "魔法", "psychic": "异能", "faith": "信仰"}

    def _pick_system_fallback(self, main_sys, sys_data, age):
        if not main_sys:
            return None
        from data.events import SYSTEM_FALLBACK_TEMPLATES
        from content.loader import render_system_fallbacks
        sys_name = sys_data.get("name", main_sys)
        icon = self.SYSTEM_ICONS.get(main_sys, "🌟")
        realm_now = sys_data.get("realm", 5)
        prog_scale = 20 + max(0, realm_now - 5) * 8
        events = render_system_fallbacks(
            SYSTEM_FALLBACK_TEMPLATES, main_sys, icon, sys_name, prog_scale)
        if not events:
            return None
        used = self.player.get("_fallback_used") or {}
        fresh = [e for e in events if e.get("id") not in used]
        if fresh:
            return copy.deepcopy(random.choice(fresh))
        reusable = [e for e in events
                    if age - used.get(e.get("id"), -9999) >= 15]
        if not reusable:
            return None
        oldest = min(reusable, key=lambda e: used.get(e.get("id"), -9999))
        return copy.deepcopy(oldest)

    def _should_trigger_hidden(self, age, hidden_event):
        # Check if a hidden event should trigger
        if not hidden_event or not isinstance(hidden_event, dict):
            return False
        eid = hidden_event.get("id", "")
        if not eid:
            return False
        from game_engine_base import check_hidden_triggers
        from data.events import check_event_requirements, realm_tier_matches
        try:
            min_a = hidden_event.get("min_age", 0)
            max_a = hidden_event.get("max_age", 200)
            if age < min_a or age > max_a:
                return False
            if eid in self.player.get("completed_events", []):
                return False
            _completed = set(self.player.get("completed_events", [])) | set(self.player.get("已见过事件ID", []))
            if not check_event_requirements(hidden_event, self.player, _completed):
                return False
            if not realm_tier_matches(hidden_event, self.player):
                return False
            result = check_hidden_triggers(self.player, eid, 0)
            if not result:
                return False
            return True
        except Exception:
            import random
            return random.random() < 0.3


    def get_event(self):
        """获取主要事件"""
        from data.events import get_random_event
        if not self.player.get("存活", True):
            return None
        age = self.player.get("年龄", 0)
        luck = self.player.get("运气", 50)
        completed_events = set(self.player.get("completed_events", [])) | set(self.player.get("已见过事件ID", []))
        exclude = set(completed_events)
        first_time_played = set(self.player.get("已触发首次事件ID", []))
        
        # 出生事件 - 每局游戏第一次事件
        if age == 0 and not self.player.get("出生事件已触发", False):
            # 首次生成时固定变体，刷新页面不会重摇出生剧本。
            birth_event = self._random_birth_event()
            self._current_event = birth_event
            return birth_event

        # 出生后的第二个固定事件：百天（0 岁第 2 季度）
        if (age == 0 and self.player.get("季度", 1) == 2
                and "baby_fullmoon" not in completed_events):
            from data.events import get_event_by_id
            _baby = get_event_by_id("baby_fullmoon")
            if _baby:
                self._current_event = _baby
                return _baby

        # 特定年龄固定事件（内容层：backend/content/stage_events.json）
        from data.events import STAGE_EVENTS
        stage_events = STAGE_EVENTS
        # Track triggered stage events to prevent repeats
        if '已触发阶段事件' not in self.player:
            self.player['已触发阶段事件'] = []
        main_event = None
        if age == 22 and age not in self.player.get("已触发阶段事件", []):
            main_event = self._generate_graduation_event()
            main_event["id"] = f"stage_{age}"
        elif age in stage_events and age not in self.player.get("已触发阶段事件", []):
            main_event = copy.deepcopy(stage_events[age])
            main_event["id"] = f"stage_{age}"
        else:
            # 事件链到期：呈现 3~5 年前选择所解锁的后续事件
            _due_chains = [c for c in (self.player.get("pending_chains") or [])
                           if age >= c.get("due_age", 9999)
                           and c.get("next_event") not in exclude]
            if _due_chains:
                from data.events import get_event_by_id
                _chain_ev = get_event_by_id(_due_chains[0].get("next_event", ""))
                if _chain_ev:
                    self._current_event = _chain_ev
                    return _chain_ev
            # Check for career+system fusion ending (both maxed)
            # 必须先于飞升判定：双修玩家拒绝交融后仍可在下一回合选择飞升；
            # 若先判定飞升，拒绝飞升会把境界降回 8，导致交融事件永远不可达。
            _fusion_career = self.player.get("当前职业路径", "")
            _fusion_career_key = _fusion_career + "等级"
            _fusion_realm = 0
            _fusion_sys = self.player.get("main_system", "")
            if _fusion_sys:
                _fusion_realm = self.player.get("hidden_systems", {}).get(_fusion_sys, {}).get("realm", 0)
            if (_fusion_career and _fusion_sys and _fusion_realm >= 9
                    and self.player.get(_fusion_career_key, 0) >= 6
                    and not self.player.get("fusion_ending_chosen")
                    and not self.player.get("fusion_ending_declined", False)):
                fusion_ending_event = self._generate_fusion_ending_event(_fusion_career, _fusion_sys)
                if fusion_ending_event:
                    self.player["fusion_ending_available"] = True
                    self._current_event = fusion_ending_event
                    return fusion_ending_event
            # Check for max realm (9) ascension - triggers system ending
            _asc_main = self.player.get("main_system")
            if _asc_main and not self.player.get("ascension_chosen"):
                _asc_data = self.player.get("hidden_systems", {}).get(_asc_main, {})
                if _asc_data.get("realm", 0) >= 9 and self.player.get("年龄", 0) >= 45:
                    ascension_event = self._generate_ascension_event(_asc_main)
                    if ascension_event:
                        self._current_event = ascension_event
                        return ascension_event
            
            # ---- 统一事件管道：体系 → 职业 → 交融 → 兼职 → 考研 → 普通 ----
            main_sys = self.player.get("main_system")
            sys_data = {}
            high_realm = False
            if main_sys:
                sys_data = self.player.get("hidden_systems", {}).get(main_sys, {})
                high_realm = sys_data.get("realm", 0) >= 5

            # 体系事件（高境界保留 50% 触发占比，避免属性只增不减）
            hidden_event = self.pick_hidden_event(age, exclude)
            if hidden_event and (not high_realm or random.random() < 0.3):
                if self._should_trigger_hidden(age, hidden_event):
                    main_event = hidden_event

            if not main_event:
                # 职业事件（按等级解锁、排除已见、6 年冷却）
                career_path = self.player.get("当前职业路径", "")
                if career_path and career_path in CAREER_PATH_NAMES:
                    eligible_events = [e for e in CAREER_EVENTS
                                       if e["path"] == career_path
                                       and self.player.get(career_path + "等级", 0) >= e.get("min_level", 0)
                                       and e.get("id") not in exclude
                                       and not self.is_event_cooling(e, age, span=self.COOLDOWN_CAREER)]
                    if eligible_events and random.random() < 0.25:
                        main_event = copy.deepcopy(random.choice(eligible_events))
                        main_event["tags"] = ["career"]
                # 交融事件（职业+体系）
                if not main_event and career_path:
                    if main_sys:
                        eligible_fusion = [e for e in get_eligible_fusion_events(self.player, career_path, main_sys)
                                           if e.get("id") not in exclude
                                           and not self.is_event_cooling(e, age, span=self.COOLDOWN_CAREER)]
                        if eligible_fusion and random.random() < 0.35:
                            main_event = copy.deepcopy(random.choice(eligible_fusion))
                            main_event["tags"] = ["fusion"]
                if not career_path and self.player.get("兼职中", False) and random.random() < 0.4:
                    pt = random.choice(PART_TIME_JOBS)
                    choices = [{"text": "继续努力", "effects": dict(pt["effects"])}, {"text": "关注正式工作机会", "effects": {"人脉": 1}}]
                    # 兼职满一年后出现转正选项；转正行业按派生属性取最匹配的一条
                    if self.player.get("兼职转正机会", False):
                        _derived = calc_derived_stats(self.player)
                        _best_path = max(
                            ("科技", "商业", "创意", "公务员"),
                            key=lambda _p: _derived.get(CAREER_PATHS[_p]["main_derived"], 0),
                        )
                        _best_data = CAREER_PATHS[_best_path]
                        choices.append({
                            "text": f"✨ 争取转正（{_best_path}）",
                            "effects": {
                                "当前职业路径": _best_path,
                                _best_path + "等级": 0,
                                "当前职业": _best_data["levels"][0]["title"],
                                "最高职业等级": 0,
                                "最高职业路径": _best_path,
                                "兼职中": False,
                                "兼职类型": "",
                                "兼职转正机会": False,
                                "职业声望": 2,
                            },
                        })
                    main_event = {"id": "parttime_work", "title": f"💼 兼职：{pt["text"]}", "desc": f"你继续做着{pt["text"]}的工作，虽然不算正式职业，但也能维持生活。", "choices": choices}
                # 考研毕业后职业选择（待选择职业 由毕业事件的“考研深造”写入）
                if self.player.get("待选择职业", False) and 25 <= age <= 30 and "待选择职业" not in self.player.get("已触发阶段事件", []):
                    career_choices = []
                    for pname in ["科技","商业","创意","公务员"]:
                        path = CAREER_PATHS[pname]
                        career_choices.append({"text": f"进入{pname}行业", "effects": {"当前职业路径": pname, pname+"等级": 0, "当前职业": path["levels"][0]["title"], "最高职业等级": 0, "最高职业路径": pname, "待选择职业": False, "职业声望": 2}})
                    career_choices.append({"text": "继续自由发展", "effects": {"待选择职业": False, "智力": 1, "人脉": 1}})
                    for _c in career_choices:
                        _c["effects"].update({"考研完成": True, "考研中": False})
                    main_event = {"id": "post_exam_career", "title": "🎓 研究生毕业·职业方向", "desc": "研究生毕业了，你拥有更高的学历和更广的视野，现在选择你的职业道路吧。", "choices": career_choices}
                if not main_event:
                    main_event = get_random_event(age, luck, exclude, event_type="major", first_time_only_ids=first_time_played, completed_events=completed_events, player=self.player)

            # 高境界兜底：仅当真实事件池给不出内容时启用；模板整轮用尽后不再重复
            if high_realm and (not main_event or main_event.get("id") == "fb"):
                fb = self._pick_system_fallback(main_sys, sys_data, age)
                if fb:
                    self.player.setdefault("_fallback_used", {})[fb["id"]] = age
                    main_event = fb

        if main_event and main_event.get("choices"):
            main_event["_actual_effects"] = [ch.get("effects", {}) for ch in main_event["choices"]]
        self._current_event = main_event
        return main_event


    def _generate_graduation_event(self):
        """22岁毕业动态事件 - 根据玩家属性显示可选路线"""
        derived = calc_derived_stats(self.player)
        choices = []
        valid_routes = []
        for pname in CAREER_PATH_NAMES:
            path = CAREER_PATHS[pname]
            lv0 = path["levels"][0]
            main_val = derived.get(path["main_derived"], 0)
            sub_val = derived.get(path["sub_attr"], self.player.get(path["sub_attr"], 0))
            # Apply random offset to requirements for variety
            rand_offset = random.randint(-5, 5)
            adj_main_need = lv0["main_need"] + rand_offset
            adj_sub_need = lv0["sub_need"] + rand_offset
            can_enter = main_val >= adj_main_need and sub_val >= adj_sub_need
            gap_parts = []
            # 判定使用的是加入随机偏移后的门槛，提示也必须使用同一组门槛，
            # 否则会出现“条件不足：”后面没有任何缺口说明的空文本。
            if main_val < adj_main_need:
                gap_parts.append(f"{path["main_derived"]}差{adj_main_need-main_val}点")
            if sub_val < adj_sub_need:
                gap_parts.append(f"{path["sub_attr"]}差{adj_sub_need-sub_val}点")
            if can_enter:
                # Weighted by main_val + sub_val + large random jitter (-20 to +20)
                _weight = main_val + sub_val + random.randint(-20, 20)
                # Bonus weight for under-selected routes to improve diversity
                if pname in ["公务员","创业"]:
                    _weight += 30
                valid_routes.append((_weight, pname, path, lv0))
            else:
                choices.append({"text": f"{pname}路线（条件不足：{'、'.join(gap_parts)}）", "effects": {}, "disabled": True})
        # Sort valid routes by weight descending so best-matched route appears first
        valid_routes.sort(key=lambda x: -x[0])
        for _w, pname, path, lv0 in valid_routes:
            choices.append({"text": f"{path["icon"]} 入职{path["levels"][0]["title"]}（{pname}路线）", "effects": {"当前职业": path["levels"][0]["title"], "当前职业路径": pname, pname + "等级": 0, "最高职业等级": 0, "最高职业路径": pname, "职业声望": 3}})
        _has_valid_route = any(isinstance(c.get("effects"), dict) and len(c["effects"]) > 0 for c in choices)
        if not _has_valid_route:
            choices.append({"text": "💼 先就业再转行", "effects": {"当前职业": "自由职业者", "职业声望": 1, "当前职业路径": "科技", "科技等级": 0}})
        if self.player.get("意志力", 0) >= 60:
            choices.append({"text": "🚀 自主创业", "effects": {"当前职业": "个体户", "当前职业路径": "创业", "创业等级": 0, "创业次数": 1, "意志力": 3}})
        choices.append({"text": "📚 考研深造", "effects": {"智力": 2, "学历": 1, "考研中": True, "待选择职业": True}})
        choices.append({"text": "💼 先做兼职过渡", "effects": {"兼职中": True}})
        return {
            "id": "graduation_22",
            "title": "🎓 大学毕业",
            "desc": "大学时光转瞬即逝，你站在了人生的十字路口——根据你的能力，有多条道路可选。",
            "choices": choices
        }

    def make_choice(self, choice_idx):
        """处理事件选择"""
        event = self._current_event
        if not event or not isinstance(choice_idx, int) or choice_idx < 0 or choice_idx >= len(event.get("choices", [])):
            return {"error": "无效选择"}
        choice = event["choices"][choice_idx]
        # Fix 1: 禁止选择条件不足的路线
        if choice.get("disabled", False):
            return {"error": "条件不足：请选择其他路线", "disabled": True}
        # Fix 3: 防止死亡后继续操作
        if not self.player.get("存活", True):
            return {"error": "你已经不在人世了"}
        eid = event.get("id", "")
        # 冷却登记：事件被实际消费时记录年龄
        self.mark_event_used(event)
        effects = dict(choice.get("effects", {}))
        # “转行”不是数值效果，而是在引擎层切换到另一条职业路线。
        # 这样 career_history 才能记录真实的多路线经历，成就也可达。
        if effects.pop("转行", False):
            _current_path = self.player.get("当前职业路径", "")
            _candidates = [p for p in CAREER_PATH_NAMES if p != _current_path]
            if _candidates:
                _new_path = random.choice(_candidates)
                _new_data = CAREER_PATHS[_new_path]
                effects.update({
                    "当前职业路径": _new_path,
                    _new_path + "等级": 0,
                    "当前职业": _new_data["levels"][0]["title"],
                })
        # 事件链：选项写入 flag，并登记 3~5 年后的后续事件
        _flags = list(choice.get("set_flags") or [])
        if choice.get("flag"):
            _flags.append(choice["flag"])
        for _flag in _flags:
            self.player.setdefault("flags", {})[_flag] = True
        _chain = choice.get("chain")
        if isinstance(_chain, dict) and _chain.get("next_event"):
            _cid = _chain["next_event"]
            _pending = self.player.setdefault("pending_chains", [])
            if all(c.get("next_event") != _cid for c in _pending):
                _pending.append({
                    "next_event": _cid,
                    "due_age": self.player.get("年龄", 0) + int(_chain.get("delay_years", 3)),
                    "flag": _chain.get("flag", ""),
                })
        # Career: old 当前职业 rank - only when NO career path active
        if not self.player.get("当前职业路径", ""):
            _career_rank = {"":0,"实习生":1,"学徒":1,"初级职员":2,"项目助理":2,"执行专员":2,"斜杠青年":2,"兼职达人":2,"自由职业者":3,"中级专员":3,"资深员工":3,"高级专家":4,"资深顾问":4,"技术骨干":4,"团队组长":4,"部门主管":5,"经理":5,"创业者":5,"企业主":6,"总监":6}
            if "当前职业" in effects:
                self.player["当前职业"] = effects["当前职业"]
                old_h = self.player.get("最高职业", "")
                if _career_rank.get(effects["当前职业"], 0) > _career_rank.get(old_h, 0):
                    self.player["最高职业"] = effects["当前职业"]
        # Track 交融事件触发
        if event.get("tags") and "fusion" in event.get("tags", []):
            self.player["已触发交融事件"] = True
            fusion_list = self.player.get("已触发交融事件列表", [])
            eid = event.get("id", "")
            if eid not in fusion_list:
                fusion_list.append(eid)
            self.player["已触发交融事件列表"] = fusion_list
        # Track 最高职业等级/路径 from effects
        for _attr in list(effects.keys()):
            if _attr.endswith("等级") and _attr not in ["学历","科技等级_quarters"]:
                _lv = effects[_attr]
                if isinstance(_lv, (int, float)):
                    self.player["最高职业等级"] = max(self.player.get("最高职业等级", 0), int(_lv))
            if _attr == "当前职业路径" and effects[_attr]:
                self.player["最高职业路径"] = effects[_attr]
        # 境界体力/健康保护：每境保底5点，防止事件叠加致死
        _ms = self.player.get("main_system")
        if _ms:
            _sysd = self.player.get("hidden_systems", {}).get(_ms, {})
            _r = _sysd.get("realm", 0)
            if _r > 0:
                self.player["体力"] = max(_r * 5, self.player.get("体力", 50))
                self.player["健康"] = max(_r * 5, self.player.get("健康", 50))
        result_log = {
            "事件": event["title"],
            "年龄": self.player["年龄"],
            "季度": self.player.get("季度", 0),
            "选择": choice["text"],
            "效果": {}
        }
        _wealth_before = self.player.get("财富", 0)
        _morality_before = self.player.get("道德", 0)
        for attr, val in effects.items():
            if attr in ["当前职业", "最高职业"]:
                continue
            current_val = self.player.get(attr, 50)
            if isinstance(val, bool):
                # bool 是 int 的子类；若不单独处理，False 会被当成 0 相加，
                # 导致“清除标记”的选项永远清不掉。
                self.player[attr] = val
            elif isinstance(val, (int, float)):
                if attr == "年龄":
                    # 事件中的年龄增减（沉睡、返老还童等）同样要落在合法区间，
                    # 否则会出现负数年龄或越过 500 岁的状态。
                    self.player[attr] = max(0, min(500, int(current_val + val)))
                elif attr.endswith("等级") and attr not in ["学历等级","最高职业等级"]:
                    self.player[attr] = max(0, val)
                else:
                    self.player[attr] = max(0, current_val + val)
            elif isinstance(val, dict) and isinstance(current_val, dict):
                self.player[attr] = _deep_merge(current_val, val)
            else:
                self.player[attr] = val
            result_log["效果"][attr] = val

        # ---- 人生轨迹统计：让结局/称号/成就读取真实发生过的行为 ----
        _wealth_delta = self.player.get("财富", 0) - _wealth_before
        if _wealth_delta:
            self.player["累计财富波动"] = self.player.get("累计财富波动", 0) + abs(_wealth_delta)
            self.player["财富波动"] = self.player.get("财富波动", 0) + _wealth_delta
        _moral_delta = self.player.get("道德", 0) - _morality_before
        if _moral_delta:
            self.player["业力总分"] = self.player.get("业力总分", 0) + _moral_delta
            if _moral_delta < 0:
                self.player["恶业"] = self.player.get("恶业", 0) + _moral_delta

        _choice_text = choice.get("text", "")
        _help_keywords = ("帮助", "救", "捐", "志愿", "扶", "照顾", "慈善", "分享", "让座")
        if any(k in _choice_text or k in event.get("title", "") for k in _help_keywords):
            self.player["帮助次数"] = self.player.get("帮助次数", 0) + 1

        _social_gain = 0
        for _social_attr in ("人脉", "魅力"):
            _v = effects.get(_social_attr, 0)
            if isinstance(_v, (int, float)) and not isinstance(_v, bool):
                _social_gain += max(0, int(_v))
        if _social_gain:
            self.player["外向_内向"] = min(100, self.player.get("外向_内向", 0) + min(3, _social_gain))
        elif any(k in _choice_text for k in ("独自", "安静", "回避", "一个人", "拒绝")):
            self.player["外向_内向"] = max(-100, self.player.get("外向_内向", 0) - 1)

        _tags = event.get("tags") or []
        if "danger" in _tags or "adventure" in _tags or any(k in _choice_text for k in ("冒险", "挑战", "闯", "探索")):
            self.player["冒险_保守"] = min(100, self.player.get("冒险_保守", 0) + 1)
        elif any(k in _choice_text for k in ("稳妥", "保守", "放弃", "回避")):
            self.player["冒险_保守"] = max(-100, self.player.get("冒险_保守", 0) - 1)

        _reason_gain = effects.get("智力", 0)
        if isinstance(_reason_gain, (int, float)) and not isinstance(_reason_gain, bool) and _reason_gain > 0:
            self.player["理性_感性"] = min(100, self.player.get("理性_感性", 0) + 1)
        elif any(k in _choice_text for k in ("冲动", "感性", "跟着感觉", "随心")):
            self.player["理性_感性"] = max(-100, self.player.get("理性_感性", 0) - 1)

        _pragmatic_gain = 0
        for _a in ("财富", "职业声望"):
            _v = effects.get(_a, 0)
            if isinstance(_v, (int, float)) and not isinstance(_v, bool):
                _pragmatic_gain += max(0, int(_v))
        if _pragmatic_gain:
            self.player["理想_现实"] = min(100, self.player.get("理想_现实", 0) + 1)

        if self.player.get("有配偶"):
            self.player["配偶"] = self.player.get("配偶") or "伴侣"
        if self.player.get("有孩子") and self.player.get("孩子数量", 0) <= 0:
            self.player["孩子数量"] = 1
        self.player.setdefault("选择记录", []).append({
            "年龄": self.player.get("年龄", 0),
            "季度": self.player.get("季度", 1),
            "事件ID": eid,
            "事件": event.get("title", ""),
            "选择": _choice_text,
        })
        if len(self.player["选择记录"]) > 300:
            self.player["选择记录"] = self.player["选择记录"][-300:]

        # System progress check on choice
        if eid:
            from game_engine_base import apply_system_progress
            apply_system_progress(self.player, eid, choice_idx, choice)
            _bt = self.player.pop("_last_breakthrough", None)
            if _bt:
                result_log["突破"] = _bt

        # Update system resources# Update system resources
        from data.systems import update_system_resources
        update_system_resources(self.player)

        # Enforce caps after effects（溢出量记录到 _clip，供平衡性观测，前端不展示）
        _clip = {}
        enforce_attr_caps(self.player, _clip)

        # Consume talent effects on this choice
        consume_talent_effects(self.player, choice.get("text", ""), event.get("title", ""))
        # Talent effects can add attributes too, so clamp once more.
        enforce_attr_caps(self.player, _clip)
        if _clip:
            result_log["_clipped"] = _clip

        # Track completed events
        if eid:
            self.player.setdefault("completed_events", [])
            if eid not in self.player["completed_events"]:
                self.player["completed_events"].append(eid)
            # 出生事件与阶段事件一样，在被实际选择后才登记，避免生成后
            # 刷新页面导致“出生”被跳过、直接进入普通童年事件。
            if eid.startswith("birth_") or "birth" in (event.get("tags") or []):
                self.player["出生事件已触发"] = True
                self.player.pop("_pending_birth_index", None)
                if "baby_birth" not in self.player["completed_events"]:
                    self.player["completed_events"].append("baby_birth")
            # 链式后续事件同样在被选择后才从待触发队列移除。
            _pending_chains = self.player.get("pending_chains") or []
            if any(c.get("next_event") == eid for c in _pending_chains):
                self.player["pending_chains"] = [c for c in _pending_chains if c.get("next_event") != eid]
            # 阶段事件在“被选择”时才登记，避免生成后刷新页面导致永久丢失
            _stage_events = self.player.setdefault("已触发阶段事件", [])
            if eid.startswith("stage_"):
                try:
                    _stage_age = int(eid.rsplit("_", 1)[1])
                except (IndexError, ValueError):
                    _stage_age = None
                if _stage_age is not None and _stage_age not in _stage_events:
                    _stage_events.append(_stage_age)
            elif eid == "post_exam_career" and "待选择职业" not in _stage_events:
                _stage_events.append("待选择职业")
            _path = self.player.get("当前职业路径", "")
            if _path:
                _history = self.player.setdefault("career_history", [])
                if _path not in _history:
                    _history.append(_path)
            _tags = event.get("tags") or []
            if "danger" in _tags or "adventure" in _tags or "hidden" in _tags:
                self.player["冒险次数"] = self.player.get("冒险次数", 0) + 1

        # 交融结局：以选项本身是否携带拒绝标记来区分接受与拒绝，
        # 不再依赖“是否已生成过事件”这一易丢失的运行状态。
        if eid and eid in {fe.get("id", "") for fe in FUSION_ENDINGS.values()}:
            if "fusion_ending_available" in (choice.get("effects") or {}):
                self.player["fusion_ending_declined"] = True
                self.player.pop("pending_fusion_ending", None)
            else:
                self.player["fusion_ending_chosen"] = eid
                self.player["存活"] = False
                self.player["死亡原因"] = "交融飞升"

        # 接受体系飞升后立即结束本局，避免继续以“享年”方式拖到自然死亡。
        if effects.get("ascension_chosen"):
            self.player["存活"] = False
            self.player["死亡原因"] = "飞升"

        # Death check
        if (self.player.get("存活", True)
                and (self.player.get("健康", 50) <= 0 or self.player.get("体力", 50) <= 0)):
            self.player["存活"] = False
            self.player["死亡原因"] = "健康归零"

        # Generate diary for milestone ages
        age_val = self.player.get("年龄", 0)
        if age_val >= 3:
            q = self.player.get("季度", 1)
            if q == 1 and __import__('random').random() < 0.3:
                from diary_engine import generate_diary_entry
                diary = generate_diary_entry(self.player, event.get("title", ""), choice.get("text", ""))
                if diary:
                    result_log["日记"] = diary

        return result_log

    def advance_age(self, quarters=1):
        """Advance time by quarters"""
        if not self.player.get("存活", True):
            return {"years_aged": 0, "died": True,
                    "age": self.player.get("年龄", 0)}
        try:
            quarters = int(quarters)
        except (TypeError, ValueError):
            quarters = 1
        quarters = max(1, min(quarters, 4))
        current_quarter = self.player.get("季度", 1)
        age = self.player.get("年龄", 0)
        years_aged = 0

        for q in range(quarters):
            current_quarter += 1
            if current_quarter > 4:
                current_quarter = 1
                age += 1
                years_aged += 1
                self.player["年龄"] = age

                # Apply aging effects (yearly)
                from game_engine_base import apply_aging
                apply_aging(self.player, 1)

                # 当年死亡后不再结算家庭、职业与交融，避免"死后升职加薪"
                if not self.player.get("存活", True):
                    self.player["季度"] = current_quarter
                    break

                # 家庭线：婚姻年份只在已婚状态逐年累加。
                if self.player.get("有配偶"):
                    self.player["婚姻年份"] = int(self.player.get("婚姻年份", 0)) + 1
                if self.player.get("有孩子") and self.player.get("孩子数量", 0) <= 0:
                    self.player["孩子数量"] = 1

                # Career promotion check (once per year, only if not at max)
                path_name = self.player.get("当前职业路径", "")
                if path_name:
                    _path_data = CAREER_PATHS.get(path_name)
                    _max_lv = len(_path_data["levels"]) - 1 if _path_data else 0
                    _cur_lv = int(self.player.get(path_name + "等级", 0))
                    # Enforce hard cap: career level can never exceed max
                    if _cur_lv > _max_lv:
                        self.player[path_name + "等级"] = _max_lv
                    elif _cur_lv < _max_lv:
                        can, reason = can_promote(self.player, path_name)
                        if can:
                            apply_promotion(self.player, path_name)
                    # Pay salary                    
                    pay_salary(self.player)

                # 兼职满一年后可转正。该判断必须在 if path_name 之外：
                # 无职业路径时 path_name 为空，放进去就永远不会执行。
                if (self.player.get("兼职中", False)
                        and not self.player.get("当前职业路径", "")
                        and self.player.get("年龄", 0) >= 23):
                    self.player["兼职转正机会"] = True

                # Fusion ending check (career + system)
                main_sys = self.player.get("main_system")
                career_path = self.player.get("当前职业路径", "")
                if main_sys and career_path:
                    rv = self.player.get("hidden_systems", {}).get(main_sys, {}).get("realm", 0)
                    cl = self.player.get("最高职业等级", 0)
                    if rv >= 5 and cl >= 3 and not self.player.get("fusion_ending_declined", False):
                        fe = check_fusion_ending(self.player)
                        if fe:
                            self.player["pending_fusion_ending"] = fe

            self.player["季度"] = current_quarter

        # # Update system resources
        from data.systems import update_system_resources
        update_system_resources(self.player)

        # Final death check
        enforce_attr_caps(self.player)
        if (self.player.get("存活", True)
                and (self.player.get("健康", 50) <= 0 or self.player.get("体力", 50) <= 0)):
            self.player["存活"] = False
            self.player["死亡原因"] = "健康归零"

        return {
            "年龄": self.player.get("年龄", age),
            "季度": self.player.get("季度", current_quarter),
            "存活": self.player.get("存活", True),
            "years_aged": years_aged,
            "died": not self.player.get("存活", True),
            "age": self.player.get("年龄", age),
        }

    def advance_turn(self, quarters=1, apply_titles=False):
        """统一的回合入口：推进时间 ->（可选）结算称号 -> 生成下一事件。

        /api/game/advance 与 /api/game/end-turn 都走这里，避免两条路径规则不一致。
        """
        result = self.advance_age(quarters=quarters)
        new_titles = []
        if apply_titles:
            from data.titles import check_titles
            titles = check_titles(self.player)
            earned = self.player.setdefault('已获得称号', [])
            new_titles = [t for t in titles if t not in earned]
            earned.extend(new_titles)
            if titles:
                from game_engine_base import enforce_attr_caps
                enforce_attr_caps(self.player)
        # 成就结算：条件全部由角色状态决定，每回合检查一次并去重
        from data.achievements import check_achievements
        unlocked = self.player.setdefault("已解锁成就", [])
        for aid in check_achievements(self.player, unlocked):
            if aid not in unlocked:
                unlocked.append(aid)
        event = self.get_event()
        return {
            'result': result,
            'event': event,
            'new_titles': new_titles,
            'died': not self.player.get('存活', True),
            'age': self.player.get('年龄', 0),
            'quarter': self.player.get('季度', 1),
        }

    def to_dict(self):
        return self.player

    @classmethod
    def from_dict(cls, data):
        # 所有接口请求都会经过这里。统一走存档迁移层，既补齐旧字段，
        # 也把客户端传来的字符串/None 属性归一化，避免结算函数抛 500。
        from save_migration import migrate_save
        player, _meta = migrate_save(data if isinstance(data, dict) else {})
        return cls(player_data=player)

    def _generate_fusion_ending_event(self, career_path, system_id):
        """职业满级 + 体系满境时的专属交融结局事件。"""
        from fusion_data import check_fusion_ending, FUSION_ENDINGS
        ending_id = check_fusion_ending(self.player)
        if not ending_id:
            pair_map = {
                ("科技", "cultivation"): "fusion_tech_immortal",
                ("商业", "vampire"): "fusion_biz_vampire_lord",
                ("创意", "mech"): "fusion_mech_artist",
                ("体育", "beast"): "fusion_beast_athlete",
                ("公务员", "psychic"): "fusion_psychic_officer",
            }
            ending_id = pair_map.get((career_path, system_id), "fusion_all_master")
        ending = FUSION_ENDINGS.get(ending_id)
        if not ending:
            return None
        return {
            "id": ending_id,
            "title": f"{ending.get('icon', '✨')} {ending.get('name', '交融结局')}",
            "desc": ending.get("desc", "职业与修炼在你身上合而为一。"),
            "tags": ["fusion_ending"],
            "choices": [
                {"text": "接受这份命运，走向终点", "effects": {"快乐": 10, "意志力": 5, "职业声望": 5}},
                {"text": "拒绝终点，继续沉淀", "effects": {"快乐": 3, "意志力": 3, "fusion_ending_available": False}},
            ],
        }

    def _generate_ascension_event(self, system_id):
        """Generate realm 9 ascension event for a system"""
        ascension_map = {
            "cultivation": {
                "id": "ascension_cultivation",
                "title": "💫 破碎虚空·飞升之劫",
                "desc": "你已达修仙巅峰，感受到天道的召唤。破碎虚空飞升仙界的机会就在眼前！",
                "choices": [
                    {"text": "✨ 接受飞升，踏入仙界","effects": {"ascension_chosen":"feisheng","快乐":50,"体力":30,"健康":30}},
                    {"text": "再沉淀百年","effects": {"hidden_systems":{system_id:{"realm":8,"progress":0}}}},
                ]
            },
            "vampire": {
                "id": "ascension_vampire",
                "title": "🩸 血族之巅·始祖觉醒",
                "desc": "你的血族血脉已至纯境，沉睡的始祖之力开始苏醒！",
                "choices": [
                    {"text": "🦇 觉醒始祖之力","effects": {"ascension_chosen":"vampire_lord","魅力":40,"体力":30}},
                    {"text": "继续潜伏暗夜","effects": {"hidden_systems":{system_id:{"realm":8,"progress":0}}}},
                ]
            },
            "beast": {
                "id": "ascension_beast",
                "title": "🐾 万兽臣服·神兽降世",
                "desc": "你的兽化之力达到巅峰，远古兽魂与你共鸣！",
                "choices": [
                    {"text": "🦁 化身万兽之主","effects": {"ascension_chosen":"beast_king","体力":50,"健康":30}},
                    {"text": "继续历练兽道","effects": {"hidden_systems":{system_id:{"realm":8,"progress":0}}}},
                ]
            },
            "mech": {
                "id": "ascension_mech",
                "title": "🤖 意识飞升·数字永恒",
                "desc": "你的机械改造已达极致，意识可以完全脱离肉体！",
                "choices": [
                    {"text": "💾 上传意识，数字永生","effects": {"ascension_chosen":"mech_god","智力":50,"财富":30}},
                    {"text": "保留肉体，继续进化","effects": {"hidden_systems":{system_id:{"realm":8,"progress":0}}}},
                ]
            },
            "spirit": {
                "id": "ascension_spirit",
                "title": "👻 冥界之门·轮回主宰",
                "desc": "你已掌握生死法则，冥界之门向你穎开！",
                "choices": [
                    {"text": "🚪 踏入冥界，主宰轮回","effects": {"ascension_chosen":"spirit_judge","意志力":50,"智力":30}},
                    {"text": "留在人间，继续修行","effects": {"hidden_systems":{system_id:{"realm":8,"progress":0}}}},
                ]
            },
            "art": {
                "id": "ascension_art",
                "title": "🎨 理型之境·艺术永恒",
                "desc": "你的艺术已触摸到理型的本质，创造之神在召唤！",
                "choices": [
                    {"text": "🎭 登临艺术之神位","effects": {"ascension_chosen":"art_legend","魅力":50,"快乐":40}},
                    {"text": "继续创作人间杰作","effects": {"hidden_systems":{system_id:{"realm":8,"progress":0}}}},
                ]
            },
            "magic": {
                "id": "ascension_magic",
                "title": "✨ 魔力源泉·魔法之神",
                "desc": "你已触及魔法本源，魔力如渊，法则在手中流转！",
                "choices": [
                    {"text": "🔮 成为魔法之神","effects": {"ascension_chosen":"magic_god","智力":50,"魅力":30}},
                    {"text": "继续探索魔法奥秘","effects": {"hidden_systems":{system_id:{"realm":8,"progress":0}}}},
                ]
            },
            "psychic": {
                "id": "ascension_psychic",
                "title": "🧠 现实改写·新世界的神",
                "desc": "你的异能已突破现实法则，一念可改天换地！",
                "choices": [
                    {"text": "🌌 改写现实规则","effects": {"ascension_chosen":"psychic_overlord","意志力":50,"健康":30}},
                    {"text": "继续磨砺异能","effects": {"hidden_systems":{system_id:{"realm":8,"progress":0}}}},
                ]
            },
            "faith": {
                "id": "ascension_faith",
                "title": "✝ 神国降临·登临神位",
                "desc": "你的信仰已化作神国，万众朝拜，登神之时已至！",
                "choices": [
                    {"text": "👼 登临神王之位","effects": {"ascension_chosen":"god_king","道德":50,"魅力":40}},
                    {"text": "继续弘扬信仰","effects": {"hidden_systems":{system_id:{"realm":8,"progress":0}}}},
                ]
            },
        }
        return ascension_map.get(system_id, {
            "id": f"ascension_{system_id}",
            "title": "💫 巅峰飞升",
            "desc": f"你已达到{system_id}的巅峰，飞升之路在眼前！",
            "choices": [
                {"text": "✨ 接受飞升","effects": {"ascension_chosen": "feisheng","快乐":30}},
                {"text": "继续修炼","effects": {"hidden_systems":{system_id:{"realm":8,"progress":0}}}},
            ]
        })
