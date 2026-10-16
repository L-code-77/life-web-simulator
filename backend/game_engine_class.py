# ============================================================
# GameEngine 类 - 游戏主引擎
# ============================================================
from game_engine_base import *
from career_data import CAREER_PATHS, CAREER_PATH_NAMES, CAREER_EVENTS, PART_TIME_JOBS, calc_derived_stats
from fusion_data import get_eligible_fusion_events, apply_fusion_bonus, get_fusion_income_mult, check_fusion_ending, FUSION_ENDINGS
import random

class GameEngine:
    def __init__(self, player_data=None):
        if player_data: self.player = player_data
        else: self.player = create_player("玩家")
        self._current_event = None
        self._side_events = []

    def start_new_game(self, name="玩家", talents_list=None, playthrough_stats=None):
        self.player = create_player(name)

        # 15% chance for pure normal person mode (no hidden systems)
        if __import__("os").urandom(1)[0] < 38:
            self.player["block_hidden"] = True        # Apply NG+ bonuses if provided
        if playthrough_stats:
            from game_engine_base import apply_ng_bonus
            apply_ng_bonus(self.player, playthrough_stats)
        from data.talents import get_random_talents
        # Calculate playthrough count from stats
        _pt = 0
        if playthrough_stats:
            _pt = playthrough_stats.get('累计重开次数', playthrough_stats.get('playthrough', 0))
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

    def _random_birth_event(self):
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
        return random.choice(variants)

    def pick_hidden_event(self, age, exclude):
        """从隐藏事件池中选一个可触发的"""
        from data.events import HIDDEN_EVENTS
        from game_engine_base import get_event_system, check_hidden_triggers
        # 全局体系触发判定：30%概率此局无体系（普通人生）
        if not self.player.get("main_system") and "_系统骰子" not in self.player:
            self.player["_系统骰子"] = random.random() < 0.50  # 50%概率可触发体系
        if not self.player.get("main_system") and not self.player.get("_系统骰子", True):
            return None
        pool = []
        # 未锁定体系时：预计算天赋匹配体系（用于跳过概率检查）
        p_best_sys = None
        if not self.player.get("main_system"):
            talent_names = [t.get("name","") for t in self.player.get("天赋", []) if isinstance(t, dict)]
            sys_tm = {
                "cultivation": ["天才","先知","神童"],
                "vampire": ["倾城之貌","完美基因","天生丽质"],
                "beast": ["奥运体质","运动健将","钢铁意志","运动达人"],
                "mech": ["编程高手","学者","天才"],
                "spirit": ["钢铁之心","钢铁意志","先知"],
                "art": ["艺术天赋","音乐天才","完美基因","音乐细胞"],
                "magic": ["先知","语言天赋","天才"],
                "psychic": ["完美基因","钢铁之心","先知"],
                "faith": ["社交达人","人脉王","社交蝴蝶"],
            }
            best_score = 0
            for sys_name, sys_talents in sys_tm.items():
                score = sum(15 for t in sys_talents if t in talent_names)
                if score > best_score:
                    best_score = score
                    p_best_sys = sys_name
        
        for e in HIDDEN_EVENTS:
            eid = e.get("id", "")
            if eid in exclude: continue
            # M3: 未触发体系时，需智力或魅力≥30才有资格触发
            if not self.player.get("main_system"):
                if self.player.get("智力", 50) < 25 and self.player.get("魅力", 50) < 25:
                    continue
            min_a = e.get("min_age", 0)
            max_a = e.get("max_age", 200)
            if not (min_a <= age <= max_a): continue
            # 天赋匹配体系的初始事件：跳过概率检查（确保触发）
            if p_best_sys:
                from game_engine_base import get_system_initial_events
                initial_evs = get_system_initial_events()
                if eid in initial_evs:
                    if initial_evs[eid] == p_best_sys:
                        pool.append(e)  # 匹配：无条件加入
                    continue  # 不匹配的初始事件：排除（避免被其他体系抢走）
            if not check_hidden_triggers(self.player, eid, 0): continue
            if self.player.get('switch_cooldown'):
                ev_sys = get_event_system(eid)
                if ev_sys and ev_sys == self.player.get('secondary_system'):
                    continue
            pool.append(e)
        if pool:
            p = self.player
            # 未锁定体系时：基于天赋确定性选择首个体系
            if not p.get("main_system"):
                talent_names = [t.get("name","") for t in p.get("天赋", []) if isinstance(t, dict)]
                # 天赋→体系映射（仅用天赋，不用属性——属性会被职业选择扭曲）
                sys_talent_map = {
                    "cultivation": ["天才","先知","神童"],
                    "vampire": ["倾城之貌","完美基因","天生丽质"],
                    "beast": ["奥运体质","运动健将","钢铁意志","运动达人"],
                    "mech": ["编程高手","学者","天才"],
                    "spirit": ["钢铁之心","钢铁意志","先知"],
                    "art": ["艺术天赋","音乐天才","完美基因","音乐细胞"],
                    "magic": ["先知","语言天赋","天才"],
                    "psychic": ["完美基因","钢铁之心","先知"],
                    "faith": ["社交达人","人脉王","社交蝴蝶"],
                }
                # 计算纯天赋分数
                best_sys = None
                best_score = 0
                for sys_name, sys_talents in sys_talent_map.items():
                    score = sum(15 for t in sys_talents if t in talent_names)
                    if score > best_score:
                        best_score = score
                        best_sys = sys_name
                # 有匹配天赋时：只选匹配的初始事件
                if best_sys:
                    from game_engine_base import get_system_initial_events
                    initial_evs = get_system_initial_events()
                    best_initial = [eid for eid, s in initial_evs.items() if s == best_sys]
                    # 从池中筛选该体系的初始事件
                    sys_pool = [e for e in pool if e.get("id","") in best_initial]
                    if sys_pool:
                        return random.choice(sys_pool)
            
            # 已有体系或天赋不匹配时：加权随机
            best_sys = p.get("main_system")
            weights = []
            for e in pool:
                w = e.get("weight", 5)
                if best_sys:
                    ev_sys = get_event_system(e.get("id",""))
                    if ev_sys == best_sys:
                        w *= 5
                weights.append(w)
            return random.choices(pool, weights=weights, k=1)[0]
        return None

    def _should_trigger_hidden(self, age, hidden_event):
        # Check if a hidden event should trigger
        if not hidden_event or not isinstance(hidden_event, dict):
            return False
        eid = hidden_event.get("id", "")
        if not eid:
            return False
        from game_engine_base import check_hidden_triggers
        try:
            min_a = hidden_event.get("min_age", 0)
            max_a = hidden_event.get("max_age", 200)
            if age < min_a or age > max_a:
                return False
            if eid in self.player.get("completed_events", []):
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
        age = self.player.get("年龄", 0)
        luck = self.player.get("运气", 50)
        exclude = set(self.player.get("已见过事件ID", []))
        first_time_played = set(self.player.get("已触发首次事件ID", []))
        completed_events = set(self.player.get("已见过事件ID", []))  # Prerequisite check
        
        # 出生事件 - 每局游戏第一次事件
        if age == 0 and not self.player.get("出生事件已触发", False):
            birth_event = self._random_birth_event()
            self._current_event = birth_event
            self.player["出生事件已触发"] = True
            return birth_event

        # 特定年龄固定事件
        stage_events = {
            3: {"title": "🎒 上幼儿园", "desc": "你被送到幼儿园，这里有很多小朋友。", "tags": ["life"],
                "choices": [{"text": "和小朋友一起玩游戏", "effects": {"快乐": 5, "人脉": 5, "体力": -2}}, {"text": "安静地看绘本", "effects": {"智力": 5, "快乐": -1}}, {"text": "哭着要回家", "effects": {"快乐": -3}}]},
            7: {"title": "📚 上小学了", "desc": "你背起书包踏进了小学校门。", "tags": ["life", "education"],
                "choices": [{"text": "兴奋地开始好好学习", "effects": {"智力": 8, "意志力": 3, "快乐": -3}}, {"text": "交朋友最重要", "effects": {"人脉": 5, "快乐": 8, "体力": -3}}, {"text": "觉得无聊", "effects": {"智力": 3, "快乐": -5}}]},
            12: {"title": "🏫 小升初", "desc": "小学毕业了，你要选择一所中学。", "tags": ["education", "choice"],
                "choices": [{"text": "去重点中学接受挑战", "effects": {"智力": 10, "快乐": -5, "学历": 1}}, {"text": "就近上学，轻松一点", "effects": {"智力": 3, "快乐": 5}}]},
            15: {"title": "📖 高中生活", "desc": "高中生活开始了，学习压力骤然增大。", "tags": ["education", "life"],
                "choices": [{"text": "拼命学习准备高考", "effects": {"智力": 12, "快乐": -8, "健康": -3}}, {"text": "注重社交，经营人脉", "effects": {"人脉": 5, "快乐": 10, "魅力": 3}}, {"text": "及时行乐，享受青春", "effects": {"快乐": 10, "智力": -5}}]},
            18: {"title": "🎯 高考了", "desc": "十年寒窗苦，只为这一天。", "tags": ["education", "major"],
                "choices": [{"text": "全力发挥，名列前茅", "effects": {"智力": 15, "学历": 2}}, {"text": "正常发挥，顺其自然", "effects": {"智力": 8, "学历": 1}}, {"text": "考砸了，复读吧", "effects": {"智力": -5, "意志力": 5}}]},
        }
        # Track triggered stage events to prevent repeats
        if '已触发阶段事件' not in self.player:
            self.player['已触发阶段事件'] = []
        main_event = None
        if age == 22 and age not in self.player.get("已触发阶段事件", []):
            main_event = self._generate_graduation_event()
            main_event["id"] = f"stage_{age}"
            self.player["已触发阶段事件"].append(age)
        elif age in stage_events and age not in self.player.get("已触发阶段事件", []):
            main_event = stage_events[age]
            main_event["id"] = f"stage_{age}"
            self.player["已触发阶段事件"].append(age)
        else:
            # Check for max realm (9) ascension - triggers system ending (min age 35)
            _asc_main = self.player.get("main_system")
            if _asc_main and not self.player.get("ascension_available", False):
                _asc_data = self.player.get("hidden_systems", {}).get(_asc_main, {})
                if _asc_data.get("realm", 0) >= 9 and self.player.get("年龄", 0) >= 45:
                    ascension_event = self._generate_ascension_event(_asc_main)
                    if ascension_event:
                        self.player["ascension_available"] = True
                        self._current_event = ascension_event
                        return ascension_event
            # Check for career+system fusion ending (both maxed)
            _fusion_career = self.player.get("当前职业路径", "")
            _fusion_career_key = _fusion_career + "等级"
            _fusion_realm = 0
            _fusion_sys = self.player.get("main_system", "")
            if _fusion_sys:
                _fusion_realm = self.player.get("hidden_systems", {}).get(_fusion_sys, {}).get("realm", 0)
            if _fusion_career and _fusion_sys and _fusion_realm >= 9 and self.player.get(_fusion_career_key, 0) >= 6 and not self.player.get("fusion_ending_available", False):
                fusion_ending_event = self._generate_fusion_ending_event(_fusion_career, _fusion_sys)
                if fusion_ending_event:
                    self.player["fusion_ending_available"] = True
                    self._current_event = fusion_ending_event
                    return fusion_ending_event
            
            # High-realm players (realm 5+) skip normal life events
            main_sys = self.player.get("main_system")
            high_realm = False
            if main_sys:
                sys_data = self.player.get("hidden_systems", {}).get(main_sys, {})
                realm = sys_data.get("realm", 0)
                high_realm = realm >= 5
            
            if high_realm:
                # P0-②: 高境界玩家50%触发体系事件，50%触发普通事件
                import random as _rnd
                if _rnd.random() < 0.5:
                    hidden_event = self.pick_hidden_event(age, exclude)
                    if hidden_event:
                        main_event = hidden_event
                if not main_event:
                    # Fallback: generic system-themed event for high-realm
                    # 混合普通事件（属性不会只增不减）
                    sys_name = sys_data.get("name", main_sys)
                    sys_icon = {"cultivation":"\u6c38\u751f","vampire":"\u8840\u65cf","beast":"\u517d\u5316","mech":"\u673a\u68b0","spirit":"\u901a\u7075","art":"\u827a\u672f","magic":"\u9b54\u6cd5","psychic":"\u5f02\u80fd","faith":"\u4fe1\u4ef0"}
                    icon = sys_icon.get(main_sys, "🌟")
                    fallback_events = []
                    # Build tiered events based on realm level
                    _realm_now = sys_data.get('realm', 5)
                    _prog_scale = 20 + (_realm_now - 5) * 8  # 20→60 progress per event
                    
                    # Realm 5-6 events (one tier)
                    _realm_tier = 'advanced' if _realm_now >= 7 else 'master'
                    
                    # Per-system unique high-realm events
                    _sys_fallbacks = {
                        'cultivation': [
                            {'id': f'sys_{main_sys}_inner', 'title': f'{icon} {sys_name}·内景', 'desc': '你的神识探入体内，灵力如龙蛇游走经络。', 'choices': [{'text': '运转大周天', 'effects': {'智力': 4, '意志力': 3, '系统进度': _prog_scale}}, {'text': '淬炼丹田', 'effects': {'体力': 2, '健康': 4, '系统进度': _prog_scale}}, {'text': '感悟天地法则', 'effects': {'智力': 5, '运气': 2, '系统进度': _prog_scale + 10}}]},
                            {'id': f'sys_{main_sys}_refine', 'title': f'{icon} {sys_name}·淬炼', 'desc': '天地灵气汇聚，你感到突破的契机。', 'choices': [{'text': '凝练灵力', 'effects': {'智力': 3, '意志力': 5, '系统进度': _prog_scale}}, {'text': '开辟洞府', 'effects': {'财富': -10, '健康': 5, '系统进度': _prog_scale + 10}}, {'text': '云游四方悟道', 'effects': {'运气': 4, '智力': 3, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_divine', 'title': f'{icon} {sys_name}·神念', 'desc': '你的神识扩散千里，感知到世间万物的律动。', 'choices': [{'text': '以神念探查天地', 'effects': {'智力': 5, '运气': 3, '系统进度': _prog_scale + 2}}, {'text': '以意念撼动山岳', 'effects': {'体力': 6, '意志力': 5, '系统进度': _prog_scale}}, {'text': '神游太虚', 'effects': {'快乐': 5, '智力': 4, '系统进度': _prog_scale + 10}}]},
                            {'id': f'sys_{main_sys}_alchemy', 'title': f'{icon} {sys_name}·丹道', 'desc': '丹炉中火焰跳动，你准备炼制一炉绝世仙丹。', 'choices': [{'text': '炼制培元丹', 'effects': {'健康': 8, '意志力': 3, '系统进度': _prog_scale}}, {'text': '尝试渡劫丹', 'effects': {'运气': -5, '智力': 8, '健康': -5, '系统进度': _prog_scale + 8}}, {'text': '改良古方', 'effects': {'智力': 6, '意志力': 4, '系统进度': _prog_scale + 2}}]},
                            {'id': f'sys_{main_sys}_combat', 'title': f'{icon} {sys_name}·斗法', 'desc': '修真界强者来此挑战，以武会友。', 'choices': [{'text': '全力一战', 'effects': {'体力': 5, '意志力': 5, '人脉': -3, '系统进度': _prog_scale + 10}}, {'text': '点到为止', 'effects': {'人脉': 5, '体力': 2, '系统进度': _prog_scale}}, {'text': '以德服人', 'effects': {'道德': 5, '魅力': 3, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_ascend', 'title': f'{icon} {sys_name}·超脱', 'desc': '天劫将至，你感受到上界的召唤。', 'choices': [{'text': '准备渡劫飞升', 'effects': {'意志力': 10, '体力': -8, '健康': -5, '系统进度': _prog_scale + 10}}, {'text': '压制修为再沉淀', 'effects': {'智力': 5, '意志力': 3, '系统进度': _prog_scale}}, {'text': '传下道统再走', 'effects': {'道德': 6, '人脉': 4, '系统进度': _prog_scale + 2}}]},
                        ],
                        'vampire': [
                            {'id': f'sys_{main_sys}_hunt', 'title': f'{icon} {sys_name}·狩猎', 'desc': '夜色中的鲜血气息让你血脉沸腾。', 'choices': [{'text': '深入暗夜狩猎', 'effects': {'体力': 5, '魅力': 3, '健康': -3, '系统进度': _prog_scale}}, {'text': '优雅赴宴觅食', 'effects': {'魅力': 4, '人脉': 3, '系统进度': _prog_scale}}, {'text': '克制渴望', 'effects': {'意志力': 5, '道德': 4, '系统进度': _prog_scale - 5}}]},
                            {'id': f'sys_{main_sys}_court', 'title': f'{icon} {sys_name}·血族议会', 'desc': '血族议会召开，各方势力明争暗斗。', 'choices': [{'text': '展示力量争夺话语权', 'effects': {'魅力': 6, '道德': -5, '人脉': 5, '系统进度': _prog_scale + 10}}, {'text': '暗中布局', 'effects': {'智力': 5, '人脉': 3, '系统进度': _prog_scale}}, {'text': '保持中立', 'effects': {'意志力': 4, '道德': 3, '系统进度': _prog_scale - 5}}]},
                            {'id': f'sys_{main_sys}_blood', 'title': f'{icon} {sys_name}·血源', 'desc': '你追溯血脉源头，发现古老的力量传承。', 'choices': [{'text': '接受远古血脉', 'effects': {'魅力': 8, '体力': 6, '健康': -5, '系统进度': _prog_scale + 15}}, {'text': '谨慎研究', 'effects': {'智力': 5, '意志力': 3, '系统进度': _prog_scale}}, {'text': '净化血脉诅咒', 'effects': {'道德': 6, '健康': 5, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_masquerade', 'title': f'{icon} {sys_name}·伪装', 'desc': '人类世界开始注意到异常，需要维护血族的隐秘。', 'choices': [{'text': '强化血族结界', 'effects': {'意志力': 5, '智力': 3, '系统进度': _prog_scale}}, {'text': '操控关键人物', 'effects': {'魅力': 5, '道德': -4, '系统进度': _prog_scale + 2}}, {'text': '转移据点', 'effects': {'财富': -10, '体力': 3, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_ancient', 'title': f'{icon} {sys_name}·远古遗迹', 'desc': '你发现了一座血族远古城堡，里面藏有失落的知识。', 'choices': [{'text': '探索城堡地下', 'effects': {'体力': -5, '智力': 8, '运气': 3, '系统进度': _prog_scale + 10}}, {'text': '收集古籍', 'effects': {'智力': 6, '意志力': 3, '系统进度': _prog_scale}}, {'text': '修复城堡', 'effects': {'财富': -20, '魅力': 5, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_throne', 'title': f'{icon} {sys_name}·王座之争', 'desc': '血族内战中，你必须决定自己的立场。', 'choices': [{'text': '夺取血族王座', 'effects': {'魅力': 10, '体力': 8, '道德': -10, '人脉': -5, '系统进度': _prog_scale + 25}}, {'text': '扶持傀儡亲王', 'effects': {'智力': 6, '人脉': 5, '系统进度': _prog_scale + 10}}, {'text': '超脱血族纷争', 'effects': {'意志力': 8, '快乐': 5, '系统进度': _prog_scale + 2}}]},
                        ],
                        'beast': [
                            {'id': f'sys_{main_sys}_primal', 'title': f'{icon} {sys_name}·兽性', 'desc': '体内的兽血在沸腾，原始的力量在呼唤。', 'choices': [{'text': '释放兽性', 'effects': {'体力': 8, '魅力': -3, '健康': 3, '系统进度': _prog_scale}}, {'text': '驾驭本能', 'effects': {'意志力': 6, '智力': 2, '系统进度': _prog_scale}}, {'text': '与兽灵沟通', 'effects': {'智力': 4, '人脉': 3, '系统进度': _prog_scale + 2}}]},
                            {'id': f'sys_{main_sys}_pack', 'title': f'{icon} {sys_name}·兽群', 'desc': '野兽们臣服于你，你成为一方兽王。', 'choices': [{'text': '率领兽群扩张领地', 'effects': {'体力': 6, '人脉': 4, '道德': -3, '系统进度': _prog_scale + 10}}, {'text': '训练精锐兽卫', 'effects': {'体力': 4, '意志力': 4, '系统进度': _prog_scale}}, {'text': '与人类和平共处', 'effects': {'道德': 5, '人脉': 5, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_evolution', 'title': f'{icon} {sys_name}·进化', 'desc': '你的兽化形态进入了全新的进化阶段。', 'choices': [{'text': '极速进化全力突破', 'effects': {'体力': 10, '健康': -8, '魅力': -5, '系统进度': _prog_scale + 8}}, {'text': '稳定进化打牢根基', 'effects': {'健康': 5, '体力': 4, '系统进度': _prog_scale}}, {'text': '探索多种形态', 'effects': {'智力': 5, '魅力': 3, '系统进度': _prog_scale + 2}}]},
                            {'id': f'sys_{main_sys}_territory', 'title': f'{icon} {sys_name}·领地', 'desc': '你的领地不断扩大，来自外界的挑战也越来越多。', 'choices': [{'text': '以武力征服', 'effects': {'体力': 6, '道德': -5, '财富': 10, '系统进度': _prog_scale + 10}}, {'text': '建立兽族王国', 'effects': {'人脉': 6, '智力': 4, '系统进度': _prog_scale}}, {'text': '设置屏障隐居', 'effects': {'快乐': 4, '健康': 3, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_ancient_beast', 'title': f'{icon} {sys_name}·远古之灵', 'desc': '远古兽灵在梦境中与你相遇，传授失传的兽族秘法。', 'choices': [{'text': '学习远古兽语', 'effects': {'智力': 6, '魅力': 3, '系统进度': _prog_scale}}, {'text': '接受兽灵馈赠', 'effects': {'体力': 8, '健康': 5, '系统进度': _prog_scale + 15}}, {'text': '传承兽族记忆', 'effects': {'意志力': 5, '智力': 4, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_apotheosis', 'title': f'{icon} {sys_name}·兽神之路', 'desc': '你已超越普通野兽的范畴，走向神兽之路。', 'choices': [{'text': '渡兽神天劫', 'effects': {'体力': 12, '健康': -10, '意志力': 6, '系统进度': _prog_scale + 10}}, {'text': '庇护一方生灵', 'effects': {'道德': 6, '快乐': 5, '人脉': 4, '系统进度': _prog_scale}}, {'text': '寻找上古神兽传承', 'effects': {'运气': 5, '智力': 4, '系统进度': _prog_scale + 10}}]},
                        ],
                        'mech': [
                            {'id': f'sys_{main_sys}_upgrade', 'title': f'{icon} {sys_name}·升级', 'desc': '你的机械义体可以进行新一代升级。', 'choices': [{'text': '全面改造提升战力', 'effects': {'体力': 8, '财富': -15, '系统进度': _prog_scale}}, {'text': '优化能源效率', 'effects': {'智力': 5, '财富': 5, '系统进度': _prog_scale}}, {'text': '增加感知模块', 'effects': {'智力': 6, '运气': 3, '系统进度': _prog_scale + 2}}]},
                            {'id': f'sys_{main_sys}_network', 'title': f'{icon} {sys_name}·网络', 'desc': '你的意识可以接入全球数据网络。', 'choices': [{'text': '探索网络深处', 'effects': {'智力': 6, '运气': 3, '健康': -3, '系统进度': _prog_scale + 2}}, {'text': '建立数据堡垒', 'effects': {'智力': 4, '意志力': 4, '系统进度': _prog_scale}}, {'text': '攻破企业防火墙', 'effects': {'财富': 15, '道德': -5, '智力': 5, '系统进度': _prog_scale + 10}}]},
                            {'id': f'sys_{main_sys}_nanite', 'title': f'{icon} {sys_name}·纳米', 'desc': '纳米机器人正在改造你的身体每一个细胞。', 'choices': [{'text': '加速纳米改造', 'effects': {'健康': 8, '体力': 6, '魅力': -3, '系统进度': _prog_scale + 10}}, {'text': '控制改造节奏', 'effects': {'健康': 3, '智力': 4, '系统进度': _prog_scale}}, {'text': '研究纳米疗法', 'effects': {'智力': 5, '财富': 5, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_battle', 'title': f'{icon} {sys_name}·战斗', 'desc': '你的机械身躯在战场上无人能挡。', 'choices': [{'text': '横扫战场', 'effects': {'体力': 8, '道德': -4, '职业声望': 5, '系统进度': _prog_scale + 10}}, {'text': '战术支援', 'effects': {'智力': 5, '人脉': 4, '系统进度': _prog_scale}}, {'text': '展示和平理念', 'effects': {'道德': 6, '魅力': 3, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_consciousness', 'title': f'{icon} {sys_name}·意识', 'desc': '你的意识正在与人工智能融合，进入全新的存在形态。', 'choices': [{'text': '与AI全面融合', 'effects': {'智力': 10, '意志力': 5, '体力': -5, '健康': -5, '系统进度': _prog_scale + 8}}, {'text': '保持人性主导', 'effects': {'快乐': 5, '道德': 4, '系统进度': _prog_scale}}, {'text': '创建数字分身', 'effects': {'智力': 6, '财富': 10, '系统进度': _prog_scale + 10}}]},
                            {'id': f'sys_{main_sys}_ascension_mech', 'title': f'{icon} {sys_name}·飞升', 'desc': '你即将从机械躯壳中解脱，化为纯粹的数字意识。', 'choices': [{'text': '上传意识至云端', 'effects': {'智力': 12, '体力': -10, '健康': -10, '系统进度': _prog_scale + 10}}, {'text': '改进现有躯体', 'effects': {'健康': 5, '体力': 5, '财富': -10, '系统进度': _prog_scale}}, {'text': '制造机械军团', 'effects': {'人脉': 6, '财富': 8, '意志力': 4, '系统进度': _prog_scale + 2}}]},
                        ],
                        'spirit': [
                            {'id': f'sys_{main_sys}_soul', 'title': f'{icon} {sys_name}·灵魂', 'desc': '你的灵体可以自由穿梭阴阳两界。', 'choices': [{'text': '深入冥界探索', 'effects': {'意志力': 6, '智力': 3, '健康': -4, '系统进度': _prog_scale}}, {'text': '超度游魂', 'effects': {'道德': 6, '快乐': 4, '系统进度': _prog_scale}}, {'text': '与冥界交易', 'effects': {'运气': 5, '魅力': 3, '财富': -5, '系统进度': _prog_scale + 10}}]},
                            {'id': f'sys_{main_sys}_realm', 'title': f'{icon} {sys_name}·灵界', 'desc': '灵界之门打开，无数灵魂等待审判。', 'choices': [{'text': '建立灵界秩序', 'effects': {'意志力': 6, '道德': 5, '系统进度': _prog_scale + 2}}, {'text': '引导灵魂转世', 'effects': {'道德': 8, '快乐': 3, '系统进度': _prog_scale}}, {'text': '吞噬灵魂之力', 'effects': {'智力': 6, '意志力': 5, '道德': -10, '系统进度': _prog_scale + 8}}]},
                            {'id': f'sys_{main_sys}_possession', 'title': f'{icon} {sys_name}·附身', 'desc': '强大的灵体试图占据你的身体。', 'choices': [{'text': '以强大意志力抵抗', 'effects': {'意志力': 8, '智力': 3, '系统进度': _prog_scale}}, {'text': '与灵体谈判合作', 'effects': {'智力': 5, '人脉': 3, '系统进度': _prog_scale}}, {'text': '吞噬灵体吸收力量', 'effects': {'意志力': 6, '健康': -5, '运气': 3, '系统进度': _prog_scale + 10}}]},
                            {'id': f'sys_{main_sys}_ghost_army', 'title': f'{icon} {sys_name}·灵军', 'desc': '你聚集了一支亡灵大军，足以改变世间格局。', 'choices': [{'text': '统领灵军征战', 'effects': {'体力': 5, '意志力': 5, '道德': -6, '系统进度': _prog_scale + 15}}, {'text': '以灵军守护人间', 'effects': {'道德': 8, '人脉': 5, '系统进度': _prog_scale}}, {'text': '解散灵军归于平静', 'effects': {'快乐': 6, '道德': 4, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_judgment', 'title': f'{icon} {sys_name}·审判', 'desc': '冥界使者的职责落在你肩上——审判亡魂的命运。', 'choices': [{'text': '公正审判毫不偏私', 'effects': {'道德': 8, '意志力': 4, '系统进度': _prog_scale}}, {'text': '以慈悲度化', 'effects': {'快乐': 5, '魅力': 4, '系统进度': _prog_scale + 2}}, {'text': '利用职权谋私', 'effects': {'财富': 10, '道德': -10, '意志力': -3, '系统进度': _prog_scale + 10}}]},
                            {'id': f'sys_{main_sys}_reincarnation', 'title': f'{icon} {sys_name}·轮回', 'desc': '你触碰到了轮回的法则，可以决定自己的来生。', 'choices': [{'text': '保留记忆重入轮回', 'effects': {'智力': 8, '意志力': 8, '健康': -10, '系统进度': _prog_scale + 25}}, {'text': '执掌轮回权柄', 'effects': {'意志力': 10, '道德': 5, '系统进度': _prog_scale + 10}}, {'text': '超脱轮回', 'effects': {'快乐': 8, '智力': 5, '系统进度': _prog_scale}}]},
                        ],
                        'art': [
                            {'id': f'sys_{main_sys}_creation', 'title': f'{icon} {sys_name}·创作', 'desc': '灵感如泉涌，你的艺术创作进入巅峰状态。', 'choices': [{'text': '创作不朽杰作', 'effects': {'魅力': 6, '快乐': 5, '系统进度': _prog_scale}}, {'text': '举办个人展览', 'effects': {'人脉': 5, '财富': 8, '系统进度': _prog_scale}}, {'text': '开创艺术流派', 'effects': {'智力': 5, '魅力': 4, '意志力': 3, '系统进度': _prog_scale + 10}}]},
                            {'id': f'sys_{main_sys}_breakthrough_art', 'title': f'{icon} {sys_name}·突破', 'desc': '你的艺术触及了人类感知的边界，世界开始回应你。', 'choices': [{'text': '探索意识深处', 'effects': {'智力': 5, '快乐': 3, '健康': -3, '系统进度': _prog_scale + 2}}, {'text': '将艺术融入现实', 'effects': {'魅力': 6, '财富': 5, '系统进度': _prog_scale}}, {'text': '感受缪斯之吻', 'effects': {'快乐': 8, '魅力': 5, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_controversy', 'title': f'{icon} {sys_name}·争议', 'desc': '你的前卫作品引起了巨大争议。', 'choices': [{'text': '坚持自我表达', 'effects': {'意志力': 5, '魅力': 5, '道德': -3, '系统进度': _prog_scale + 2}}, {'text': '适度妥协赢得主流认可', 'effects': {'财富': 10, '人脉': 5, '系统进度': _prog_scale}}, {'text': '用更激进的作品回应', 'effects': {'智力': 6, '魅力': 3, '道德': -5, '系统进度': _prog_scale + 10}}]},
                            {'id': f'sys_{main_sys}_patron', 'title': f'{icon} {sys_name}·赞助', 'desc': '一位神秘的资助人愿意全力支持你的艺术。', 'choices': [{'text': '接受资助继续创作', 'effects': {'财富': 15, '魅力': 3, '系统进度': _prog_scale}}, {'text': '保持独立不被束缚', 'effects': {'意志力': 6, '快乐': 5, '系统进度': _prog_scale}}, {'text': '合作共建艺术馆', 'effects': {'财富': 8, '人脉': 6, '系统进度': _prog_scale + 2}}]},
                            {'id': f'sys_{main_sys}_sublime', 'title': f'{icon} {sys_name}·升华', 'desc': '你的艺术作品开始影响现实，观众在作品前感受到超越时空的震撼。', 'choices': [{'text': '追求艺术的极致', 'effects': {'魅力': 8, '智力': 5, '健康': -5, '系统进度': _prog_scale + 15}}, {'text': '用艺术治愈世人', 'effects': {'道德': 6, '快乐': 6, '人脉': 3, '系统进度': _prog_scale}}, {'text': '创造艺术圣殿', 'effects': {'财富': -10, '魅力': 6, '意志力': 4, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_godhood_art', 'title': f'{icon} {sys_name}·神格', 'desc': '你的名字开始被世人传颂，艺术之神的神格正在你体内凝聚。', 'choices': [{'text': '接受神格成为艺术之神', 'effects': {'魅力': 12, '快乐': 8, '健康': -8, '系统进度': _prog_scale + 10}}, {'text': '拒绝神格保持人性', 'effects': {'快乐': 6, '意志力': 6, '系统进度': _prog_scale}}, {'text': '分享神格点燃人间艺术', 'effects': {'道德': 8, '人脉': 5, '魅力': 4, '系统进度': _prog_scale + 10}}]},
                        ],
                        'magic': [
                            {'id': f'sys_{main_sys}_spell', 'title': f'{icon} {sys_name}·法术', 'desc': '元素之力在你的掌控下随心所欲。', 'choices': [{'text': '探索禁忌咒语', 'effects': {'智力': 6, '魅力': 3, '健康': -4, '系统进度': _prog_scale}}, {'text': '精进现有法术', 'effects': {'智力': 4, '意志力': 4, '系统进度': _prog_scale}}, {'text': '创制新法术', 'effects': {'智力': 6, '快乐': 3, '幸运': 2, '系统进度': _prog_scale + 2}}]},
                            {'id': f'sys_{main_sys}_elemental', 'title': f'{icon} {sys_name}·元素', 'desc': '四大元素之力在你的灵魂中交织。', 'choices': [{'text': '融合元素之力', 'effects': {'智力': 5, '体力': 4, '魅力': 3, '系统进度': _prog_scale + 10}}, {'text': '专精一系元素', 'effects': {'智力': 6, '意志力': 4, '系统进度': _prog_scale}}, {'text': '召唤元素生灵', 'effects': {'人脉': 5, '魅力': 4, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_tower', 'title': f'{icon} {sys_name}·法师塔', 'desc': '你的法师塔是魔法研究的前沿阵地。', 'choices': [{'text': '扩建法师塔', 'effects': {'智力': 5, '财富': -15, '系统进度': _prog_scale}}, {'text': '招收魔法学徒', 'effects': {'人脉': 5, '道德': 3, '系统进度': _prog_scale + 2}}, {'text': '研究失落魔法', 'effects': {'智力': 6, '运气': 3, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_duel', 'title': f'{icon} {sys_name}·决斗', 'desc': '另一位大法师向你发出魔法决斗挑战。', 'choices': [{'text': '接受挑战展现实力', 'effects': {'意志力': 6, '智力': 4, '体力': -3, '系统进度': _prog_scale + 10}}, {'text': '以智取胜', 'effects': {'智力': 6, '人脉': 4, '系统进度': _prog_scale}}, {'text': '化解冲突结为盟友', 'effects': {'人脉': 6, '魅力': 5, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_forbidden', 'title': f'{icon} {sys_name}·禁忌', 'desc': '你发现了一卷记载着禁咒的远古卷轴。', 'choices': [{'text': '学习禁咒掌握强大力量', 'effects': {'智力': 8, '健康': -8, '道德': -5, '系统进度': _prog_scale + 8}}, {'text': '封印禁咒', 'effects': {'道德': 6, '意志力': 5, '系统进度': _prog_scale}}, {'text': '改良禁咒减弱副作用', 'effects': {'智力': 6, '健康': -3, '系统进度': _prog_scale + 2}}]},
                            {'id': f'sys_{main_sys}_apotheosis_magic', 'title': f'{icon} {sys_name}·成神', 'desc': '你的魔力已经超越了凡人极限，魔法本源在向你敞开。', 'choices': [{'text': '觐见魔法本源', 'effects': {'智力': 12, '魅力': 6, '健康': -10, '系统进度': _prog_scale + 10}}, {'text': '巩固魔力根基', 'effects': {'意志力': 6, '智力': 5, '系统进度': _prog_scale}}, {'text': '开创魔法新纪元', 'effects': {'魅力': 6, '财富': 10, '人脉': 5, '系统进度': _prog_scale + 10}}]},
                        ],
                        'psychic': [
                            {'id': f'sys_{main_sys}_telepathy', 'title': f'{icon} {sys_name}·心灵', 'desc': '你可以读取他人思维，心灵力量日益强大。', 'choices': [{'text': '深入探索他人意识', 'effects': {'智力': 5, '道德': -4, '人脉': 3, '系统进度': _prog_scale}}, {'text': '修建心灵屏障', 'effects': {'意志力': 6, '健康': 3, '系统进度': _prog_scale}}, {'text': '心灵感应治疗效果', 'effects': {'健康': 6, '道德': 4, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_telekinesis', 'title': f'{icon} {sys_name}·念力', 'desc': '你的念力已经可以扭曲物质结构。', 'choices': [{'text': '修炼念力至极致', 'effects': {'体力': 5, '意志力': 5, '健康': -3, '系统进度': _prog_scale + 2}}, {'text': '将念力用于建设', 'effects': {'财富': 8, '智力': 3, '系统进度': _prog_scale}}, {'text': '探索念力新应用', 'effects': {'智力': 6, '快乐': 3, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_precog', 'title': f'{icon} {sys_name}·预知', 'desc': '未来的碎片不断涌入你的意识。', 'choices': [{'text': '梳理时间线', 'effects': {'智力': 6, '运气': 5, '健康': -4, '系统进度': _prog_scale + 2}}, {'text': '尝试改变未来', 'effects': {'意志力': 6, '道德': 3, '运气': -3, '系统进度': _prog_scale + 10}}, {'text': '接受命运坦然面对', 'effects': {'快乐': 6, '意志力': 4, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_agency', 'title': f'{icon} {sys_name}·组织', 'desc': '各国异能组织都在拉拢你这位强大的异能者。', 'choices': [{'text': '加入政府异能机构', 'effects': {'财富': 10, '职业声望': 5, '道德': 3, '系统进度': _prog_scale}}, {'text': '建立自己的异能学院', 'effects': {'人脉': 6, '财富': -10, '智力': 4, '系统进度': _prog_scale + 2}}, {'text': '保持独立自由行动', 'effects': {'快乐': 5, '意志力': 5, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_awakening_crisis', 'title': f'{icon} {sys_name}·觉醒危机', 'desc': '你的异能失控了，周围的现实开始扭曲。', 'choices': [{'text': '全力压制异能爆发', 'effects': {'意志力': 8, '健康': -5, '系统进度': _prog_scale}}, {'text': '引导异能有序释放', 'effects': {'智力': 5, '体力': 4, '系统进度': _prog_scale}}, {'text': '彻底解放异能限制', 'effects': {'智力': 8, '魅力': 5, '健康': -8, '系统进度': _prog_scale + 8}}]},
                            {'id': f'sys_{main_sys}_reality_bender', 'title': f'{icon} {sys_name}·现实改写', 'desc': '你触碰到了现实的底层代码，可以用意志改写物理法则。', 'choices': [{'text': '小范围改写现实', 'effects': {'智力': 8, '意志力': 8, '健康': -10, '系统进度': _prog_scale + 25}}, {'text': '谨慎使用这份力量', 'effects': {'道德': 6, '快乐': 4, '系统进度': _prog_scale}}, {'text': '寻找异能者同盟', 'effects': {'人脉': 6, '智力': 5, '系统进度': _prog_scale + 2}}]},
                        ],
                        'faith': [
                            {'id': f'sys_{main_sys}_prayer', 'title': f'{icon} {sys_name}·祈祷', 'desc': '你的祈祷得到了神明的回应。', 'choices': [{'text': '虔诚祈祷获得启示', 'effects': {'意志力': 5, '道德': 5, '系统进度': _prog_scale}}, {'text': '传播神的旨意', 'effects': {'魅力': 4, '人脉': 5, '系统进度': _prog_scale}}, {'text': '质疑神明的意图', 'effects': {'智力': 5, '意志力': 3, '快乐': -3, '系统进度': _prog_scale + 2}}]},
                            {'id': f'sys_{main_sys}_miracle', 'title': f'{icon} {sys_name}·神迹', 'desc': '信众们在你的引导下见证了一场真正的神迹。', 'choices': [{'text': '展现神迹凝聚信徒', 'effects': {'魅力': 6, '人脉': 6, '道德': 3, '系统进度': _prog_scale + 10}}, {'text': '低调解释自然现象', 'effects': {'智力': 5, '道德': 4, '系统进度': _prog_scale}}, {'text': '利用神迹建立教会', 'effects': {'财富': 15, '人脉': 5, '道德': -5, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_heresy', 'title': f'{icon} {sys_name}·异端', 'desc': '教会内部出现了反对你的声音。', 'choices': [{'text': '以铁腕清除异端', 'effects': {'意志力': 6, '道德': -8, '人脉': -3, '系统进度': _prog_scale + 10}}, {'text': '以教义辩论说服', 'effects': {'智力': 6, '魅力': 4, '系统进度': _prog_scale}}, {'text': '宽容对待不同观点', 'effects': {'道德': 5, '人脉': 4, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_crusade', 'title': f'{icon} {sys_name}·圣战', 'desc': '信仰之战一触即发，你作为精神领袖必须做出抉择。', 'choices': [{'text': '率领圣战捍卫信仰', 'effects': {'体力': 6, '意志力': 6, '道德': -5, '人脉': 5, '系统进度': _prog_scale + 15}}, {'text': '寻求和平谈判', 'effects': {'智力': 5, '人脉': 5, '系统进度': _prog_scale}}, {'text': '神隐不出', 'effects': {'快乐': 4, '道德': 3, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_doubt', 'title': f'{icon} {sys_name}·质疑', 'desc': '在漫长的神途中，你开始质疑自己的信仰。', 'choices': [{'text': '坚定信仰克服心魔', 'effects': {'意志力': 8, '快乐': 5, '系统进度': _prog_scale + 2}}, {'text': '寻求神学新理解', 'effects': {'智力': 6, '道德': 3, '系统进度': _prog_scale}}, {'text': '放弃信仰回归凡俗', 'effects': {'快乐': 8, '意志力': -5, '运气': -3, '系统进度': _prog_scale}}]},
                            {'id': f'sys_{main_sys}_deification', 'title': f'{icon} {sys_name}·封神', 'desc': '你的信徒已遍布大陆，神性在你体内觉醒。', 'choices': [{'text': '接受神性成为真神', 'effects': {'道德': 10, '魅力': 8, '健康': -10, '系统进度': _prog_scale + 10}}, {'text': '保留人性在人间行走', 'effects': {'快乐': 6, '意志力': 6, '系统进度': _prog_scale}}, {'text': '提拔继承者退居幕后', 'effects': {'人脉': 6, '智力': 5, '系统进度': _prog_scale + 2}}]},
                        ],
                    }
                    fallback_events = _sys_fallbacks.get(main_sys, _sys_fallbacks['cultivation'])
                    # Shuffle to reduce repetition
                    __import__('random').shuffle(fallback_events)
                    main_event = __import__('random').choice(fallback_events)
                    # Track last event to avoid immediate repeat
                    _last_fallback = self.player.get('_last_fallback_event', '')
                    if main_event['id'] == _last_fallback and len(_sys_fallbacks.get(main_sys, _sys_fallbacks['cultivation'])) > 1:
                        # Pick a different one
                        alt = [e for e in fallback_events if e['id'] != _last_fallback]
                        if alt:
                            main_event = __import__('random').choice(alt)
                    self.player['_last_fallback_event'] = main_event['id']
            else:
                # Normal: chance for hidden system events
                hidden_event = self.pick_hidden_event(age, exclude)
                if hidden_event and self._should_trigger_hidden(age, hidden_event):
                    main_event = hidden_event
                else:
                    # Career events (if player has a career path)
                    career_path = self.player.get("当前职业路径", "")
                    if career_path and career_path in CAREER_PATH_NAMES:
                        eligible_events = [e for e in CAREER_EVENTS if e["path"] == career_path and self.player.get(career_path + "等级", 0) >= e.get("min_level", 0)]
                        if eligible_events and random.random() < 0.25:
                            main_event = random.choice(eligible_events)
                            main_event["tags"] = ["career"]
                    # 交融事件（职业+体系）
                    if not main_event and career_path:
                        main_sys = self.player.get("main_system")
                        if main_sys:
                            eligible_fusion = get_eligible_fusion_events(self.player, career_path, main_sys)
                            if eligible_fusion and random.random() < 0.35:
                                main_event = random.choice(eligible_fusion)
                                main_event["tags"] = ["fusion"]
                    if not career_path and self.player.get("兼职中", False) and random.random() < 0.4:
                        pt = random.choice(PART_TIME_JOBS)
                        choices = [{"text": "继续努力", "effects": dict(pt["effects"])}, {"text": "关注正式工作机会", "effects": {"智力": 2, "人脉": 2}}]
                        # Fix 5: 如果有转正机会添加转正选项
                        if self.player.get("兼职转正机会", False):
                            choices.append({"text": "✨ 争取转正！", "effects": {"当前职业路径": "科技", "科技等级": 0, "当前职业": "实习生", "兼职中": False, "兼职类型": "", "兼职转正机会": False, "职业声望": 2}})
                        main_event = {"id": "parttime_work", "title": f"💼 兼职：{pt["text"]}", "desc": f"你继续做着{pt["text"]}的工作，虽然不算正式职业，但也能维持生活。", "choices": choices}
                    # Fix 2: 考研毕业后职业选择
                    if self.player.get("待选择职业", False) and 25 <= age <= 30 and "待选择职业" not in self.player.get("已触发阶段事件", []):
                        from career_data import CAREER_PATHS
                        career_choices = []
                        for pname in ["科技","商业","创意","公务员"]:
                            path = CAREER_PATHS[pname]
                            career_choices.append({"text": f"进入{pname}行业", "effects": {"当前职业路径": pname, pname+"等级": 0, "当前职业": path["levels"][0]["title"], "最高职业等级": 0, "最高职业路径": pname, "待选择职业": False, "职业声望": 2}})
                        career_choices.append({"text": "继续自由发展", "effects": {"待选择职业": False, "智力": 3, "人脉": 2}})
                        main_event = {"id": "post_exam_career", "title": "🎓 研究生毕业·职业方向", "desc": "研究生毕业了，你拥有更高的学历和更广的视野，现在选择你的职业道路吧。", "choices": career_choices}
                        stage_trig = self.player.get("已触发阶段事件", [])
                        stage_trig.append("待选择职业")
                        self.player["已触发阶段事件"] = stage_trig
                    if not main_event:
                        main_event = get_random_event(age, luck, exclude, event_type="major", first_time_only_ids=first_time_played, completed_events=completed_events)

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
            if main_val < lv0["main_need"]:
                gap_parts.append(f"{path["main_derived"]}差{lv0["main_need"]-main_val}点")
            if sub_val < lv0["sub_need"]:
                gap_parts.append(f"{path["sub_attr"]}差{lv0["sub_need"]-sub_val}点")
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
        choices.append({"text": "📚 考研深造", "effects": {"智力": 5, "学历": 1, "考研中": True}})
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
        if not event or choice_idx >= len(event.get("choices", [])):
            return {"error": "无效选择"}
        choice = event["choices"][choice_idx]
        # Fix 1: 禁止选择条件不足的路线
        if choice.get("disabled", False):
            return {"error": "条件不足：请选择其他路线", "disabled": True}
        # Fix 3: 防止死亡后继续操作
        if not self.player.get("存活", True):
            return {"error": "你已经不在人世了"}
        effects = choice.get("effects", {})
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
        for attr, val in effects.items():
            if attr in ["当前职业", "最高职业"]:
                continue
            current_val = self.player.get(attr, 50)
            if isinstance(val, (int, float)):
                if attr.endswith("等级") and attr not in ["学历等级","最高职业等级"]:
                    self.player[attr] = max(0, val)
                else:
                    self.player[attr] = max(0, current_val + val)
            else:
                self.player[attr] = val
            result_log["效果"][attr] = val

        # System progress check on choice
        eid = event.get("id", "")
        if eid:
            from game_engine_base import apply_system_progress
            apply_system_progress(self.player, eid, choice_idx, choice)
            _bt = self.player.pop("_last_breakthrough", None)
            if _bt:
                result_log["突破"] = _bt

        # Update system resources# Update system resources
        from data.systems import update_system_resources
        update_system_resources(self.player)

        # Enforce caps after effects
        enforce_attr_caps(self.player)

        # Consume talent effects on this choice
        consume_talent_effects(self.player, choice.get("text", ""), event.get("title", ""))
        # Talent effects can add attributes too, so clamp once more.
        enforce_attr_caps(self.player)

        # Track completed events
        if eid:
            self.player.setdefault("completed_events", [])
            if eid not in self.player["completed_events"]:
                self.player["completed_events"].append(eid)

        # Check if fusion ending triggered
        if eid and eid in [fe.get("id","") for fe in list(FUSION_ENDINGS.values())]:
            self.player["fusion_ending_chosen"] = eid

        # Death check
        if self.player.get("健康", 50) <= 0 or self.player.get("体力", 50) <= 0:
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
        current_quarter = self.player.get("季度", 0)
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
                    # Part-time to career transition check
                    if self.player.get("兼职中", False) and not path_name and __import__("random").random() < 0.10:
                        self.player["待选择职业"] = True
                        self.player["兼职中"] = False
                    pay_salary(self.player)

                # Hidden system progression from aging
                main_sys = self.player.get("main_system")
                if main_sys:
                    sys_data = self.player.get("hidden_systems", {}).get(main_sys, {})
                    realm = sys_data.get("realm", 0)
                    progress = sys_data.get("progress", 0)
                    # Automatic realm gain for high-skill players
                    if realm < 9 and progress > 0:
                        threshold = 60 + realm * 30
                        if realm >= 5:
                            threshold *= 2
                        if progress >= threshold:
                            sys_data["realm"] = realm + 1
                            sys_data["progress"] = 0
                            self.player["hidden_systems"][main_sys] = sys_data
                            # Realm-up stat boost (scaling table)
                            from game_engine_base import REALM_BONUS_TABLE
                            _rb = REALM_BONUS_TABLE.get(realm + 1, (5, 3))
                            self.player["体力"] = min(300 + (realm + 1) * 20, self.player.get("体力", 50) + _rb[0] * 2)
                            self.player["健康"] = min(300 + (realm + 1) * 20, self.player.get("健康", 50) + _rb[1] * 2)

                # Ascension check (realm >= 9)
                if main_sys and not self.player.get("ascension_offered", False):
                    sysd = self.player.get("hidden_systems", {}).get(main_sys, {})
                    if sysd.get("realm", 0) >= 9:
                        self.player["ascension_offered"] = True
                        self._current_event = self._generate_ascension_event(main_sys)

                # Fusion ending check (career + system)
                career_path = self.player.get("当前职业路径", "")
                if main_sys and career_path:
                    rv = self.player.get("hidden_systems", {}).get(main_sys, {}).get("realm", 0)
                    cl = self.player.get("最高职业等级", 0)
                    if rv >= 5 and cl >= 3:
                        fe = check_fusion_ending(self.player)
                        if fe:
                            self.player["pending_fusion_ending"] = fe

            self.player["季度"] = current_quarter

        # # Update system resources
        from data.systems import update_system_resources
        update_system_resources(self.player)

        # Final death check
        enforce_attr_caps(self.player)
        if self.player.get("健康", 50) <= 0 or self.player.get("体力", 50) <= 0:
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

    def to_dict(self):
        return self.player

    @classmethod
    def from_dict(cls, data):
        return cls(player_data=data)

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
        for attr, val in effects.items():
            if attr in ["当前职业", "最高职业"]:
                continue
            current_val = self.player.get(attr, 50)
            if isinstance(val, (int, float)):
                if attr.endswith("等级") and attr not in ["学历等级","最高职业等级"]:
                    self.player[attr] = max(0, val)
                else:
                    self.player[attr] = max(0, current_val + val)
            else:
                self.player[attr] = val
            result_log["效果"][attr] = val

        
