# -*- coding: utf-8 -*-
"""人生模拟器——核心游戏引擎基础模块。

包含玩家初始化、属性上限、天赋生效、年龄衰老、
隐藏体系触发与境界推进等基础逻辑。
"""
import json
import random
import re
from functools import lru_cache
from datetime import datetime
from data.titles import check_titles, apply_title_effects
from data.news import get_random_news as get_news_fn
from career_data import (
    calc_derived_stats,
    pay_salary,
    can_promote,
    apply_promotion,
    PART_TIME_JOBS,
    CAREER_EVENTS,
)
from diary_engine import generate_diary_entry

REALM_BONUS_TABLE = {1: (10, 5), 2: (15, 8), 3: (20, 10), 4: (25, 12), 5: (30, 15), 6: (35, 18), 7: (40, 20), 8: (45, 25), 9: (50, 30)}

# 属性上限分型：能力型（体力/智力/魅力/意志力）普通人终身只能用到 70~85%；
# 资源型（财富/人脉）——财富上限高，靠职业收入与事件共同积累；
# 区间型（快乐/道德）——道德允许负值；生命型（健康）不随时间白送。
ATTR_NATURAL_CAPS = {'体力': 300, '智力': 300, '魅力': 200, '财富': 2000, '快乐': 320, '健康': 160, '道德': 120, '意志力': 300, '运气': 100, '人脉': 260}
# 派生属性归一化使用的"起点"，与 ATTR_NATURAL_CAPS 一起构成归一区间
ATTR_FLOORS = {'体力': 50, '智力': 50, '魅力': 50, '财富': 50, '快乐': 0, '健康': 0, '道德': 0, '意志力': 50, '运气': 0, '人脉': 30}
# 阶梯型属性上限（学历等级 / 职业声望）
ATTR_HARD_CAPS = {'学历': 6, '职业声望': 120}
# 境界对属性上限的放宽（每境）：主属性 > 副属性 > 其他 > 短板
REALM_CAP_PER_REALM = {'primary': 22, 'secondary': 16, 'other': 7, 'weakness': 4}

HIDDEN_SYSTEMS = {'cultivation': {'name': '修仙·超脱', 'icon': '🔮', 'realms': [('凡人', 100, 0), ('开灵', 120, 1), ('筑基', 150, 2), ('金丹', 200, 3), ('元婴', 300, 4), ('化神', 500, 5), ('合体', 800, 6), ('渡劫', 1500, 7), ('大乘', 3000, 8), ('飞升', 9999, 9)], 'trigger_ring': 7, 'main_attr': '智力', 'secondary_attr': '意志力'}, 'vampire': {'name': '血族觉醒', 'icon': '🧛', 'realms': [('人类', 100, 0), ('初拥', 200, 1), ('夜行者', 300, 2), ('血侍', 400, 3), ('血族骑士', 500, 4), ('血之伯爵', 700, 5), ('血之侯爵', 1000, 6), ('血之公爵', 1500, 7), ('血族亲王', 3000, 8), ('血祖', 9999, 9)], 'trigger_ring': 7, 'main_attr': '魅力', 'secondary_attr': '体力'}, 'beast': {'name': '兽化变体', 'icon': '🐺', 'realms': [('人类', 100, 0), ('兽化初显', 120, 1), ('半兽', 150, 2), ('兽血沸腾', 200, 3), ('兽王', 300, 4), ('领主', 500, 5), ('大领主', 800, 6), ('兽皇', 1500, 7), ('远古兽神', 3000, 8), ('万兽之主', 9999, 9)], 'trigger_ring': 7, 'main_attr': '体力', 'secondary_attr': '健康'}, 'mech': {'name': '机械飞升', 'icon': '🤖', 'realms': [('人类', 100, 0), ('义体改造', 130, 1), ('神经接入', 180, 2), ('机械强化', 250, 3), ('半机械', 400, 4), ('智能融合', 600, 5), ('数据意识', 900, 6), ('机械之王', 2000, 7), ('星球意识', 5000, 8), ('宇宙意志', 9999, 9)], 'trigger_ring': 7, 'main_attr': '智力', 'secondary_attr': '财富'}, 'spirit': {'name': '通灵·冥界', 'icon': '👻', 'realms': [('凡人', 100, 0), ('灵觉初开', 110, 1), ('通灵者', 130, 2), ('驱灵师', 170, 3), ('灵界行者', 250, 4), ('灵魂掌控', 400, 5), ('亡灵使者', 700, 6), ('冥界审判官', 1200, 7), ('冥界之主', 3000, 8), ('轮回主宰', 9999, 9)], 'trigger_ring': 7, 'main_attr': '意志力', 'secondary_attr': '智力'}, 'art': {'name': '艺术通神', 'icon': '🎨', 'realms': [('凡人', 100, 0), ('灵感迸发', 110, 1), ('艺术家', 130, 2), ('大师', 170, 3), ('巨匠', 250, 4), ('传奇艺术家', 400, 5), ('理型触碰', 700, 6), ('艺术之神', 1500, 7), ('创世艺术家', 3000, 8), ('理型之主', 9999, 9)], 'trigger_ring': 7, 'main_attr': '魅力', 'secondary_attr': '快乐'}, 'magic': {'name': '魔法奥秘', 'icon': '🧙', 'realms': [('凡人', 100, 0), ('魔力觉醒', 120, 1), ('学徒', 150, 2), ('法师', 200, 3), ('大法师', 350, 4), ('魔导师', 600, 5), ('贤者', 1000, 6), ('传奇法师', 2000, 7), ('半神法师', 4000, 8), ('魔法之神', 9999, 9)], 'trigger_ring': 7, 'main_attr': '智力', 'secondary_attr': '魅力'}, 'psychic': {'name': '异能觉醒', 'icon': '🧬', 'realms': [('凡人', 100, 0), ('异感', 120, 1), ('能力觉醒', 150, 2), ('异能者', 200, 3), ('心灵掌控', 300, 4), ('念力大师', 500, 5), ('领域展开', 800, 6), ('异能之王', 1500, 7), ('超能者', 3000, 8), ('规则改写者', 9999, 9)], 'trigger_ring': 7, 'main_attr': '意志力', 'secondary_attr': '健康'}, 'faith': {'name': '信仰·神性', 'icon': '🛐️', 'realms': [('无信者', 100, 0), ('求道者', 100, 1), ('修士', 110, 2), ('传道者', 120, 3), ('主教', 180, 4), ('教宗', 250, 5), ('圣者', 350, 6), ('半神', 500, 7), ('真神', 1000, 8), ('神王', 9999, 9)], 'trigger_ring': 7, 'main_attr': '道德', 'secondary_attr': '魅力'}}

def get_realm_name(system_id, realm_level):
    sys_def = HIDDEN_SYSTEMS.get(system_id)
    if not sys_def:
        return '未知'
    for name, _, lvl in sys_def['realms']:
        if lvl == realm_level:
            return name
    return sys_def['realms'][-1][0]

