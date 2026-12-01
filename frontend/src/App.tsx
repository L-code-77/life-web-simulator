import { useEffect, useRef, useState } from "react";
import { api } from "./api/gameApi";
import { S } from "./styles";
import type { Ending, GameEvent, LogEntry, Player, Talent } from "./types";
import LoginPage from "./pages/LoginPage";
import TalentPage from "./pages/TalentPage";
import GamePage from "./pages/GamePage";
import EndingPage from "./pages/EndingPage";
import AchievementsPage from "./pages/AchievementsPage";
import LeaderboardPage from "./pages/LeaderboardPage";
import SavesPage from "./pages/SavesPage";

const PT_KEY = "lifesim_playthrough_stats";

function readPlaythroughStats(): Record<string, any> {
  try {
    const raw = localStorage.getItem(PT_KEY);
    const value = raw ? JSON.parse(raw) : {};
    return value && typeof value === "object" ? value : {};
  } catch {
    return {};
  }
}

function writePlaythroughStats(stats: Record<string, any>) {
  try { localStorage.setItem(PT_KEY, JSON.stringify(stats)); } catch { /* 忽略存储不可用 */ }
}

function unionIds(a: any, b: any): string[] {
  const left = Array.isArray(a) ? a : [];
  const right = Array.isArray(b) ? b : [];
  return Array.from(new Set([...left, ...right].filter(Boolean)));
}

