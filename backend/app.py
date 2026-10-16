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

cfg = get_config()

app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = cfg.SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = cfg.JWT_ACCESS_TOKEN_EXPIRES
CORS(app, origins=cfg.CORS_ORIGINS)
jwt = JWTManager(app)
app.config['JSON_AS_ASCII'] = False
# Flask >= 2.3 ignores JSON_AS_ASCII; this is the supported switch. Keeping
# JSON responses as UTF-8 halves payload size for the Chinese-heavy game data.
try:
    app.json.ensure_ascii = False
except AttributeError:
    pass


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

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username', '').strip()
    password = data.get('password', '')
    if not username or not password:
        return jsonify({'error': '用户名和密码不能为空'}), 400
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
    data = request.json
    username = data.get('username', '')
    password = data.get('password', '')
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

@app.route('/api/game/talent-pool', methods=['GET'])
def get_talent_pool():
    return jsonify({'pool': TALENT_LIST, 'max_select': 3})

@app.route('/api/game/talent-pool-ng', methods=['POST'])
def get_talent_pool_ng():
    from game_engine_base import filter_talents_by_playthrough
    data = request.json
    playthrough = data.get('playthrough', 0)
    result = filter_talents_by_playthrough(TALENT_LIST, playthrough)
    return jsonify(result)

@app.route('/api/game/start', methods=['POST'])
def start_game():
    data = request.json
    name = data.get('name', '玩家')
    talents = data.get('talents', None)
    playthrough_stats = data.get('playthrough_stats', None)
    engine = GameEngine()
    player = engine.start_new_game(name=name, talents_list=talents, playthrough_stats=playthrough_stats)
    event = engine.get_event()
    return jsonify({'player': engine.to_dict(), 'current_event': event})

@app.route('/api/game/event', methods=['POST'])
def get_event():
    data = request.json
    player_data = data.get('player', {})
    engine = GameEngine.from_dict(player_data)
    event = engine.get_event()
    return jsonify({'event': event, 'side_events': []})

@app.route('/api/game/choose', methods=['POST'])
def make_choice():
    data = request.json
    player_data = data.get('player', {})
    choice_idx = data.get('choice_index', 0)
    event_data = data.get('event', None)
    engine = GameEngine.from_dict(player_data)
    if event_data:
        engine._current_event = event_data
    result = engine.make_choice(choice_idx)
    return jsonify({'player': engine.to_dict(), 'result': result})

@app.route('/api/game/advance', methods=['POST'])
def advance():
    data = request.json
    player_data = data.get('player', {})
    engine = GameEngine.from_dict(player_data)
    # quarters from frontend: 1=1 quarter (normal), 4=1 year (system players)
    quarter_amt = data.get('years', data.get('quarters', 1))
    result = engine.advance_age(quarters=quarter_amt)
    from data.titles import check_titles
    # check_titles() already applies the title's attribute effects, so record
    # the earned titles here instead of applying them a second time.
    titles = check_titles(engine.player)
    new_title = None
    earned = engine.player.setdefault('已获得称号', [])
    for t in titles:
        if t not in earned:
            earned.append(t)
            if new_title is None:
                new_title = t
    if titles:
        # Title bonuses are applied after advance_age() enforced its caps, so
        # re-clamp here to keep every attribute inside its own limit.
        from game_engine_base import enforce_attr_caps
        enforce_attr_caps(engine.player)
    next_event = engine.get_event()
    is_dead = isinstance(result, str) and result.startswith("dead")
    return jsonify({
        'player': engine.to_dict(),
        'result': result,
        'status': result if is_dead else None,
        'new_title': new_title,
        'event': next_event
    })

@app.route('/api/game/end-turn', methods=['POST'])
def end_turn():
    data = request.json
    player_data = data.get('player', {})
    engine = GameEngine.from_dict(player_data)
    engine.advance_age(quarters=1)
    event = engine.get_event()
    result = {
        'event': event,
        'side_events': [],
        'died': engine.player.get('体力', 0) <= 0 or engine.player.get('健康', 0) <= 0,
        'age': engine.player.get('年龄', 0),
        '季度': engine.player.get('季度', 0)
    }
    return jsonify({'player': engine.to_dict(), 'result': result})