def create_player(name):
    return {
        'name': name,
        '年龄': 0,
        '季度': 1,
        '存活': True,
        '回合': 0,
        '体力': 50,
        '智力': 50,
        '魅力': 50,
        '财富': 50,
        '快乐': 50,
        '健康': 80,
        '道德': 25,
        '运气': 50,
        '学历': 0,
        '职业声望': 0,
        '人脉': 30,
        '意志力': 50,
        '冒险_保守': random.randint(-30, 30),
        '理性_感性': random.randint(-30, 30),
        '外向_内向': random.randint(-30, 30),
        '理想_现实': random.randint(-30, 30),
        '传统_前卫': random.randint(-30, 30),
        '天赋': [],
        '天赋列表': [],
        '事件记录': [],
        '选择记录': [],
        '已解锁成就': ['born'],
        '已完成任务': [],
        '已获得称号': [],
        '新闻记录': [],
        '日记记录': [],
        '业力等级': 3,
        '业力名称': '善恶相抵',
        '业力总分': 0,
        '道德': 25,
        '当前结局': '',
        '已解锁结局': [],
        '冒险次数': 0,
        'career_history': [],
        '重开次数': 0,
        '恶业': 0,
        '财业': 0,
        '情业': 0,
        '债业': 0,
        '血业': 0,
        '羁绊': {},
        '当前职业': '',
        '最高职业': '',
        '疾病': [],
        '总生病次数': 0,
        '已康复疾病': [],
        '累计财富波动': 0,
        '财富波动': 0,
        '帮助次数': 0,
        '创业次数': 0,
        '旅行次数': 0,
        '已见事件ID': [],
        '最近事件ID': [],
        '配偶': None,
        '有配偶': False,
        '有孩子': False,
        '孩子数量': 0,
        '婚姻年份': 0,
        '快乐': 50,
        '隐藏体系状态': {},
        'hidden_systems': {},
        'block_hidden': False,
        'main_system': None,
        'secondary_system': None,
        'system_switch_count': 0,
        'fusion_active': False,
        'fusion_system': None,
        'fusion_level': 0,
        'fusion_ending_available': False,
        'fusion_ending_chosen': None,
        'fusion_ending_declined': False,
        'pending_fusion_ending': None,
        'cultivation_actions': 0,
        'has_dan': False,
        'dan_count': 0,
        '血渴值': 0,
        '兽化值': 0,
        '机械度': 0,
        '灵能值': 0,
        '魔力值': 0,
        '异能值': 0,
        '信仰力': 0,
        '神性': 0,
        '周目': 0,
        '累计重开次数': 0,
        'NG+额外天赋槽': 0,
        '当前职业路径': '',
        '职业等级': 0,
        '最高职业等级': 0,
        '最高职业路径': '',
        '体育晋升冷却': 0,
        '低属性季度': 0,
        '兼职中': False,
        '兼职类型': '',
        '兼职转正机会': False,
        '待选择职业': False,
        '考研中': False,
        '考研完成': False,
        '已触发阶段事件': [],
        'flags': {},
        'pending_chains': [],
    }

def apply_talents(player, talents):
    from data.talents import TALENTS, get_random_talents

    _TALENT_BY_ID = {}
    for _v in TALENTS.values():
        _TALENT_BY_ID[_v['id']] = _v
        _TALENT_BY_ID[_v['name']] = _v
    _EFFECT_TO_ATTR = {
        'intelligence': '智力',
        'stamina': '体力',
        'charisma': '魅力',
        'luck': '运气',
        'health': '健康',
        'happiness': '快乐',
        'wealth': '财富',
        'connections': '人脉',
        'willpower': '意志力',
        'moral': '道德',
        'reputation': '职业声望',
        'education': '学历',
    }
    for t in talents:
        if isinstance(t, str):
            tid = t
        elif isinstance(t, dict):
            tid = t.get('id', t.get('name', ''))
        else:
            tid = str(t)
        talent_data = _TALENT_BY_ID.get(tid)
        if not talent_data:
            continue
        effects = talent_data.get('effects', {})
        if '天赋特殊效果' not in player:
            player['天赋特殊效果'] = {}
        for k, v in effects.items():
            if k == 'all_stats':
                for _attr in ('体力', '智力', '魅力', '快乐', '健康', '意志力'):
                    player[_attr] = player.get(_attr, 0) + v
                continue
            if k in _EFFECT_TO_ATTR:
                attr_name = _EFFECT_TO_ATTR[k]
                player[attr_name] = min(ATTR_NATURAL_CAPS.get(attr_name, 100), player.get(attr_name, 0) + v)
                continue
            if k in player['天赋特殊效果']:
                if isinstance(player['天赋特殊效果'][k], (int, float)):
                    player['天赋特殊效果'][k] += v
                    continue
                if not isinstance(v, bool):
                    continue
                player['天赋特殊效果'][k] = v or player['天赋特殊效果'][k]
                continue
            player['天赋特殊效果'][k] = v
        _spec = player.get('天赋特殊效果', {})
        player['天赋特殊效果'] = _spec
        player['天赋'].append({
            'id': tid,
            'name': talent_data.get('name', tid),
            'icon': talent_data.get('icon', '✨'),
            'rarity': talent_data.get('rarity', '普通'),
            'desc': talent_data.get('desc', ''),
        })
        player['天赋列表'].append(talent_data.get('name', tid))

def enforce_attr_caps(player, clip_log=None):
    """属性上限裁剪：自然上限 + 境界放宽；溢出量可写入 clip_log 供平衡性观测。

    分型规则：
      能力型 体力/智力/魅力/意志力 —— 上限较高，普通人终身只能用到 70~85%
      资源型 财富/人脉         —— 财富上限高，由职业收入与事件共同积累
      区间型 快乐/道德         —— 道德允许负值（-120）
      生命型 健康              —— 不随时间白送，只由事件与代价影响
    """
    _main_sys = player.get('main_system')
    _realm = 0
    _sys_attrs = {}
    if _main_sys:
        from data.systems import SYSTEM_DEFINITIONS
        _sys_def = SYSTEM_DEFINITIONS.get(_main_sys, {})
        _realm = player.get('hidden_systems', {}).get(_main_sys, {}).get('realm', 0)
        _sys_attrs = {
            'primary': _sys_def.get('main_attr', ''),
            'secondary': _sys_def.get('secondary_attr', ''),
            'weakness': _sys_def.get('weakness_attr', ''),
        }
    for _attr, _natural in ATTR_NATURAL_CAPS.items():
        if _main_sys and _sys_attrs:
            if _attr == _sys_attrs['primary']:
                _rm = REALM_CAP_PER_REALM['primary']
            elif _attr == _sys_attrs['secondary']:
                _rm = REALM_CAP_PER_REALM['secondary']
            elif _attr == _sys_attrs['weakness']:
                _rm = REALM_CAP_PER_REALM['weakness']
            else:
                _rm = REALM_CAP_PER_REALM['other']
        else:
            _rm = 0
        _max_with_realm = _natural + _realm * _rm
        _cur = player.get(_attr, 50)
        if _cur > _max_with_realm:
            if clip_log is not None:
                clip_log[_attr] = clip_log.get(_attr, 0) + (_cur - _max_with_realm)
            player[_attr] = _max_with_realm
        _floor = -120 if _attr == '道德' else 0
        if player.get(_attr, 50) < _floor:
            player[_attr] = _floor
    for _attr, _cap in ATTR_HARD_CAPS.items():
        _cur = player.get(_attr, 0)
        if _cur > _cap:
            if clip_log is not None:
                clip_log[_attr] = clip_log.get(_attr, 0) + (_cur - _cap)
            player[_attr] = _cap
        elif _cur < 0:
            player[_attr] = 0

def _talent_gain(val, per=1.0, lo=1):
    """天赋效果值 -> 一次性整数收益（避免 int() 截断为 0，导致天赋形同虚设）"""
    return max(lo, int(abs(val) * per + 0.5))


_TALENT_YEARLY_KEYS = {
    'efficiency', 'work_income_bonus', 'tech_income_bonus', 'academic_certain',
    'childhood_bonus', 'salary_bonus', 'luck_mult', 'saving_bonus',
    'travel_bonus', 'adventure_income_bonus', 'night_bonus', 'study_abroad_bonus',
    'passive_income_bonus', 'investment_bonus', 'happiness_resist', 'will_resist',
}
_TALENT_YEARLY_INTERVAL = {'luck_mult': 2}


