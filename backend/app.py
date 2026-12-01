import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from models import init_db, get_db
from game_engine import GameEngine, create_player
from data.talents import TALENT_LIST, get_random_talents
from data.endings import ENDINGS, determine_ending, calculate_score
from data.achievements import ACHIEVEMENT_LIST
from data.events import ALL_EVENTS_BY_AGE
from config import get_config
import json
from event_registry import issue_event, consume_event, claim_event, release_event
from save_migration import SAVE_VERSION, current_content_version, migrate_save

cfg = get_config()

app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = cfg.SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = cfg.JWT_ACCESS_TOKEN_EXPIRES
_cors_origins = [o.strip() for o in str(cfg.CORS_ORIGINS).split(',') if o.strip()]
CORS(app, origins=_cors_origins or ['http://localhost:3001', 'http://127.0.0.1:3001'])
jwt = JWTManager(app)
app.config['JSON_AS_ASCII'] = False
# Flask >= 2.3 ignores JSON_AS_ASCII; this is the supported switch. Keeping
# JSON responses as UTF-8 halves payload size for the Chinese-heavy game data.
try:
    app.json.ensure_ascii = False
except AttributeError:
    pass


def _body():
    """始终返回字典，避免缺失或非法 JSON 触发 415/500。"""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def _error(message, code=400):
    return jsonify({'error': message}), code


def _is_admin():
    try:
        uid = get_jwt_identity()
    except Exception:
        return False
    db = get_db()
    try:
        row = db.execute('SELECT role FROM users WHERE id = ?', (uid,)).fetchone()
        return bool(row and row['role'] == 'admin')
    finally:
        db.close()


@app.errorhandler(400)
def handle_400(e):
    return jsonify({"error": "bad_request"}), 400


@app.errorhandler(415)
def handle_415(e):
    return jsonify({"error": "unsupported_media_type"}), 415


@app.errorhandler(500)
def handle_500(e):
    import traceback
    return jsonify({"error": "internal_error", "detail": str(e)[:200], "traceback": traceback.format_exc()}), 500

@app.errorhandler(404)
def handle_404(e):
    return jsonify({"error": "not_found"}), 404


@app.errorhandler(405)
def handle_405(e):
    # API clients must always receive JSON, never an HTML error page.
    return jsonify({"error": "method_not_allowed"}), 405


@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    # Unknown /api/* paths must not fall back to index.html, otherwise the
    # frontend receives HTML where it expects JSON.
    if path.startswith('api/'):
        return jsonify({"error": "not_found"}), 404
    if not os.path.isdir(cfg.FRONTEND_DIST):
        return (
            "<h1>前端资源未构建</h1>"
            "<p>请在 frontend/ 目录执行 npm install && npm run build。</p>",
            503,
        )
    if path and os.path.exists(os.path.join(cfg.FRONTEND_DIST, path)):
        return send_from_directory(cfg.FRONTEND_DIST, path)
    return send_from_directory(cfg.FRONTEND_DIST, 'index.html')

init_db()


def _bootstrap_admin():
    """通过环境变量按需创建管理员，避免 admin 接口永远没有入口。"""
    username = os.environ.get('ADMIN_USER', '').strip()
    password = os.environ.get('ADMIN_PASSWORD', '')
    if not username or not password:
        return
    db = get_db()
    try:
        row = db.execute('SELECT id FROM users WHERE username=?', (username,)).fetchone()
        if row:
            db.execute('UPDATE users SET role=? WHERE id=?', ('admin', row['id']))
        else:
            db.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
                       (username, generate_password_hash(password), 'admin'))
        db.commit()
    finally:
        db.close()


