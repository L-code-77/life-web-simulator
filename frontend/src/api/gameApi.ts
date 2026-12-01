const API_BASE = '';

async function request(path: string, options: any = {}) {
    const token = localStorage.getItem('token');
    const headers: any = { 'Content-Type': 'application/json' };
    if (token) headers['Authorization'] = 'Bearer ' + token;
    
    try {
        const res = await fetch(API_BASE + path, {
            ...options,
            headers: { ...headers, ...options.headers }
        });
        
        const text = await res.text();
        let data: any = {};
        try {
            data = text ? JSON.parse(text) : {};
        } catch {
            // 404/代理错误页可能返回 HTML；不要把它当作 JSON 解析，
            // 否则浏览器只会抛出难以理解的 “Unexpected token '<'”。
            throw new Error(res.ok ? '服务器响应格式异常，请刷新页面后重试'
                                   : '服务器返回了非 JSON 响应 (' + res.status + ')');
        }
        if (!res.ok) throw new Error(data.error || '请求失败 (' + res.status + ')');
        return data;
    } catch (e: any) {
        if (e.message.includes('Failed to fetch') || e.message.includes('NetworkError')) {
            throw new Error('无法连接服务器，请确保后端已启动 (python app.py)');
        }
        throw e;
    }
}

export const api = {
    startGame: (name: string, talents?: string[], playthroughStats?: any) =>
        request('/api/game/start', { method: 'POST', body: JSON.stringify({ name, talents, playthrough_stats: playthroughStats }) }),
    getEvent: (player: any) => request('/api/game/event', { method: 'POST', body: JSON.stringify({ player }) }),
    makeChoice: (player: any, choiceIndex: number, eventToken: string) =>
        request('/api/game/choose', { method: 'POST', body: JSON.stringify({ player, choice_index: choiceIndex, event_token: eventToken }) }),
    advance: (player: any, years: number = 1) =>
        request('/api/game/advance', { method: 'POST', body: JSON.stringify({ player, years }) }),
    getSummary: (player: any) =>
        request('/api/game/summary', { method: 'POST', body: JSON.stringify({ player }) }),
    getEnding: (player: any) => request('/api/game/ending', { method: 'POST', body: JSON.stringify({ player }) }),
    getTalents: () => request('/api/game/talents'),
    getTalentPool: () => request('/api/game/talent-pool'),
    getTalentPoolNG: (playthrough: number) => request('/api/game/talent-pool-ng', { method: 'POST', body: JSON.stringify({ playthrough }) }),
    getTitles: () => request('/api/titles'),
    
    register: (username: string, password: string) =>
        request('/api/auth/register', { method: 'POST', body: JSON.stringify({ username, password }) }),
    login: (username: string, password: string) =>
        request('/api/auth/login', { method: 'POST', body: JSON.stringify({ username, password }) }),
    
    listSaves: () => request('/api/game/saves'),
    saveGame: (slot: number, player: any) =>
        request('/api/game/save', { method: 'POST', body: JSON.stringify({ slot, player }) }),
    loadSave: (slot: number) => request('/api/game/load', { method: 'POST', body: JSON.stringify({ slot }) }),
    deleteSave: (slot: number) => request('/api/game/delete-save', { method: 'POST', body: JSON.stringify({ slot }) }),
    
    getLeaderboard: () => request('/api/leaderboard'),
    submitScore: (score: number, age: number, ending: string, summary: string, achievements: string[] = [], player?: any, endingId?: string) =>
        request('/api/leaderboard/submit', { method: 'POST', body: JSON.stringify({ score, age, ending, summary, achievements, player, ending_id: endingId }) }),
    
    getAchievements: () => request('/api/achievements'),
    gameLog: (player: any, type: string, data: any = {}) =>
        request('/api/game/log', { method: 'POST', body: JSON.stringify({ player, type, data }) }),
};