def _talent_yearly_gate(player, key):
    """同一自然年内同一被动天赋只结算一次（少数键为两年一次）"""
    marks = player.setdefault('天赋年度标记', {})
    age = player.get('年龄', 0)
    last = marks.get(key)
    if last is not None and age - last < _TALENT_YEARLY_INTERVAL.get(key, 1):
        return False
    marks[key] = age
    return True


def consume_talent_effects(player, choice_text, event_title):
    """在每次事件选择时消费天赋特殊效果 - 使用字典分发优化"""
    te = player.get('天赋特殊效果', {})
    if not te:
        return None
    age = player.get('年龄', 0)

    def _add(attr, val):
        player[attr] = player.get(attr, 50) + val

    def _investment_bonus(val):
        if random.random() < 0.2:
            _add('财富', min(100, 5 + int(player.get('财富', 50) * val * 0.1)))
        return None

    def _salary_bonus(val):
        _add('职业声望', _talent_gain(val, 6))
        return None

    def _tech_income_bonus(val):
        if player.get('当前职业路径') == '科技':
            _add('财富', _talent_gain(val, 10))
        return None

    def _adventure_income_bonus(val):
        _add('财富', _talent_gain(val, 12))
        return None

    def _childhood_bonus(val):
        if age < 18:
            _add('智力', _talent_gain(val, 2))
            _add('体力', _talent_gain(val, 2))
        return None

    def _study_abroad_bonus(val):
        _add('智力', _talent_gain(val, 0.5))
        return None

    def _night_bonus(val):
        _add('智力', _talent_gain(val, 5))
        return None

    def _efficiency(val):
        if not player.get('当前职业路径'):
            return None
        _step = _talent_gain(val, 5)
        _add('职业声望', _step if val >= 0 else -_step)
        return None

    def _saving_bonus(val):
        _add('财富', _talent_gain(val, 30))
        return None

    def _travel_bonus(val):
        _add('快乐', _talent_gain(val, 12))
        return None

    def _luck_mult(val):
        _add('运气', _talent_gain(val, 0.5))
        return None

    def _passive_income_bonus(val):
        _add('财富', _talent_gain(val, 8))
        return None

    def _work_income_bonus(val):
        if player.get('当前职业路径'):
            _add('财富', _talent_gain(val, 30))
        return None

    def _academic_certain(val):
        if age <= 22:
            _add('智力', 1)
        return None

    def _happiness_resist(val):
        if player.get('快乐', 50) < 50:
            _add('快乐', _talent_gain(val, 4))
        return None

    def _will_resist(val):
        if player.get('意志力', 50) < 50:
            _add('意志力', _talent_gain(val, 4))
        return None

    def _heal_mult(val):
        diseases = player.get('疾病', [])
        if diseases and random.random() < 0.5:
            recovered = diseases.pop(0)
            player.setdefault('已康复疾病', []).append(recovered)
        return None

    def _explore_bonus(val):
        if any(w in event_title for w in ('探索', '发现', '冒险')):
            _add('智力', _talent_gain(val, 5))
            _add('运气', _talent_gain(val, 5))
        return None

    def _adventure_mult(val):
        if any(w in event_title for w in ('探索', '冒险', '发现', '秘境', '遗迹', '旅程', '远行')):
            _add('智力', _talent_gain(val, 1))
        return None

    def _explore_penalty(val):
        if any(w in event_title for w in ('探索', '陌生', '迷路')):
            penalty = _talent_gain(val, 5)
            player['智力'] = max(0, player.get('智力', 50) - penalty)
            player['运气'] = max(0, player.get('运气', 50) - penalty)
        return None

    def _craft_bonus(val):
        _kw = ('手工', '制作', '修理', 'DIY', '组装', '搭建', '雕刻', '编织', '木工',
               '修补', '动手', '自制', '手艺', '酿', '做家务', '装修', '修族谱', '园艺', '种子')
        if any(w in event_title for w in _kw) or any(w in choice_text for w in _kw):
            _add('智力', _talent_gain(val, 1))
        return None

    def _culture_bonus(val):
        if any(w in event_title for w in ('阅读', '写作', '学习', '文学', '创作', '演讲', '朗诵', '文艺')):
            _add('智力', _talent_gain(val, 1.5))
        return None

    def _communication_bonus(val):
        if any(w in event_title for w in ('社交', '交流')) or any(w in choice_text for w in ('交流', '对话', '聊天', '谈判', '演讲', '沟通', '说服', '协商')):
            _add('人脉', _talent_gain(val, 5))
        return None

    def _reading_bonus(val):
        if any(w in event_title for w in ('阅读', '看书', '学习', '求知', '读书', '文献', '书籍', '知识')):
            _add('智力', _talent_gain(val, 2.5))
        return None

    def _cost_reduction(val):
        if any(w in choice_text for w in ('购买', '消费', '投资', '花费', '购物', '开销', '买', '支出', '付款', '下单', '缴费', '学费', '随礼', '礼金', '装修')):
            _add('财富', _talent_gain(val, 35))
        return None

    def _study_bonus(val):
        if any(w in event_title for w in ('学习', '考试', '读书', '培训', '课程', '作业', '复习', '备考', '上学', '课')):
            _add('智力', _talent_gain(val, 1))
        return None

    def _social_bonus(val):
        if any(w in event_title for w in ('社交', '聚会', '团队', '合作', '交流', '朋友', '同学', '同事', '结交', '社团')):
            _add('人脉', _talent_gain(val, 8))
        return None

    def _sport_bonus(val):
        if any(w in event_title for w in ('运动', '比赛', '训练', '健身', '体育', '锻炼', '跑步', '球', '赛事')):
            _add('体力', _talent_gain(val, 8))
        return None

    def _art_bonus(val):
        if any(w in event_title for w in ('艺术', '创作', '表演', '展览', '音乐', '绘画', '作品', '设计', '美术')):
            _add('快乐', _talent_gain(val, 1))
        return None

    def _performance_bonus(val):
        if any(w in event_title for w in ('表演', '唱歌', '演出', '才艺', '音乐', '舞台', '演奏', '乐器')) or any(w in choice_text for w in ('唱歌', '演唱', '表演', '演奏', '跳舞')):
            _add('快乐', _talent_gain(val, 6))
        return None

    DISPATCH = {
        'investment_bonus': _investment_bonus,
        'salary_bonus': _salary_bonus,
        'tech_income_bonus': _tech_income_bonus,
        'adventure_income_bonus': _adventure_income_bonus,
        'childhood_bonus': _childhood_bonus,
        'study_abroad_bonus': _study_abroad_bonus,
        'night_bonus': _night_bonus,
        'efficiency': _efficiency,
        'saving_bonus': _saving_bonus,
        'travel_bonus': _travel_bonus,
        'explore_bonus': _explore_bonus,
        'craft_bonus': _craft_bonus,
        'culture_bonus': _culture_bonus,
        'communication_bonus': _communication_bonus,
        'academic_certain': _academic_certain,
        'heal_mult': _heal_mult,
        'adventure_mult': _adventure_mult,
        'explore_penalty': _explore_penalty,
        'cost_reduction': _cost_reduction,
        'study_bonus': _study_bonus,
        'social_bonus': _social_bonus,
        'sport_bonus': _sport_bonus,
        'art_bonus': _art_bonus,
        'performance_bonus': _performance_bonus,
        'luck_mult': _luck_mult,
        'passive_income_bonus': _passive_income_bonus,
        'work_income_bonus': _work_income_bonus,
        'reading_bonus': _reading_bonus,
        'happiness_resist': _happiness_resist,
        'will_resist': _will_resist,
    }

    for key, val in list(te.items()):
        if isinstance(val, bool):
            val = 1.0 if val else 0.0
        if not isinstance(val, (int, float)) or val == 0:
            continue
        handler = DISPATCH.get(key)
        if not handler:
            continue
        if key in _TALENT_YEARLY_KEYS and not _talent_yearly_gate(player, key):
            continue
        handler(val)