export default function App() {
  const [page, setPage] = useState("login");
  const [player, setPlayer] = useState<Player | null>(null);
  const [evt, setEvt] = useState<GameEvent | null>(null);
  const [evtToken, setEvtToken] = useState<string>("");
  const [ending, setEnding] = useState<Ending | null>(null);
  const [log, setLog] = useState<LogEntry[]>([]);
  const [msg, setMsg] = useState("");
  const [msgKind, setMsgKind] = useState<"error" | "success">("error");
  const [user, setUser] = useState("");
  const [pw, setPw] = useState("");
  const [name, setName] = useState("");
  const [isLogin, setIsLogin] = useState(true);
  const [loggedIn, setLoggedIn] = useState(!!localStorage.getItem("token"));
  const [guest, setGuest] = useState(false);
  const [ach, setAch] = useState<any[]>([]);
  const [lb, setLb] = useState<any[]>([]);
  const [svs, setSvs] = useState<any[]>([]);
  const [tp, setTp] = useState<Talent[]>([]);
  const [selT, setSelT] = useState<Talent[]>([]);
  const [maxSelect, setMaxSelect] = useState(3);
  const [showDerived, setShowDerived] = useState(false);
  const [titleMeta, setTitleMeta] = useState<Record<string, { name: string; icon: string }>>({});
  const endCommittedRef = useRef(false);

  useEffect(() => {
    api.getAchievements().then(d => setAch(d.achievements || d || [])).catch(() => {});
    api.getTitles().then(d => {
      const map: Record<string, { name: string; icon: string }> = {};
      (d.titles || []).forEach((t: any) => { map[t.id] = { name: t.name, icon: t.icon }; });
      setTitleMeta(map);
    }).catch(() => {});
  }, []);

  const doAuth = async () => {
    setMsg("");
    if (!user || !pw) { setMsg("请输入用户名和密码"); return; }
    try {
      const d = await (isLogin ? api.login(user, pw) : api.register(user, pw));
      if (d.token) localStorage.setItem("token", d.token);
      setLoggedIn(true); setGuest(false);
    } catch (e: any) { setMsg(e.message); }
  };

  const openTalent = async () => {
    try {
      setMsg("");
      const stats = readPlaythroughStats();
      const rawPt = Number(stats["累计重开次数"] || 0);
      const playthrough = Number.isFinite(rawPt) ? Math.max(0, Math.floor(rawPt)) : 0;
      const d = await api.getTalentPoolNG(playthrough);
      const pool: Talent[] = d.available || d.pool || [];
      setTp(pool.length > 6 ? [...pool].sort(() => Math.random() - 0.5).slice(0, 6) : pool);
      setSelT([]); setMaxSelect(d.max_select || 3); setPage("talent");
    } catch (e: any) { setMsgKind("error"); setMsg(e.message); }
  };

  const confirmTalent = async () => {
    try {
      const n = name.trim() || "路人";
      const d = await api.startGame(n, selT.map(t => t.id || t.name), readPlaythroughStats());
      endCommittedRef.current = false;
      setPlayer(d.player); setEvt(d.current_event); setEvtToken(d.event_token || ""); setPage("game");
    } catch (e: any) { setMsgKind("error"); setMsg(e.message); }
  };

  const toggleTalent = (t: Talent) => {
    const id = t.id || t.name;
    setSelT(p =>
      p.find(x => (x.id || x.name) === id)
        ? p.filter(x => (x.id || x.name) !== id)
        : p.length < maxSelect ? [...p, t] : p
    );
  };

  const loadEvt = async (p: Player) => {
    try { const d = await api.getEvent(p); setEvt(d.event); setEvtToken(d.event_token || ""); } catch (e: any) { setMsg(e.message); }
  };

  const pick = async (idx: number) => {
    if (!player || !evt) return;
    try {
      setMsg("");
      const d = await api.makeChoice(player, idx, evtToken);
      const beforeTitles: string[] = player["已获得称号"] || [];
      const afterTitles: string[] = d.player["已获得称号"] || [];
      const newTitle = afterTitles.find(t => !beforeTitles.includes(t));
      if (newTitle) {
        const meta = titleMeta[newTitle];
        setMsgKind("success");
        setMsg("获得称号：" + (meta ? meta.icon + " " + meta.name : newTitle));
      }
      setPlayer(d.player);
      const logEntry: LogEntry = d.result || { 年龄: player["年龄"], 选择: evt.choices?.[idx]?.text || "", 事件: evt.title || "" };
      setLog(p => [logEntry, ...p].slice(0, 30));
      if (d.player["ascension_chosen"] || d.player["fusion_ending_chosen"]) {
        await showEnd(d.player);
        return;
      }
      const a = await api.advance(d.player, 1);
      setPlayer(a.player);
      if (!a.player["存活"]) { await showEnd(a.player); return; }
      if (a.event) { setEvt(a.event); setEvtToken(a.event_token || ""); }
      else { await loadEvt(a.player); }
    } catch (e: any) { setMsgKind("error"); setMsg(e.message); }
  };

  const showEnd = async (p: Player) => {
    if (endCommittedRef.current) return;
    endCommittedRef.current = true;
    try {
      const e = await api.getEnding(p);
      const endingView = {
        ...(e.ending || e),
        achievements: e.achievements || [],
        achievement_details: e.achievement_details || [],
        titles: e.titles || [],
        title_details: e.title_details || [],
        ending_id: e.ending_id || (e.ending || {}).id || "",
      };
      setEnding(endingView);
      try { await api.getSummary(p); } catch (_) {}
      setPage("ending");
      const stats = readPlaythroughStats();
      const count = Math.max(0, Number(stats["累计重开次数"] || 0)) + 1;
      writePlaythroughStats({
        ...stats,
        "累计重开次数": count,
        "NG额外天赋槽": Math.min(3, Math.floor(count / 3)),
        "成就保留": unionIds(stats["成就保留"], e.achievements || p["已解锁成就"]),
        "已解锁结局": unionIds(stats["已解锁结局"], [endingView.ending_id]),
      });
      if (loggedIn) {
        try {
          const es = e.ending || e;
          await api.submitScore(es.score || 0, p["年龄"] || 0, es.name || "", "",
            e.achievements || p["已解锁成就"] || [], p, endingView.ending_id);
        } catch (_) { /* 游客或未登录时不阻塞结算 */ }
      }
    } catch (e: any) { endCommittedRef.current = false; setMsgKind("error"); setMsg(e.message); }
  };

  const openSaves = async () => {
    try { const d = await api.listSaves(); setSvs(d.saves || []); setPage("saves"); } catch (_) { }
  };

  const openAchievements = () => {
    api.getAchievements().then(d => {
      const list = d.achievements || d || [];
      const local = new Set<string>(player?.["已解锁成就"] || []);
      setAch(list.map((a: any) => local.has(a.id) ? { ...a, unlocked: true } : a));
    }).catch(() => { });
    setPage("achievements");
  };

  const openLeaderboard = () => {
    api.getLeaderboard().then(d => setLb(d.leaderboard || d || [])).catch(() => { });
    setPage("leaderboard");
  };

  const exitGame = () => {
    setPlayer(null); setEvt(null); setEvtToken(""); setEnding(null); setLog([]);
    setMsg(""); setMsgKind("error"); endCommittedRef.current = false; setPage("login");
  };

  const resetRun = () => {
    setPlayer(null); setEvt(null); setEvtToken(""); setEnding(null); setLog([]);
    setMsg(""); setMsgKind("error"); endCommittedRef.current = false;
  };

  const restartGame = () => {
    resetRun();
    openTalent();
  };

  const backToGameOrLogin = () => setPage(player ? "game" : "login");

  const saveSlot = async (slot: number) => {
    if (!player) return;
    try {
      await api.saveGame(slot, player);
      const d = await api.listSaves(); setSvs(d.saves || []);
    } catch (e: any) { setMsg(e.message); }
  };

  const loadSlot = async (slot: number) => {
    try {
      const d = await api.loadSave(slot);
      if (d?.player) {
        endCommittedRef.current = false;
        setPlayer(d.player); setPage("game"); await loadEvt(d.player);
      }
    } catch (e: any) { setMsg(e.message); }
  };

  const logout = () => {
    localStorage.removeItem("token"); setLoggedIn(false);
    setGuest(false); setUser(""); setPw("");
  };

  // ==================== RENDER PAGES ====================

  if (page === "login") {
    return (
      <LoginPage
        msg={msg} loggedIn={loggedIn} guest={guest} isLogin={isLogin}
        user={user} pw={pw} name={name}
        setIsLogin={setIsLogin} setUser={setUser} setPw={setPw} setName={setName}
        setGuest={setGuest} setMsg={setMsg}
        onAuth={doAuth} onStart={openTalent} onLogout={logout}
      />
    );
  }

  if (page === "talent") {
    return (
      <TalentPage
        tp={tp} selT={selT} maxSelect={maxSelect}
        onToggle={toggleTalent} onConfirm={confirmTalent}
        onRedraw={openTalent} onBack={() => setPage("login")}
      />
    );
  }

  if (page === "game") {
    return (
      <GamePage
        player={player} evt={evt} log={log} msg={msg} msgKind={msgKind}
        titleMeta={titleMeta}
        loggedIn={loggedIn} showDerived={showDerived}
        onToggleDerived={() => setShowDerived(!showDerived)}
        onPick={pick} onOpenSaves={openSaves}
        onOpenAchievements={openAchievements}
        onOpenLeaderboard={openLeaderboard} onExit={exitGame}
      />
    );
  }

  if (page === "ending") {
    return <EndingPage ending={ending} player={player}
      onRestart={restartGame} onHome={exitGame} />;
  }

  if (page === "achievements") {
    return <AchievementsPage ach={ach} onBack={backToGameOrLogin} />;
  }

  if (page === "leaderboard") {
    return <LeaderboardPage lb={lb} onBack={backToGameOrLogin} />;
  }

  if (page === "saves") {
    return (
      <SavesPage
        svs={svs} player={player} onBack={backToGameOrLogin}
        onSave={saveSlot} onLoad={loadSlot}
      />
    );
  }

  return <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center", color: "#888" }}>
    Loading...
  </div>;
}