@app.route('/api/game/save', methods=['POST'])
@jwt_required()
def save_game():
    uid = get_jwt_identity()
    data = request.json
    slot = data.get('slot', 1)
    player = data.get('player', {})
    db = get_db()
    existing = db.execute('SELECT id FROM saves WHERE user_id = ? AND slot = ?', (uid, slot)).fetchone()
    player_json = json.dumps({'player': player})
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
    slot = request.json.get('slot', 1)
    db = get_db()
    row = db.execute('SELECT * FROM saves WHERE user_id = ? AND slot = ?', (uid, slot)).fetchone()
    db.close()
    if not row:
        return jsonify({'error': '没有找到存档'}), 404
    sd = json.loads(row['player_data'])
    return jsonify({'player': sd.get('player', {}), 'slot': slot, 'age': row['age']})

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
        result.append({'slot': r['slot'], 'player': sd.get('player',{}), 'age': r['age']})
    return jsonify({'saves': result})

@app.route('/api/game/delete-save', methods=['POST'])
@jwt_required()
def delete_save():
    uid = get_jwt_identity()
    slot = request.json.get('slot', 1)
    db = get_db()
    db.execute('DELETE FROM saves WHERE user_id=? AND slot=?', (uid, slot))
    db.commit()
    db.close()
    return jsonify({'message': '删除成功'})

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    db = get_db()
    rows = db.execute('SELECT l.*, u.username FROM leaderboard l LEFT JOIN users u ON l.user_id=u.id ORDER BY l.score DESC LIMIT 50').fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@app.route('/api/leaderboard/submit', methods=['POST'])
@jwt_required()
def submit_score():
    uid = get_jwt_identity()
    data = request.json
    db = get_db()
    existing = db.execute('SELECT id, score FROM leaderboard WHERE user_id=?', (uid,)).fetchone()
    score = data['score']
    age = data.get('age', 0)
    ending = data.get('ending', '')
    summary = data.get('summary', '')
    if existing and score > existing['score']:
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
    except:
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
        entry['unlocked'] = ach['id'] in unlocked_ids
        result.append(entry)
    return jsonify({'achievements': result})

@app.route('/api/admin/stats', methods=['GET'])
@jwt_required()
def admin_stats():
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
    db = get_db()
    users = db.execute('SELECT id, username, role, banned, created_at FROM users ORDER BY id DESC LIMIT 100').fetchall()
    db.close()
    return jsonify({'users': [dict(u) for u in users]})

@app.route('/api/admin/users/<int:uid>/ban', methods=['POST'])
@jwt_required()
def toggle_ban(uid):
    banned = request.json.get('banned', False)
    db = get_db()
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
    data = request.json
    player_data = data.get('player', {})
    from data.endings import ENDINGS, determine_ending, calculate_score
    from data.summary import generate_life_summary
    asc = player_data.get("ascension_chosen")
    if asc and asc in ENDINGS:
        ending = ENDINGS[asc]
    else:
        ending = determine_ending(player_data)
    score = calculate_score(player_data, ending)
    summary = generate_life_summary(player_data)
    if isinstance(ending, dict):
        age = player_data.get('年龄', 0)
        is_sys = ending.get('category', '') in ['cultivation','vampire','beast','mech','spirit','art','magic','psychic','faith']
        is_career = ending.get('tier', '') == 'career'
        if is_sys:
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
        'career': player_data.get('当前职业', ''),
        'career_path': player_data.get('当前职业路径', ''),
        'main_system': player_data.get('main_system'),
        'system_realm': player_data.get('hidden_systems', {}).get(player_data.get('main_system', ''), {}).get('realm', 0) if player_data.get('main_system') else 0,
    })

@app.route('/api/game/log', methods=['POST'])
def game_log():
    data = request.json
    event_type = data.get('type', 'event')
    event_data = data.get('data', {})
    from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
    uid = None
    try:
        verify_jwt_in_request(optional=True)
        uid = get_jwt_identity()
    except:
        pass
    db = get_db()
    db.execute("INSERT INTO game_logs (user_id, event_type, event_data) VALUES (?, ?, ?)",
               (uid, event_type, json.dumps(event_data, ensure_ascii=False)))
    db.commit()
    db.close()
    return jsonify({"ok": True})

@app.route('/api/game/summary', methods=['POST'])
def get_life_summary():
    data = request.json
    player_data = data.get('player', {})
    from data.summary import generate_life_summary
    summary = generate_life_summary(player_data)
    return jsonify({'summary': summary, 'age': player_data.get('年龄', 0)})

if __name__ == '__main__':
    mode = 'PRODUCTION' if cfg.IS_PRODUCTION else 'DEVELOPMENT'
    print(f'=== 人生模拟器 API Server [{mode}] ===')
    print(f'Starting on http://localhost:{cfg.PORT}')
    app.run(host=cfg.HOST, port=cfg.PORT, debug=cfg.DEBUG)