def calculate_ng_retain(player):
    """计算一局结束后可继承的成就/属性"""
    playthrough = player.get('累计重开次数', 0)
    retained = {'成就保留': list(set(player.get('已解锁成就', [])))}
    retained['累计重开次数'] = playthrough + 1
    retained['周目'] = player.get('周目', 0) + 1
    retained['NG+额外天赋槽'] = min(playthrough // 3, 3)
    return retained

def apply_ng_bonus(player, stats):
    """在新开局时应用NG+增益"""
    try:
        pt = int(stats.get('累计重开次数', stats.get('playthrough', 0)))
    except (TypeError, ValueError):
        pt = 0
    pt = max(0, min(pt, 999))
    if pt <= 0:
        return
    player['周目'] = pt
    player['累计重开次数'] = pt
    player['NG+额外天赋槽'] = stats.get('NG+额外天赋槽', min(pt // 3, 3))
    if pt >= 1:
        bonus = min(pt * 3, 30)
        for a in ('体力', '智力', '魅力', '快乐', '健康'):
            player[a] = min(100, player.get(a, 50) + bonus)
    player['财富'] = min(200, player.get('财富', 50) + pt * 10)
    kept = stats.get('成就保留', [])
    if kept:
        player['已解锁成就'] = list(set(player.get('已解锁成就', []) + kept))
    if pt >= 3:
        if 'ng_warrior' not in player.get('已获得称号', []):
            player['已获得称号'].append('ng_warrior')
            return
        return

def get_ng_talent_slots(playthrough):
    base = 3
    extra = min(playthrough // 3, 3)
    return base + extra

def filter_talents_by_playthrough(talent_list, playthrough):
    """根据周目过滤天赋池 (支持中文数字)"""
    _CN_NUM = {'零': 0, '一': 1, '二': 2, '两': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}
    available = []
    locked = []
    for t in talent_list:
        cond = t.get('unlock_condition', '')
        t = dict(t)
        if not cond:
            t['locked'] = False
            available.append(t)
            continue
        req = None
        for cn, num in _CN_NUM.items():
            if cn + '周目+' in cond:
                req = num
                break
        if req is None:
            # 非周目类解锁条件（如"活到100岁x3次"）无法在本函数判定，保持可抽取
            t['locked'] = False
            available.append(t)
        elif playthrough >= req:
            t['locked'] = False
            available.append(t)
        else:
            t['locked'] = True
            t['lock_reason'] = '需要{}周目以上 (当前{}周目)'.format(req, playthrough)
            locked.append(t)
        continue
    return {
        'available': available,
        'locked': locked,
        'max_select': get_ng_talent_slots(playthrough),
    }

def apply_aging(player, years):
    age = player['年龄']
    te = player.get('天赋特殊效果', {})
    _regen_h = player.get('天赋特殊效果', {}).get('health_regen', 0)
    if _regen_h:
        player['健康'] = player.get('健康', 50) + int(_regen_h * years)
    _regen_ha = player.get('天赋特殊效果', {}).get('happiness_regen', 0)
    if _regen_ha:
        player['快乐'] = player.get('快乐', 50) + int(_regen_ha * years)
    aging_mult = max(0.0, float(te.get('aging_rate', 1.0)))
    years_eff = max(1, int(years))
    # 早逝只发生在体质明显虚弱时。保留原有的抽样次数，避免改变既有
    # 固定种子模拟的随机序列。
    _frail = min(player.get('健康', 50), player.get('体力', 50)) <= 20
    if age <= 20:
        if random.random() < 0.0005 * years_eff and _frail:
            player['存活'] = False
            player['死亡原因'] = '先天体弱'
    elif age <= 40:
        if random.random() < 0.001 * years_eff:
            if random.random() < 0.3 and _frail:
                player['存活'] = False
                player['死亡原因'] = '久病早逝'
    if years_eff <= 0:
        years_eff = 1
    if age < 35:
        decay_rate = 0
    elif age < 45:
        decay_rate = 0.1
    elif age < 55:
        decay_rate = 0.2
    elif age < 60:
        decay_rate = 0.4
    elif age < 65:
        decay_rate = 0.7
    elif age < 70:
        decay_rate = 1.2
    elif age < 75:
        decay_rate = 2.0
    elif age < 80:
        decay_rate = 3.0
    elif age < 85:
        decay_rate = 4.5
    elif age < 90:
        decay_rate = 6.0
    elif age < 100:
        decay_rate = 12.0
    else:
        decay_rate = 18.0
    total_decay = decay_rate * years_eff * aging_mult
    _main_sys = player.get('main_system')
    _realm = 0
    if _main_sys:
        _realm = player.get('hidden_systems', {}).get(_main_sys, {}).get('realm', 0)
    if _realm >= 9:
        aging_protect = 0.0
    elif _realm >= 7:
        aging_protect = 0.3
    elif _realm >= 5:
        aging_protect = 0.5
    elif _realm >= 3:
        aging_protect = 0.7
    else:
        aging_protect = 1.0
    player['体力'] = max(0, player.get('体力', 50) - int(total_decay * aging_protect))
    player['健康'] = max(0, player.get('健康', 50) - int(total_decay * 0.4 * aging_protect))
    if age < 50:
        # 基线回归：不再随时间白送属性，只把明显偏低的健康/体力拉回基线
        if player.get('健康', 50) < 60:
            player['健康'] = min(60, player.get('健康', 50) + int(1 * years_eff))
        if player.get('体力', 50) < 40:
            player['体力'] = min(40, player.get('体力', 50) + int(1 * years_eff))
    if age >= 50:
        _p50 = aging_protect
        player['魅力'] = max(0, player.get('魅力', 50) - int(total_decay * 0.4 * _p50))
        player['快乐'] = max(0, player.get('快乐', 50) - int(total_decay * 0.2 * _p50))
    if age >= 60:
        _p60 = aging_protect
        player['魅力'] = max(0, player.get('魅力', 50) - int(total_decay * 0.6 * _p60))
        player['智力'] = max(0, player.get('智力', 50) - int(total_decay * 0.5 * _p60))
        player['体力'] = max(0, player.get('体力', 50) - int(total_decay * 0.3 * _p60))
    _wd_mult = max(0.4, 1.0 - _realm * 0.1) if _realm > 0 else 1.0
    # 生活成本：随年龄上升（18 岁前由家庭承担，50/65 岁后医疗与养老开销增加）
    _living = 0.0
    if age >= 18:
        _living += 5.0
    if age >= 50:
        _living += 5.0
    if age >= 65:
        _living += 5.0
    _living += len(player.get('疾病', []) or []) * 1.5
    if age >= 18:
        player['财富'] = max(0, player.get('财富', 50) - int(years * _living * _wd_mult))
    if player.get('快乐', 50) > 0 and player.get('有配偶', False):
        dec = 2 if age >= 50 else 1
        player['快乐'] = max(10, player['快乐'] - years * dec)
    if age >= 50 and random.random() < 0.1 * years:
        pool = ['高血压', '高血脂', '关节炎', '白内障', '听力下降']
        if age >= 60:
            pool += ['心脏病', '糖尿病', '骨质疏松', '老年痴呆', '中风']
        if age >= 70:
            pool += ['癌症', '帕金森', '肾衰竭', '阿尔茨海默']
        disease = random.choice(pool)
        existing = player.get('疾病', [])
        if disease not in existing:
            existing.append(disease)
            player['疾病'] = existing
            player['总生病次数'] = player.get('总生病次数', 0) + 1
    base_death = 0
    if age >= 100:
        base_death = 30
    elif age >= 95:
        base_death = 20
    elif age >= 90:
        base_death = 12
    elif age >= 85:
        base_death = 8
    elif age >= 80:
        base_death = 5
    elif age >= 75:
        base_death = 3
    elif age >= 70:
        base_death = 1.5
    diseases = player.get('疾病', [])
    disease_bonus = len(diseases) * 2
    health = player.get('健康', 50)
    stamina = player.get('体力', 50)
    weak_bonus = max(0, (50 - min(health, stamina)) // 5)
    total_chance = base_death + disease_bonus + weak_bonus
    # 境界 3 起累积的寿命加成：直接降低老年死亡概率（最高减免 60%）
    _lifespan_bonus = player.get('寿命加成', 0) or 0
    if isinstance(_lifespan_bonus, (int, float)) and _lifespan_bonus > 0:
        total_chance *= max(0.4, 1 - min(_lifespan_bonus, 400) / 1000.0)
    if total_chance > 0 and random.random() * 100 < total_chance:
        player['存活'] = False
        player['死亡原因'] = '衰老死亡'
    # ① 境界回春：只把被老化和事件掏空的体力/健康抬回"境界基线"，不再无限叠加
    main_sys = player.get('main_system')
    _realm_now = 0
    if main_sys:
        _realm_now = player.get('hidden_systems', {}).get(main_sys, {}).get('realm', 0)
    if player.get('存活', True) and _realm_now > 0:
        _revive = 40 + _realm_now * 3
        if player.get('体力', 50) < _revive:
            player['体力'] = _revive
        if player.get('健康', 50) < _revive:
            player['健康'] = _revive
    # ② 先记录"归零"状态（护盾之后、最低值兜底之前），再做死亡判定，
    #    避免旧实现里"先兜底成 5 再判断 <=0"导致属性归零却仍然存活。
    _health_low = player.get('健康', 50) <= 0
    _stamina_low = player.get('体力', 50) <= 0
    _floor = 5 if player.get('存活', True) else 0
    for k in ('体力', '智力', '魅力', '快乐', '健康', '意志力', '运气'):
        player[k] = max(_floor, int(player.get(k, 50)))
    for k in ('财富', '道德', '人脉', '职业声望'):
        player[k] = max(-100, int(player.get(k, 0)))
    # ③ 死亡判定：境界越高越难因属性枯竭而死，境界 9（飞升）不再受此约束
    if _realm_now >= 9:
        pass
    elif _realm_now >= 7:
        if _health_low and _stamina_low:
            player['存活'] = False
    elif _realm_now >= 5:
        if _health_low and _stamina_low:
            player['存活'] = False
        elif _health_low or _stamina_low:
            bad_quarters = player.get('低属性季度', 0) + 1
            player['低属性季度'] = bad_quarters
            if bad_quarters >= 8:
                player['存活'] = False
        else:
            # 该计数表示“连续低属性季度”，恢复后必须清零；
            # 否则一生中累计八次低属性也会被误判为连续八次。
            player['低属性季度'] = 0
    elif _realm_now >= 3:
        if _health_low or _stamina_low:
            player['存活'] = False
    else:
        if _health_low or _stamina_low:
            player['存活'] = False
    if main_sys:
        enforce_attr_caps(player)

@lru_cache(maxsize=4096)
def get_event_system(event_id):
    """Map event IDs to their hidden system"""
    base_id = event_id.replace('_01', '') if event_id.endswith('_01') else event_id
    mapping = {
        'breakthrough': 'cultivation',
        'cult_alchemy': 'cultivation',
        'cult_ascension_trial': 'cultivation',
        'cult_awaken': 'cultivation',
        'cult_breakthrough_01': 'cultivation',
        'cult_dou': 'cultivation',
        'cult_dragon_pulse': 'cultivation',
        'cult_forum': 'cultivation',
        'cult_foundation': 'cultivation',
        'cult_insight': 'cultivation',
        'cult_meditate': 'cultivation',
        'cult_pill': 'cultivation',
        'cult_relic': 'cultivation',
        'cult_secret': 'cultivation',
        'cult_sect_war': 'cultivation',
        'cult_spirit_beast': 'cultivation',
        'cult_treasure_01': 'cultivation',
        'cult_tribulation': 'cultivation',
        'cult_tribulation_01': 'cultivation',
        'cultivate_action': 'cultivation',
        'dan_recipe': 'cultivation',
        'dream_strange': 'cultivation',
        'heart_demon': 'cultivation',
        'hermit_meet': 'cultivation',
        'old_book': 'cultivation',
        'tribulation': 'cultivation',
        'blood_curse': 'vampire',
        'blood_feast': 'vampire',
        'blood_thirst': 'vampire',
        'crimson_ritual': 'vampire',
        'hunt_action': 'vampire',
        'initiation': 'vampire',
        'mysterious_stranger': 'vampire',
        'sun_pain': 'vampire',
        'vamp_bite': 'vampire',
        'vamp_blood_contract': 'vampire',
        'vamp_bloodline': 'vampire',
        'vamp_bloodlust': 'vampire',
        'vamp_daywalker': 'vampire',
        'vamp_elder': 'vampire',
        'vamp_hide': 'vampire',
        'vamp_masquerade': 'vampire',
        'vamp_night_school': 'vampire',
        'vampire_coven': 'vampire',
        'vampire_feast_01': 'vampire',
        'vampire_hunter_01': 'vampire',
        'vampire_throne': 'vampire',
        'beast_alpha': 'beast',
        'beast_ancient': 'beast',
        'beast_ancient_spirit': 'beast',
        'beast_anger': 'beast',
        'beast_apotheosis': 'beast',
        'beast_berserk': 'beast',
        'beast_evolution': 'beast',
        'beast_feral': 'beast',
        'beast_hunt': 'beast',
        'beast_moon_01': 'beast',
        'beast_pack_01': 'beast',
        'beast_pack_war': 'beast',
        'beast_primal': 'beast',
        'beast_senses': 'beast',
        'beast_territory': 'beast',
        'beast_transform': 'beast',
        'moon_howl': 'beast',
        'pack_call': 'beast',
        'wild_call': 'beast',
        'ai_consciousness': 'mech',
        'ai_partner': 'mech',
        'brain_computer': 'mech',
        'cyber_limb': 'mech',
        'cyber_offer': 'mech',
        'mech_ai_01': 'mech',
        'mech_ai_revolt': 'mech',
        'mech_ascension': 'mech',
        'mech_clinic': 'mech',
        'mech_combat': 'mech',
        'mech_discrimination': 'mech',
        'mech_nanite': 'mech',
        'mech_overlord': 'mech',
        'mech_techno_king': 'mech',
        'mech_upgrade_01': 'mech',
        'mech_upload': 'mech',
        'nanite_infection': 'mech',
        'neural_upgrade': 'mech',
        'tech_fascination': 'mech',
        'ghost_sight': 'spirit',
        'reincarnation_secret': 'spirit',
        'seance': 'spirit',
        'soul_wandering': 'spirit',
        'spirit_army': 'spirit',
        'spirit_contact': 'spirit',
        'spirit_gate': 'spirit',
        'spirit_ghost_01': 'spirit',
        'spirit_judgment': 'spirit',
        'spirit_possession': 'spirit',
        'spirit_ritual_01': 'spirit',
        'spirit_stone': 'spirit',
        'alien_artifact': 'art',
        'art_block': 'art',
        'art_competition': 'art',
        'art_crisis': 'art',
        'art_exhibition_01': 'art',
        'art_immortal': 'art',
        'art_masterpiece_01': 'art',
        'art_recognition': 'art',
        'art_revolution': 'art',
        'art_salon': 'art',
        'artistic_spark': 'art',
        'exhibition': 'art',
        'masterpiece': 'art',
        'muse_encounter': 'art',
        'ancient_text': 'magic',
        'elemental_attunement': 'magic',
        'mag_duel': 'magic',
        'mag_elemental': 'magic',
        'mag_forbidden': 'magic',
        'magic_apprentice': 'magic',
        'magic_duel_01': 'magic',
        'magic_forbidden': 'magic',
        'magic_inkling': 'magic',
        'magic_realm': 'magic',
        'magic_spell_01': 'magic',
        'magic_tower': 'magic',
        'spellbook': 'magic',
        'mind_control': 'psychic',
        'psi_academy': 'psychic',
        'psi_agency': 'psychic',
        'psi_awakened_one': 'psychic',
        'psi_awakening': 'psychic',
        'psi_awakening_crisis': 'psychic',
        'psi_government': 'psychic',
        'psi_overload': 'psychic',
        'psi_precognitive': 'psychic',
        'psi_telekinesis': 'psychic',
        'psi_telekinesis_adv': 'psychic',
        'psi_telepathy': 'psychic',
        'psi_telepathy_net': 'psychic',
        'psi_training': 'psychic',
        'psychic_power_01': 'psychic',
        'psychic_vision_01': 'psychic',
        'strange_event': 'psychic',
        'divine_call': 'faith',
        'faith_apotheosis': 'faith',
        'faith_crusade': 'faith',
        'faith_deification': 'faith',
        'faith_doubt': 'faith',
        'faith_heresy': 'faith',
        'faith_holy_war': 'faith',
        'faith_miracle_event': 'faith',
        'faith_pantheon': 'faith',
        'faith_prayer_01': 'faith',
        'faith_preach': 'faith',
        'faith_prophecy': 'faith',
        'faith_temple_01': 'faith',
        'holy_pilgrimage': 'faith',
        'miracle': 'faith',
        'spr_exorcism': 'spirit',
        'spr_medium': 'spirit',
        'spr_reincarnation': 'spirit',
        'inner_demon': 'cultivation',
        'tribulation_aid': 'cultivation',
        'immortal_herb': 'cultivation',
        'immortal_legacy': 'cultivation',
        'hidden_temple': 'cultivation',
        'mysterious_mentor': 'cultivation',
        'dragon_encounter': 'cultivation',
        'secret_garden': 'cultivation',
        'system_awakening_01': 'cultivation',
        'system_conflict_01': 'faith',
        'system_legacy_01': 'cultivation',
        'system_master_01': 'cultivation',
        'system_trial_01': 'cultivation',
        'sys_ancient_knowledge': 'cultivation',
        'sys_conflict_duel': 'faith',
        'sys_fusion_insight': 'cultivation',
        'time_capsule': 'art',
        'time_travel': 'magic',
        'future_glimpse': 'psychic',
        'underground_city': 'mech',
        'dimensional_rift': 'magic',
        'heresy_trial': 'faith',
        'switch_awakening': 'cross_system',
        'fusion_opportunity': 'cross_system',
        'switch_pain': 'cross_system',
        'fusion_mastery': 'cross_system',
    }
    if event_id in mapping:
        return mapping[event_id]
    if event_id.startswith('sys_'):
        parts = event_id.split('_', 2)
        if len(parts) >= 2:
            sn = parts[1]
            sm = {
                'cultivation': 'cultivation',
                'vampire': 'vampire',
                'beast': 'beast',
                'mech': 'mech',
                'spirit': 'spirit',
                'art': 'art',
                'magic': 'magic',
                'psychic': 'psychic',
                'faith': 'faith',
            }
            if sn in sm:
                return sm[sn]
    prefix_to_sys = {
        'cult_': 'cultivation',
        'vamp_': 'vampire',
        'beast_': 'beast',
        'mech_': 'mech',
        'spirit_': 'spirit',
        'art_': 'art',
        'magic_': 'magic',
        'psi_': 'psychic',
        'faith_': 'faith',
        'spr_': 'spirit',
        'mag_': 'magic',
        'system_': 'cultivation',
        'psychic_': 'psychic',
        'vampire_': 'vampire',
        'cultivation_': 'cultivation',
    }
    for prefix, sys_name in prefix_to_sys.items():
        if event_id.startswith(prefix):
            return sys_name
    return None

@lru_cache(maxsize=1)
def get_system_initial_events():
    """Return event IDs that mark the initial awakening of each system"""
    return {
        'dream_strange': 'cultivation',
        'old_book': 'cultivation',
        'hermit_meet': 'cultivation',
        'sun_pain': 'vampire',
        'blood_thirst': 'vampire',
        'mysterious_stranger': 'vampire',
        'beast_anger': 'beast',
        'wild_call': 'beast',
        'tech_fascination': 'mech',
        'cyber_offer': 'mech',
        'ghost_sight': 'spirit',
        'spirit_contact': 'spirit',
        'artistic_spark': 'art',
        'muse_encounter': 'art',
        'magic_inkling': 'magic',
        'ancient_text': 'magic',
        'strange_event': 'psychic',
        'psi_awakening': 'psychic',
        'divine_call': 'faith',
        'miracle': 'faith',
    }

def check_hidden_triggers(player, event_id, choice_idx):
    """Check if a hidden system event can appear (called from pick_hidden_event)
    choice_idx is only used for fine-grained choice-based triggers"""
    from game_engine_base import get_event_system
    from data.events import check_event_requirements, realm_tier_matches, get_event_by_id
    _ev = get_event_by_id(event_id)
    if _ev is not None:
        _completed = set(player.get('completed_events', [])) | set(player.get('已见过事件ID', []))
        if not check_event_requirements(_ev, player, _completed):
            return False
        if not realm_tier_matches(_ev, player):
            return False
    main = player.get('main_system')
    if main:
        ev_sys = get_event_system(event_id)
        if ev_sys and ev_sys != main:
            if ev_sys == player.get('secondary_system') and random.random() < 0.3:
                pass
            elif event_id.startswith('switch_') or event_id.startswith('fusion_') or event_id.startswith('system_'):
                pass
            else:
                return False
    initial = get_system_initial_events()
    base_id = event_id.replace('_01', '') if event_id.endswith('_01') else event_id
    if base_id in initial or event_id in initial:
        target_sys = initial.get(base_id) or initial.get(event_id)
        if main and main != target_sys:
            return False
        age = player.get('年龄', 0)
        prob = min(65, 15 + int(age * 0.5))
        _sys_attr_map = {
            'cultivation': ['智力', '意志力'],
            'vampire': ['魅力', '体力'],
            'beast': ['体力', '健康'],
            'mech': ['智力', '财富'],
            'spirit': ['意志力', '智力'],
            'art': ['魅力', '快乐'],
            'magic': ['智力', '魅力'],
            'psychic': ['意志力', '健康'],
            'faith': ['道德', '魅力'],
        }
        _attrs = _sys_attr_map.get(target_sys, [])
        for _a in _attrs:
            _v = player.get(_a, 50)
            prob += min(20, max(0, ((_v - 50) // 5) * 2))
        if not player.get('main_system'):
            prob = int(prob * 0.85)
        if player.get('运气', 50) >= 80:
            prob += 8
        if any(t in str(player.get('天赋', [])) for t in ('lucky', 'chosen')):
            prob += 8
        talent_names = [t.get('name', '') for t in player.get('天赋', []) if isinstance(t, dict)]
        if target_sys == 'cultivation':
            if any(t in talent_names for t in ('天才', '先知')):
                prob += 30
            if '神童' in talent_names:
                prob += 20
            if player.get('智力', 50) >= 80:
                prob += 5
        elif target_sys == 'vampire':
            if any(t in talent_names for t in ('倾城之貌', '完美基因')):
                prob += 30
            if '天生丽质' in talent_names:
                prob += 20
            if player.get('魅力', 50) >= 80:
                prob += 5
        elif target_sys == 'beast':
            if any(t in talent_names for t in ('奥运体质', '运动健将')):
                prob += 30
            if any(t in talent_names for t in ('钢铁意志', '运动达人')):
                prob += 20
            if player.get('体力', 50) >= 80:
                prob += 5
        elif target_sys == 'mech':
            if any(t in talent_names for t in ('编程高手', '学者')):
                prob += 30
            if '天才' in talent_names:
                prob += 15
            if player.get('智力', 50) >= 85:
                prob += 5
        elif target_sys == 'spirit':
            if any(t in talent_names for t in ('钢铁之心', '钢铁意志')):
                prob += 30
            if '先知' in talent_names:
                prob += 15
            if player.get('意志力', 50) >= 80:
                prob += 5
        elif target_sys == 'art':
            if any(t in talent_names for t in ('艺术天赋', '音乐天才')):
                prob += 30
            if any(t in talent_names for t in ('完美基因', '音乐细胞')):
                prob += 15
            if player.get('魅力', 50) >= 80:
                prob += 5
        elif target_sys == 'magic':
            if any(t in talent_names for t in ('先知', '语言天赋')):
                prob += 30
            if '天才' in talent_names:
                prob += 15
            if player.get('智力', 50) >= 80:
                prob += 5
        elif target_sys == 'psychic':
            if any(t in talent_names for t in ('完美基因', '钢铁之心')):
                prob += 30
            if '先知' in talent_names:
                prob += 15
            if player.get('意志力', 50) >= 80:
                prob += 5
        elif target_sys == 'faith':
            if any(t in talent_names for t in ('社交达人', '人脉王')):
                prob += 30
            if '社交蝴蝶' in talent_names:
                prob += 15
            if player.get('魅力', 50) >= 75:
                prob += 5
        prob = min(prob, 45)
        return random.randint(1, 100) <= prob
    ev_sys = get_event_system(event_id)
    if ev_sys:
        sys_data = player.get('hidden_systems', {}).get(ev_sys, {})
        realm = sys_data.get('realm', 0)
        ring = sys_data.get('ring', 0)
        if not main:
            return False
        if main != ev_sys:
            return False
        if event_id in ('breakthrough', 'tribulation', 'cult_breakthrough', 'cult_tribulation'):
            return realm >= 3
        if event_id in ('dan_recipe', 'cult_alchemy'):
            return ring >= 2
        if event_id in ('heart_demon', 'cult_dou', 'magic_duel', 'magic_forbidden'):
            return realm >= 2
        if event_id in ('initiation', 'vamp_bite', 'vampire_feast', 'beast_transform', 'beast_evolution', 'spirit_gate', 'spirit_army', 'mech_overlord', 'faith_holy_war', 'psi_overload'):
            return realm >= 1
        return realm >= 1
    return True

def apply_system_progress(player, event_id, choice_idx, choice):
    """Apply system progress when player triggers a hidden system event"""
    from game_engine_base import get_event_system
    ev_sys = get_event_system(event_id)
    if not ev_sys:
        return None

    systems = player.get('hidden_systems', {})
    if ev_sys not in systems:
        systems[ev_sys] = {'ring': 0, 'realm': 0, 'progress': 0, 'flags': {}}
    sys_data = systems[ev_sys]

    initial = {
        'dream_strange': 'cultivation',
        'old_book': 'cultivation',
        'hermit_meet': 'cultivation',
        'sun_pain': 'vampire',
        'blood_thirst': 'vampire',
        'mysterious_stranger': 'vampire',
        'beast_anger': 'beast',
        'wild_call': 'beast',
        'tech_fascination': 'mech',
        'cyber_offer': 'mech',
        'ghost_sight': 'spirit',
        'spirit_contact': 'spirit',
        'artistic_spark': 'art',
        'muse_encounter': 'art',
        'magic_inkling': 'magic',
        'ancient_text': 'magic',
        'strange_event': 'psychic',
        **{'psi_awakening': 'psychic', 'divine_call': 'faith', 'miracle': 'faith'},
    }

    base_id = event_id.replace('_01', '') if event_id.endswith('_01') else event_id
    if (base_id in initial or event_id in initial) and not player.get('main_system'):
        player['main_system'] = ev_sys
        sys_data['realm'] = max(sys_data.get('realm', 0), 1)

    ring_up = False
    realm_up = False
    progress_amt = 0
    _tier_m = re.search(r'_(low|mid|high)_\d+$', event_id)

    if ev_sys == 'cultivation':
        base_id = event_id.replace('_01', '') if event_id.endswith('_01') else event_id
        if event_id in ('dream_strange', 'old_book', 'hermit_meet') and choice_idx in (0, 2):
            sys_data['ring'] = max(sys_data.get('ring', 0), 1)
            ring_up = True
            if event_id == 'dream_strange':
                player['意志力'] = player.get('意志力', 50) + 5
            if event_id == 'old_book':
                player['has_dan'] = True
            if event_id == 'hermit_meet':
                player['智力'] = player.get('智力', 50) + 5
        if event_id in ('cultivate_action', 'cult_meditate', 'cult_secret', 'cult_foundation') and choice_idx == 0:
            progress_amt = 50 + random.randint(0, 50)
        if event_id in ('breakthrough', 'cult_breakthrough') and choice_idx == 0:
            realm_up = True
    elif ev_sys == 'vampire':
        base_id = event_id.replace('_01', '') if event_id.endswith('_01') else event_id
        if base_id == 'sun_pain' and choice_idx in (1, 2):
            sys_data['ring'] = max(sys_data.get('ring', 0), 1)
            ring_up = True
        if base_id in ('hunt_action', 'vamp_bite', 'vamp_bloodlust') and choice_idx == 0:
            progress_amt = 40 + random.randint(0, 40)
        if base_id == 'initiation' and choice_idx == 0:
            realm_up = True
    elif ev_sys == 'beast':
        base_id = event_id.replace('_01', '') if event_id.endswith('_01') else event_id
        if base_id == 'beast_anger' and choice_idx in (0, 2):
            sys_data['ring'] = max(sys_data.get('ring', 0), 1)
            ring_up = True
        if base_id in ('beast_hunt', 'beast_transform', 'beast_senses', 'beast_primal') and choice_idx == 0:
            progress_amt = 40 + random.randint(0, 40)
        if base_id == 'beast_evolution' and choice_idx == 0:
            realm_up = True
    elif ev_sys == 'mech':
        base_id = event_id.replace('_01', '') if event_id.endswith('_01') else event_id
        if base_id == 'tech_fascination' and choice_idx in (0, 2):
            sys_data['ring'] = max(sys_data.get('ring', 0), 1)
            ring_up = True
        if base_id in ('neural_upgrade', 'cyber_limb', 'mech_upgrade', 'mech_ai') and choice_idx == 0:
            progress_amt = 40 + random.randint(0, 40)
        if base_id == 'mech_overlord' and choice_idx == 0:
            realm_up = True
    elif ev_sys == 'spirit':
        base_id = event_id.replace('_01', '') if event_id.endswith('_01') else event_id
        if base_id == 'ghost_sight' and choice_idx in (0, 2):
            sys_data['ring'] = max(sys_data.get('ring', 0), 1)
            ring_up = True
        if base_id in ('spirit_ritual', 'spirit_ghost', 'soul_wandering', 'spirit_contact') and choice_idx == 0:
            progress_amt = 40 + random.randint(0, 40)
        if base_id == 'spirit_gate' and choice_idx == 0:
            realm_up = True
    elif ev_sys == 'art':
        base_id = event_id.replace('_01', '') if event_id.endswith('_01') else event_id
        if base_id == 'artistic_spark' and choice_idx in (0, 2):
            sys_data['ring'] = max(sys_data.get('ring', 0), 1)
            ring_up = True
        if base_id in ('art_competition', 'art_salon', 'art_exhibition', 'art_masterpiece') and choice_idx == 0:
            progress_amt = 40 + random.randint(0, 40)
        if base_id == 'art_immortal' and choice_idx == 0:
            realm_up = True
    elif ev_sys == 'magic':
        base_id = event_id.replace('_01', '') if event_id.endswith('_01') else event_id
        if base_id == 'magic_inkling' and choice_idx in (0, 2):
            sys_data['ring'] = max(sys_data.get('ring', 0), 1)
            ring_up = True
        if base_id in ('magic_apprentice', 'magic_spell', 'magic_tower', 'spellbook') and choice_idx == 0:
            progress_amt = 40 + random.randint(0, 40)
        if base_id == 'magic_realm' and choice_idx == 0:
            realm_up = True
    elif ev_sys == 'psychic':
        base_id = event_id.replace('_01', '') if event_id.endswith('_01') else event_id
        if base_id == 'strange_event' and choice_idx in (0, 2):
            sys_data['ring'] = max(sys_data.get('ring', 0), 1)
            ring_up = True
        if base_id in ('psi_training', 'psychic_power', 'psychic_vision', 'psi_telepathy') and choice_idx == 0:
            progress_amt = 40 + random.randint(0, 40)
        if base_id == 'psi_awakening' and choice_idx == 0:
            realm_up = True
    elif ev_sys == 'faith':
        base_id = event_id.replace('_01', '') if event_id.endswith('_01') else event_id
        if base_id == 'divine_call' and choice_idx in (0, 2):
            sys_data['ring'] = max(sys_data.get('ring', 0), 1)
            ring_up = True
        if base_id in ('faith_preach', 'faith_prayer', 'faith_temple', 'faith_prophecy') and choice_idx == 0:
            progress_amt = 40 + random.randint(0, 40)
        if base_id == 'faith_apotheosis' and choice_idx == 0:
            realm_up = True

    if not realm_up and progress_amt == 0:
        if _tier_m:
            _tier = _tier_m.group(1)
            _base = {'low': 30, 'mid': 45, 'high': 60}[_tier]
            progress_amt = _base + random.randint(0, 15) + choice_idx * 4
        else:
            # 手工隐藏事件也推进体系，避免低境界事件耗尽后无法进入下一层
            progress_amt = 18 + random.randint(0, 12) + choice_idx * 2

    if realm_up:
        cur = sys_data.get('realm', 0)
        if cur < 9:
            sys_data['realm'] = cur + 1
            sys_data['progress'] = 0
            from data.systems import get_system_main_attr, get_system_secondary_attr
            ma = get_system_main_attr(ev_sys)
            sa = get_system_secondary_attr(ev_sys)
            _rb = REALM_BONUS_TABLE.get(cur + 1, (5, 3))
            if ma:
                player[ma] = player.get(ma, 50) + _rb[0]
            if sa:
                player[sa] = player.get(sa, 50) + _rb[1]
            player['_last_breakthrough'] = {'系统': ev_sys, '新境界': cur + 1, '主属性': ma, '副属性': sa, '主加成': _rb[0], '副加成': _rb[1]}
            new_realm = cur + 1
            if new_realm >= 3:
                player['寿命加成'] = player.get('寿命加成', 0) + 50
            if new_realm >= 5:
                player['衰老免疫'] = True
            if new_realm >= 7:
                for attr in ('体力', '智力', '魅力', '健康', '意志力'):
                    player[attr] = player.get(attr, 50) + 10
            if new_realm >= 9:
                player['永生'] = True
    elif progress_amt > 0:
        _age_boost = min(max(0, (player.get('年龄', 20) - 20) // 10), 4) * 5
        progress_amt += _age_boost
        sys_data['progress'] = sys_data.get('progress', 0) + progress_amt
        cur = sys_data.get('realm', 0)
        # 单一升境曲线：前期稳、后期略加压；满境总进度约 1500
        threshold = (cur + 1) * 19
        if cur >= 4:
            threshold = int(threshold * 1.25)
        if sys_data['progress'] >= threshold and cur < 9:
            cooldown = sys_data.get('realm_cooldown', 0)
            if cooldown > 0:
                sys_data['realm_cooldown'] = cooldown - 1
            elif cur >= 3 and random.random() < (0.25 if cur >= 7 else 0.35):
                sys_data['progress'] = int(threshold * 0.5)
                sys_data['realm_cooldown'] = cur + 1
            else:
                sys_data['realm'] = cur + 1
                sys_data['progress'] = 0
                from data.systems import get_system_main_attr, get_system_secondary_attr
                ma = get_system_main_attr(ev_sys)
                sa = get_system_secondary_attr(ev_sys)
                _new_realm = cur + 1
                _rb = REALM_BONUS_TABLE.get(_new_realm, (5, 3))
                if ma:
                    player[ma] = player.get(ma, 50) + _rb[0]
                if sa:
                    player[sa] = player.get(sa, 50) + _rb[1]
                player['_last_breakthrough'] = {'系统': ev_sys, '新境界': _new_realm, '主属性': ma, '副属性': sa, '主加成': _rb[0], '副加成': _rb[1]}

    if ring_up:
        sys_data['ring'] = max(sys_data.get('ring', 0), 1)

    if event_id.startswith('switch_'):
        current = player.get('main_system')
        if current and choice_idx == 0:
            targets = [s for s in ('cultivation', 'vampire', 'beast', 'mech', 'spirit', 'art', 'magic', 'psychic', 'faith') if s != current]
            target = __import__('random').choice(targets)
            old_data = player.get('hidden_systems', {}).get(current, {})
            old_realm = old_data.get('realm', 0)
            if old_realm > 0:
                old_data['realm'] = max(0, old_realm - 2)
                old_data['progress'] = 0
            player['main_system'] = target
            player['secondary_system'] = current
            player['system_switch_count'] = player.get('system_switch_count', 0) + 1
            if target not in player.get('hidden_systems', {}):
                player.setdefault('hidden_systems', {})[target] = {'ring': 1, 'realm': 0, 'progress': 0, 'flags': {}}

    if event_id.startswith('fusion_'):
        main = player.get('main_system')
        secondary = player.get('secondary_system')
        if main and secondary:
            player['fusion_active'] = True
            player['fusion_system'] = main + '_' + secondary
            player['fusion_level'] = player.get('fusion_level', 0) + 1
            if choice_idx == 0:
                for a in ('体力', '智力', '魅力', '健康', '意志力'):
                    player[a] = player.get(a, 50) + 8
            elif choice_idx == 1:
                for a in ('体力', '智力', '魅力', '健康', '意志力'):
                    player[a] = player.get(a, 50) + 4

    player['hidden_systems'] = systems
