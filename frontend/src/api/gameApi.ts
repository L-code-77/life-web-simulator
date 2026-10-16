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
        
        const data = await res.json();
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
    makeChoice: (player: any, choiceIndex: number, event: any) =>
        request('/api/game/choose', { method: 'POST', body: JSON.stringify({ player, choice_index: choiceIndex, event }) }),
    advance: (player: any, years: number = 1) =>
        request('/api/game/advance', { method: 'POST', body: JSON.stringify({ player, years }) }),
    getSummary: async (player: any) => { const res = await fetch(API_BASE+'/api/game/summary', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({player})}); if(!res.ok)throw new Error('summary error'); return res.json(); },
    getEnding: (player: any) => request('/api/game/ending', { method: 'POST', body: JSON.stringify({ player }) }),
    getTalents: () => request('/api/game/talents'),
    getTalentPool: () => request('/api/game/talent-pool'),
    getTalentPoolNG: (playthrough: number) => request('/api/game/talent-pool-ng', { method: 'POST', body: JSON.stringify({ playthrough }) }),
    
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
    submitScore: (score: number, age: number, ending: string, summary: string) =>
        request('/api/leaderboard/submit', { method: 'POST', body: JSON.stringify({ score, age, ending, summary }) }),
    
    getAchievements: () => request('/api/achievements'),
    getSideEvents: (player: any) => request('/api/game/side-events', { method: 'POST', body: JSON.stringify({ player }) }),
    handleSideChoice: (player: any, sideIndex: number, choiceIndex: number) =>
        request('/api/game/side-choose', { method: 'POST', body: JSON.stringify({ player, side_index: sideIndex, choice_index: choiceIndex }) }),
    skipSideEvents: (player: any) => request('/api/game/side-skip', { method: 'POST', body: JSON.stringify({ player }) }),
    
    getPlayerData: (player: any) => request('/api/game/player-data', { method: 'POST', body: JSON.stringify({ player }) }),
    gameLog: (player: any, type: string, data: any = {}) =>
        request('/api/game/log', { method: 'POST', body: JSON.stringify({ player, type, data }) }),
    listAllTitles: () => request('/api/titles/list'),
};