_bootstrap_admin()

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = _body()
    username = data.get('username')
    password = data.get('password')
    if not isinstance(username, str) or not isinstance(password, str):
        return _error('用户名和密码必须为字符串')
    username = username.strip()
    if not username or not password:
        return _error('用户名和密码不能为空')
    if len(username) > 32:
        return _error('用户名不能超过 32 个字符')
    if len(password) < 6 or len(password) > 128:
        return _error('密码长度需在 6 到 128 个字符之间')
    db = get_db()
    existing = db.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone()
    if existing:
        db.close()
        return jsonify({'error': '用户名已存在'}), 400
    pw_hash = generate_password_hash(password)
    db.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', (username, pw_hash))
    db.commit()
    db.close()
    return jsonify({'message': '注册成功'}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = _body()
    username = data.get('username')
    password = data.get('password')
    if not isinstance(username, str) or not isinstance(password, str):
        return _error('用户名和密码必须为字符串')
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    if not user or not check_password_hash(user['password_hash'], password):
        db.close()
        return jsonify({'error': '用户名或密码错误'}), 401
    if user['banned']:
        db.close()
        return jsonify({'error': '账号已被封禁'}), 403
    db.execute('UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?', (user['id'],))
    db.commit()
    token = create_access_token(identity=str(user['id']))
    db.close()
    return jsonify({'token': token, 'user': {'id': user['id'], 'username': user['username'], 'role': user['role']}}), 200

@app.route('/api/game/talents', methods=['GET'])
def get_talents():
    return jsonify({'talents': TALENT_LIST})


@app.route('/api/titles', methods=['GET'])
def get_titles():
    from data.titles import TITLES
    return jsonify({'titles': [
        {'id': tid, 'name': t.get('name', tid), 'icon': t.get('icon', '🏅'),
         'desc': t.get('desc', ''), 'category': t.get('category', '')}
        for tid, t in TITLES.items()
    ]})

@app.route('/api/game/talent-pool', methods=['GET'])
def get_talent_pool():
    return jsonify({'pool': TALENT_LIST, 'max_select': 3})

@app.route('/api/game/talent-pool-ng', methods=['POST'])
def get_talent_pool_ng():
    from game_engine_base import filter_talents_by_playthrough
    data = _body()
    playthrough = data.get('playthrough', 0)
    if isinstance(playthrough, bool) or not isinstance(playthrough, int) or playthrough < 0:
        return _error('周目参数无效')
    result = filter_talents_by_playthrough(TALENT_LIST, playthrough)
    return jsonify(result)

@app.route('/api/game/start', methods=['POST'])
def start_game():
    data = _body()
    name = data.get('name', '玩家')
    if not isinstance(name, str):
        return _error('角色名必须为字符串')
    name = name.strip()[:24] or '玩家'
    talents = data.get('talents', None)
    playthrough_stats = data.get('playthrough_stats', None)
    if playthrough_stats is not None and not isinstance(playthrough_stats, dict):
        return _error('周目数据格式无效')
    if talents is not None:
        if not isinstance(talents, list) or len(talents) > 6:
            return _error('天赋参数无效')
        known = {}
        for item in TALENT_LIST:
            known[item['id']] = item
            known[item['name']] = item
        normalized, picked = [], set()
        for item in talents:
            if not isinstance(item, str) or item not in known:
                return _error('存在无效天赋')
            tid = known[item]['id']
            if tid in picked:
                return _error('天赋不能重复选择')
            picked.add(tid)
            normalized.append(tid)
        from game_engine_base import get_ng_talent_slots
        _pt = 0
        if isinstance(playthrough_stats, dict):
            try:
                _pt = max(0, int(playthrough_stats.get('累计重开次数',
                                                        playthrough_stats.get('playthrough', 0))))
            except (TypeError, ValueError):
                _pt = 0
        if len(normalized) > get_ng_talent_slots(_pt):
            return _error('天赋数量超过当前周目上限')
        talents = normalized
    engine = GameEngine()
    player = engine.start_new_game(name=name, talents_list=talents, playthrough_stats=playthrough_stats)
    event = engine.get_event()
    return jsonify({'player': engine.to_dict(), 'current_event': event,
                    'event_token': issue_event(event)})

@app.route('/api/game/event', methods=['POST'])
def get_event():
    data = _body()
    player_data = data.get('player')
    if not isinstance(player_data, dict):
        return _error('缺少玩家状态')
    engine = GameEngine.from_dict(player_data)
    event = engine.get_event()
    return jsonify({'event': event, 'side_events': [],
                    'event_token': issue_event(event)})

@app.route('/api/game/choose', methods=['POST'])
def make_choice():
    data = request.get_json(silent=True) or {}
    player_data = data.get('player')
    if not isinstance(player_data, dict):
        return jsonify({'error': '缺少玩家状态'}), 400
    _choice_raw = data.get('choice_index', 0)
    if isinstance(_choice_raw, bool):
        return jsonify({'error': '选项参数无效'}), 400
    try:
        choice_idx = int(_choice_raw)
    except (TypeError, ValueError):
        return jsonify({'error': '选项参数无效'}), 400

    # 只信任服务端登记过的事件；先领取、结算成功后再消费，
    # 非法选项或参数错误不会让玩家永久丢失当前事件。
    token = data.get('event_token')
    event_data = claim_event(token)
    if event_data is None:
        return jsonify({'error': '事件已失效，请刷新页面后重试'}), 400

    choices = event_data.get('choices') or []
    if not (0 <= choice_idx < len(choices)):
        release_event(token)
        return jsonify({'error': '选项不存在'}), 400

    engine = GameEngine.from_dict(player_data)
    engine._current_event = event_data
    result = engine.make_choice(choice_idx)
    if isinstance(result, dict) and result.get('error'):
        release_event(token)
        return jsonify({'error': result['error']}), 400
    consume_event(token)
    return jsonify({'player': engine.to_dict(), 'result': result})

@app.route('/api/game/advance', methods=['POST'])
def advance():
    data = _body()
    player_data = data.get('player')
    if not isinstance(player_data, dict):
        return _error('缺少玩家状态')
    engine = GameEngine.from_dict(player_data)
    # quarters from frontend: 1=1 quarter (normal), 4=1 year (system players)
    quarter_amt = data.get('years', data.get('quarters', 1))
    if isinstance(quarter_amt, bool) or not isinstance(quarter_amt, int):
        return _error('时间推进参数必须为整数')
    if not 1 <= quarter_amt <= 4:
        return _error('每次最多推进 4 个季度')
    turn = engine.advance_turn(quarters=quarter_amt, apply_titles=True)
    result = turn['result']
    is_dead = not engine.player.get('存活', True)
    return jsonify({
        'player': engine.to_dict(),
        'result': result,
        'status': result if is_dead else None,
        'new_title': turn['new_titles'][0] if turn['new_titles'] else None,
        'event': turn['event'],
        'event_token': issue_event(turn['event'])
    })

@app.route('/api/game/end-turn', methods=['POST'])
def end_turn():
    data = _body()
    player_data = data.get('player')
    if not isinstance(player_data, dict):
        return _error('缺少玩家状态')
    engine = GameEngine.from_dict(player_data)
    turn = engine.advance_turn(quarters=1, apply_titles=False)
    result = {
        'event': turn['event'],
        'side_events': [],
        'died': not engine.player.get('存活', True),
        'age': turn['age'],
        '季度': turn['quarter']
    }
    return jsonify({'player': engine.to_dict(), 'result': result,
                    'event_token': issue_event(turn['event'])})

@app.route('/api/game/save', methods=['POST'])
@jwt_required()
def save_game():
    uid = get_jwt_identity()
    data = _body()
    slot = data.get('slot', 1)
    player = data.get('player')
    if isinstance(slot, bool) or not isinstance(slot, int) or not 1 <= slot <= 9:
        return _error('存档槽位必须为 1 到 9 的整数')
    if not isinstance(player, dict):
        return _error('缺少玩家状态')
    db = get_db()
    existing = db.execute('SELECT id FROM saves WHERE user_id = ? AND slot = ?', (uid, slot)).fetchone()
    player_json = json.dumps({
        'player': player,
        'save_version': SAVE_VERSION,
        'content_version': current_content_version(),
    }, ensure_ascii=False)
    age = player.get('年龄', 0)
    turn = player.get('回合', 0)
    if existing:
        db.execute('UPDATE saves SET player_data=?, age=?, turn=?, updated_at=CURRENT_TIMESTAMP WHERE id=?',
                   (player_json, age, turn, existing['id']))
    else:
        db.execute('INSERT INTO saves (user_id, slot, player_data, age, turn) VALUES (?,?,?,?,?)',
                   (uid, slot, player_json, age, turn))
    db.commit()
    db.close()
    return jsonify({'message': '保存成功'})

@app.route('/api/game/load', methods=['POST'])
@jwt_required()
def load_game():
    uid = get_jwt_identity()
    slot = _body().get('slot', 1)
    if isinstance(slot, bool) or not isinstance(slot, int) or not 1 <= slot <= 9:
        return _error('存档槽位必须为 1 到 9 的整数')
    db = get_db()
    row = db.execute('SELECT * FROM saves WHERE user_id = ? AND slot = ?', (uid, slot)).fetchone()
    if not row:
        db.close()
        return jsonify({'error': '没有找到存档'}), 404
    sd = json.loads(row['player_data'])
    player, meta = migrate_save(sd)
    if meta.get('migrated'):
        payload = {
            'player': player,
            'save_version': SAVE_VERSION,
            'content_version': current_content_version(),
        }
        db.execute('UPDATE saves SET player_data=?, updated_at=CURRENT_TIMESTAMP WHERE id=?',
                   (json.dumps(payload, ensure_ascii=False), row['id']))
        db.commit()
    db.close()
    return jsonify({'player': player, 'slot': slot, 'age': row['age'], **meta})

@app.route('/api/game/saves', methods=['GET'])
@jwt_required()
def list_saves():
    uid = get_jwt_identity()
    db = get_db()
    rows = db.execute('SELECT slot, player_data, age, turn, updated_at FROM saves WHERE user_id=? ORDER BY slot', (uid,)).fetchall()
    db.close()
    result = []
    for r in rows:
        sd = json.loads(r['player_data'])
        player, meta = migrate_save(sd)
        result.append({'slot': r['slot'], 'player': player, 'age': r['age'],
                       **meta})
    return jsonify({'saves': result})

@app.route('/api/game/delete-save', methods=['POST'])
@jwt_required()
def delete_save():
    uid = get_jwt_identity()
    slot = _body().get('slot', 1)
    if isinstance(slot, bool) or not isinstance(slot, int) or not 1 <= slot <= 9:
        return _error('存档槽位必须为 1 到 9 的整数')
    db = get_db()
    db.execute('DELETE FROM saves WHERE user_id=? AND slot=?', (uid, slot))
    db.commit()
    db.close()
    return jsonify({'message': '删除成功'})

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    db = get_db()
    # 过滤历史脏数据：早期版本未校验分数类型，TEXT 分数会排在数值之前，
    # 直接展示为 "abc" 之类的非法值。
    rows = db.execute(
        """SELECT l.*, u.username FROM leaderboard l
           LEFT JOIN users u ON l.user_id=u.id
           WHERE typeof(l.score) IN ('integer', 'real')
             AND l.score >= 0 AND l.score <= 100000
             AND typeof(l.age) IN ('integer', 'real')
           ORDER BY l.score DESC LIMIT 50"""
    ).fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/leaderboard/submit', methods=['POST'])
@jwt_required()
def submit_score():
    uid = get_jwt_identity()
    data = _body()
    score = data.get('score')
    age = data.get('age', 0)
    ending = data.get('ending', '')
    summary = data.get('summary', '')
    player_data = data.get('player')
    if isinstance(score, bool) or not isinstance(score, int):
        return _error('分数必须为整数')
    if not 0 <= score <= 100000:
        return _error('分数超出合理范围')
    if isinstance(age, bool) or not isinstance(age, int) or not 0 <= age <= 200:
        return _error('年龄参数无效')
    if not isinstance(ending, str) or not isinstance(summary, str):
        return _error('结局与简介必须为字符串')
    if player_data is not None:
        if not isinstance(player_data, dict):
            return _error('玩家状态格式无效')
        ending_id = data.get('ending_id')
        ending_obj = ENDINGS.get(ending_id) if isinstance(ending_id, str) else None
        if ending_obj is None:
            ending_obj = determine_ending(player_data)
        expected_score = calculate_score(player_data, ending_obj)
        if score != expected_score:
            return _error('分数与对局状态不一致')
    db = get_db()
    existing = db.execute('SELECT id, score FROM leaderboard WHERE user_id=?', (uid,)).fetchone()
    achievements = data.get('achievements')
    if isinstance(achievements, list):
        valid_ids = {a['id'] for a in ACHIEVEMENT_LIST}
        for aid in achievements[:200]:
            if isinstance(aid, str) and aid in valid_ids:
                db.execute('INSERT OR IGNORE INTO achievements (user_id, achievement_id) VALUES (?, ?)',
                           (uid, aid))
    prev_score = -1
    if existing:
        try:
            prev_score = int(existing['score'])
        except (TypeError, ValueError):
            prev_score = -1
    if existing and (prev_score < 0 or score > prev_score):
        db.execute('UPDATE leaderboard SET score=?, age=?, ending=?, summary=? WHERE id=?',
                   (score, age, ending, summary, existing['id']))
    elif not existing:
        db.execute('INSERT INTO leaderboard (user_id, score, age, ending, summary) VALUES (?,?,?,?,?)',
                   (uid, score, age, ending, summary))
    db.commit()
    db.close()
    return jsonify({'message': '提交成功'})

@app.route('/api/achievements', methods=['GET'])
def get_achievements():
    from flask_jwt_extended import verify_jwt_in_request
    try:
        verify_jwt_in_request(optional=True)
        uid = get_jwt_identity()
    except Exception:
        uid = None
    db = get_db()
    unlocked_ids = set()
    if uid:
        rows = db.execute('SELECT achievement_id FROM achievements WHERE user_id=?', (uid,)).fetchall()
        unlocked_ids = set(r['achievement_id'] for r in rows)
    db.close()
    result = []
    for ach in ACHIEVEMENT_LIST:
        entry = dict(ach)
        entry.pop('condition', None)
        unlocked = ach['id'] in unlocked_ids
        entry['unlocked'] = unlocked
        if ach.get('hidden') and not unlocked:
            entry['name'] = '隐藏成就'
            entry['desc'] = '完成特殊条件后解锁'
            entry['icon'] = '❓'
        result.append(entry)
    return jsonify({'achievements': result})

@app.route('/api/admin/stats', methods=['GET'])
@jwt_required()
def admin_stats():
    if not _is_admin():
        return jsonify({'error': 'forbidden'}), 403
    db = get_db()
    stats = {
        'totalUsers': db.execute('SELECT COUNT(*) as c FROM users').fetchone()['c'],
        'totalSaves': db.execute('SELECT COUNT(*) as c FROM saves').fetchone()['c'],
        'totalScores': db.execute('SELECT COUNT(*) as c FROM leaderboard').fetchone()['c'],
    }
    db.close()
    return jsonify(stats)

@app.route('/api/admin/users', methods=['GET'])
@jwt_required()
def admin_users():
    if not _is_admin():
        return jsonify({'error': 'forbidden'}), 403
    db = get_db()
    users = db.execute('SELECT id, username, role, banned, created_at FROM users ORDER BY id DESC LIMIT 100').fetchall()
    db.close()
    return jsonify({'users': [dict(u) for u in users]})

@app.route('/api/admin/users/<int:uid>/ban', methods=['POST'])
@jwt_required()
def toggle_ban(uid):
    if not _is_admin():
        return jsonify({'error': 'forbidden'}), 403
    banned = _body().get('banned', False)
    if not isinstance(banned, bool):
        return _error('banned 必须为布尔值')
    db = get_db()
    target = db.execute('SELECT id FROM users WHERE id = ?', (uid,)).fetchone()
    if not target:
        db.close()
        return jsonify({'error': '用户不存在'}), 404
    db.execute('UPDATE users SET banned=? WHERE id=?', (1 if banned else 0, uid))
    db.commit()
    db.close()
    return jsonify({'message': '操作成功'})

@app.route('/api/status', methods=['GET'])
def status():
    return jsonify({'status': 'running', 'version': '2.0.0', 'name': '人生模拟器'})

@app.route('/api/game/ending', methods=['POST'])
def get_ending():
    """获取结局"""
    data = _body()
    player_data = data.get('player')
    if not isinstance(player_data, dict):
        return _error('缺少玩家状态')
    player_data, _ = migrate_save(player_data)
    from data.endings import ENDINGS, determine_ending, calculate_score
    from data.summary import generate_life_summary
    from data.achievements import check_achievements
    from data.titles import TITLES
    asc = player_data.get("ascension_chosen")
    if asc and asc in ENDINGS:
        ending = ENDINGS[asc]
    else:
        ending = determine_ending(player_data)
    if isinstance(ending, dict):
        _eid = ending.get('id', '')
        player_data['当前结局'] = _eid
        _seen_endings = player_data.setdefault('已解锁结局', [])
        if _eid and _eid not in _seen_endings:
            _seen_endings.append(_eid)
    _unlocked = player_data.setdefault('已解锁成就', [])
    for _aid in check_achievements(player_data, _unlocked):
        if _aid not in _unlocked:
            _unlocked.append(_aid)
    score = calculate_score(player_data, ending)
    summary = generate_life_summary(player_data)
    if isinstance(ending, dict):
        age = player_data.get('年龄', 0)
        is_sys = ending.get('category', '') in ['cultivation','vampire','beast','mech','spirit','art','magic','psychic','faith']
        is_career = ending.get('tier', '') == 'career'
        is_fusion = ending.get('tier', '') == 'fusion'
        if is_fusion:
            age_text = '于%d岁完成“%s”，职业与修炼合而为一' % (age, ending.get('name', '交融结局'))
        elif is_sys:
            sys_name = ending.get('name', '')
            age_text = '于%d岁实现“%s”，踏入超凡之境' % (age, sys_name)
        elif is_career:
            age_text = '于%d岁达到职业巅峰，展现了不凡的能力' % age
        else:
            age_text = '%d岁，人生落幕' % age
        result = {
            'icon': ending.get('icon', '💀'),
            'name': ending.get('name', '人生落幕'),
            'desc': ending.get('desc', '你的一生结束了。'),
            'score': score,
            'age_text': age_text,
            'id': ending.get('id', ''),
        }
    else:
        result = {'icon': '💀', 'name': str(ending), 'desc': '你的一生结束了。'}
    return jsonify({
        'ending': result,
        'score': score,
        'summary': summary,
        'age': player_data.get('年龄', 0),
        'achievements': player_data.get('已解锁成就', []),
        'achievement_details': [{k:v for k,v in a.items() if k != 'condition'} for a in ACHIEVEMENT_LIST if a['id'] in player_data.get('已解锁成就', [])],
        'titles': player_data.get('已获得称号', []),
        'title_details': [
            {'id': tid, 'name': TITLES.get(tid, {}).get('name', tid),
             'icon': TITLES.get(tid, {}).get('icon', '🏅')}
            for tid in player_data.get('已获得称号', [])
        ],
        'ending_id': result.get('id', '') if isinstance(ending, dict) else '',
        'career': player_data.get('当前职业', ''),
        'career_path': player_data.get('当前职业路径', ''),
        'main_system': player_data.get('main_system'),
        'system_realm': player_data.get('hidden_systems', {}).get(player_data.get('main_system', ''), {}).get('realm', 0) if player_data.get('main_system') else 0,
    })

@app.route('/api/game/log', methods=['POST'])
def game_log():
    data = _body()
    event_type = data.get('type', 'event')
    event_data = data.get('data', {})
    from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
    uid = None
    try:
        verify_jwt_in_request(optional=True)
        uid = get_jwt_identity()
    except Exception:
        pass
    db = get_db()
    db.execute("INSERT INTO game_logs (user_id, event_type, event_data) VALUES (?, ?, ?)",
               (uid, event_type, json.dumps(event_data, ensure_ascii=False)))
    db.commit()
    db.close()
    return jsonify({"ok": True})

@app.route('/api/game/summary', methods=['POST'])
def get_life_summary():
    data = _body()
    player_data = data.get('player')
    if not isinstance(player_data, dict):
        return _error('缺少玩家状态')
    player_data, _ = migrate_save(player_data)
    from data.summary import generate_life_summary
    summary = generate_life_summary(player_data)
    return jsonify({'summary': summary, 'age': player_data.get('年龄', 0)})

if __name__ == '__main__':
    mode = 'PRODUCTION' if cfg.IS_PRODUCTION else 'DEVELOPMENT'
    print(f'=== 人生模拟器 API Server [{mode}] ===')
    print(f'Starting on http://localhost:{cfg.PORT}')
    from waitress import serve

    serve(app, host=cfg.HOST, port=cfg.PORT, threads=8)

