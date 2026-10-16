import React, { useState, useEffect } from "react";
import { api } from "./api/gameApi";
import { S, AICON, ACOL, ALL_ATTRS, DERIVED_ATTRS, DICON, DCOL, SYSTEM_NAMES, SYSTEM_ICONS, ATTR_CAPS } from "./styles";

// Helper: format attribute change display
function formatAttr(effects: any, idx: number): string[] {
  const e = effects?.[idx] || {};
  const parts: string[] = [];
  for (const [k, v] of Object.entries(e)) {
    const n = Number(v);
    if (!isNaN(n)) parts.push(k + (n >= 0 ? "+" : "") + n);
  }
  return parts;
}

export default function App() {
  const [page, setPage] = useState("login");
  const [player, setPlayer] = useState<any>(null);
  const [evt, setEvt] = useState<any>(null);
  const [ending, setEnding] = useState<any>(null);
  const [log, setLog] = useState<any[]>([]);
  const [msg, setMsg] = useState("");
  const [user, setUser] = useState("");
  const [pw, setPw] = useState("");
  const [name, setName] = useState("");
  const [isLogin, setIsLogin] = useState(true);
  const [loggedIn, setLoggedIn] = useState(!!localStorage.getItem("token"));
  const [guest, setGuest] = useState(false);
  const [ach, setAch] = useState<any[]>([]);
  const [lb, setLb] = useState<any[]>([]);
  const [svs, setSvs] = useState<any[]>([]);
  const [tp, setTp] = useState<any[]>([]);
  const [selT, setSelT] = useState<any[]>([]);
  const [maxSelect, setMaxSelect] = useState(3);
  const [showDerived, setShowDerived] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.getAchievements().then(d => setAch(d.achievements || d || [])).catch(() => {});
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
      const d = await api.getTalentPool();
      const pool = d.pool || [];
      setTp(pool.length > 6 ? pool.sort(() => Math.random() - 0.5).slice(0, 6) : pool);
      setSelT([]); setMaxSelect(d.max_select || 3); setPage("talent");
    } catch (e: any) { setMsg(e.message); }
  };

  const confirmTalent = async () => {
    try {
      const n = name.trim() || "\u8def\u4eba";
      const d = await api.startGame(n, selT.map((t: any) => t.id || t.name));
      setPlayer(d.player); setEvt(d.current_event); setPage("game");
    } catch (e: any) { setMsg(e.message); }
  };

  const toggleTalent = (t: any) => {
    const id = t.id || t.name;
    setSelT((p: any[]) =>
      p.find((x: any) => (x.id || x.name) === id)
        ? p.filter((x: any) => (x.id || x.name) !== id)
        : p.length < maxSelect ? [...p, t] : p
    );
  };

  const loadEvt = async (p: any) => {
    try { const d = await api.getEvent(p); setEvt(d.event); } catch (e: any) { setMsg(e.message); }
  };

  const pick = async (idx: number) => {
    if (!player || !evt) return;
    try {
      const d = await api.makeChoice(player, idx, evt);
      setPlayer(d.player);
      const logEntry = d.result || { age: player["\u5e74\u9f84"], choice: evt.choices?.[idx]?.text || "", event: evt.title || "" };
      setLog((p: any[]) => [logEntry, ...p].slice(0, 30));
      const a = await api.advance(d.player, 1);
      setPlayer(a.player);
      if (!a.player["\u5b58\u6d3b"]) { await showEnd(a.player); return; }
      await loadEvt(a.player);
    } catch (e: any) { setMsg(e.message); }
  };

  const showEnd = async (p: any) => {
    try {
      const e = await api.getEnding(p);
      setEnding(e.ending || e);
      try { await api.getSummary(p); } catch (_) {}
      setPage("ending");
      try {
        const es = e.ending || e;
        await api.submitScore(es.score || 0, p["\u5e74\u9f84"] || 0, es.name || "", "");
      } catch (_) {}
    } catch (e: any) { setMsg(e.message); }
  };

  // ==================== RENDER PAGES ====================

  if (page === "login") {
    return (
      <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ ...S.card, width: 400, maxWidth: "90%", textAlign: "center" }}>
          <h1 style={{ margin: "0 0 8px", fontSize: 28,
            background: "linear-gradient(135deg,#667eea,#764ba2)",
            WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>
            \u4eba\u751f\u6a21\u62df\u5668
          </h1>
          <p style={{ fontSize: 13, color: "#888", marginBottom: 20 }}>
            \u4ece\u51fa\u751f\u5230\u6b7b\u4ea1\uff0c\u6bcf\u4e00\u6b21\u9009\u62e9\u90fd\u5f71\u54cd\u4f60\u7684\u547d\u8fd0\u8f68\u8ff9
          </p>
          {msg && (
            <div style={{ padding: "8px 12px", borderRadius: 6,
              background: "rgba(231,76,60,0.15)", border: "1px solid rgba(231,76,60,0.3)",
              color: "#e74c3c", fontSize: 12, marginBottom: 12 }}>{msg}</div>
          )}
          {!loggedIn && !guest && (
            <div>
              <div style={{ display: "flex", gap: 8, justifyContent: "center", marginBottom: 16 }}>
                <button onClick={() => setIsLogin(true)}
                  style={{ padding: "8px 20px", borderRadius: 8, border: "none",
                    background: isLogin ? "linear-gradient(135deg,#667eea,#764ba2)" : "transparent",
                    color: isLogin ? "#fff" : "#888", cursor: "pointer", fontSize: 13, fontWeight: "bold" }}>
                  \u767b\u5f55
                </button>
                <button onClick={() => setIsLogin(false)}
                  style={{ padding: "8px 20px", borderRadius: 8, border: "none",
                    background: !isLogin ? "linear-gradient(135deg,#667eea,#764ba2)" : "transparent",
                    color: !isLogin ? "#fff" : "#888", cursor: "pointer", fontSize: 13, fontWeight: "bold" }}>
                  \u6ce8\u518c
                </button>
              </div>
              <input style={S.inp} placeholder="\u7528\u6237\u540d" value={user}
                onChange={e => setUser(e.target.value)} />
              <div style={{ height: 8 }} />
              <input style={S.inp} type="password" placeholder="\u5bc6\u7801" value={pw}
                onChange={e => setPw(e.target.value)} />
              <div style={{ height: 16 }} />
              <button style={{ ...S.btn, width: "100%" }} onClick={doAuth}>
                {isLogin ? "\u767b\u5f55" : "\u6ce8\u518c"}
              </button>
              <div style={{ marginTop: 12, fontSize: 12, color: "#666" }}>
                <span style={{ cursor: "pointer", color: "#667eea" }}
                  onClick={() => { setGuest(true); setMsg(""); }}>
                  \u6e38\u5ba2\u6a21\u5f0f
                </span>
              </div>
            </div>
          )}
          {(loggedIn || guest) && (
            <div>
              <input style={S.inp} placeholder="\u8f93\u5165\u73a9\u5bb6\u540d\u79f0" value={name}
                onChange={e => setName(e.target.value)} />
              <div style={{ height: 12 }} />
              <button style={{ ...S.btn, width: "100%" }} onClick={openTalent}>
                \u5f00\u59cb\u65b0\u6e38\u620f
              </button>
              {loggedIn && (
                <div style={{ marginTop: 8 }}>
                  <button style={S.sbtn}
                    onClick={() => { localStorage.removeItem("token"); setLoggedIn(false);
                      setGuest(false); setUser(""); setPw(""); }}>
                    \u5207\u6362\u8d26\u53f7
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    );
  }

  if (page === "talent") {
    return (
      <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center", padding: 16 }}>
        <div style={{ ...S.card, width: 600, maxWidth: "100%", maxHeight: "90vh", overflowY: "auto" }}>
          <h2 style={{ margin: "0 0 4px", color: "#fff", fontSize: 20, textAlign: "center" }}>
            \u62bd\u53d6\u5929\u8d4b (\u9009{maxSelect}\u4e2a)
          </h2>
          <p style={{ fontSize: 12, color: "#888", textAlign: "center", margin: "0 0 16px" }}>
            \u9009\u62e9\u4f60\u7684\u5929\u8d4b\uff0c\u5f71\u54cd\u4f60\u7684\u4eba\u751f\u8d77\u70b9
          </p>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
            {tp.map((t: any, i: number) => {
              const id = t.id || t.name;
              const sel = !!selT.find((x: any) => (x.id || x.name) === id);
              const rc = t.rarity === "SSR" ? "#ffd700" : t.rarity === "SR" ? "#c084fc" : t.rarity === "R" ? "#88ccff" : "#aaa";
              return (
                <div key={i} onClick={() => toggleTalent(t)}
                  style={{ padding: 12, borderRadius: 10,
                    background: sel ? "rgba(102,126,234,0.2)" : "rgba(255,255,255,0.04)",
                    border: "1px solid " + (sel ? "#667eea" : "rgba(255,255,255,0.06)"),
                    cursor: "pointer", transition: "all 0.2s" }}>
                  <div style={{ fontSize: 24 }}>{t.icon || "\u2728"}</div>
                  <div style={{ fontSize: 14, fontWeight: "bold", color: rc, marginTop: 4 }}>{t.name}</div>
                  <div style={{ fontSize: 11, color: "#aaa", marginTop: 4, lineHeight: 1.4 }}>{t.desc || ""}</div>
                  <div style={{ display: "flex", gap: 6, marginTop: 6 }}>
                    <span style={{ fontSize: 10, color: rc, padding: "2px 8px", borderRadius: 4, border: "1px solid " + rc }}>
                      {t.rarity || ""}
                    </span>
                    {sel ? <span style={{ fontSize: 10, color: "#4caf50", padding: "2px 8px", borderRadius: 4, border: "1px solid #4caf50" }}>
                      \u5df2\u9009\u62e9</span> : null}
                  </div>
                </div>
              );
            })}
          </div>
          <div style={{ display: "flex", gap: 10, marginTop: 16, justifyContent: "center" }}>
            <button style={S.sbtn} onClick={openTalent}>\u91cd\u65b0\u62bd\u53d6</button>
            <button style={{ ...S.btn, minWidth: 160 }} onClick={confirmTalent}>
              {selT.length > 0 ? "\u786e\u5b9a\u9009\u62e9 (" + selT.length + "/" + maxSelect + ")" : "\u786e\u5b9a\u9009\u62e9"}
            </button>
            <button style={{ ...S.sbtn, color: "#e74c3c", borderColor: "#e74c3c" }}
              onClick={() => setPage("login")}>\u8fd4\u56de</button>
          </div>
        </div>
      </div>
    );
  }

  if (page === "game") {
    if (!player) {
      return <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center", color: "#888" }}>
        \u52a0\u8f7d\u4e2d...
      </div>;
    }
    const q = player["\u5b63\u5ea6"] || 0;
    const ms = player.main_system;
    const sd = ms ? (player.hidden_systems || {})[ms] : null;
    const seasons = ["\u6625", "\u590f", "\u79cb", "\u51ac"];

    return (
      <div style={{ ...S.page, padding: 16 }}>
        <div style={{ maxWidth: 960, margin: "0 auto" }}>
          {/* Header */}
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
            <div style={{ fontSize: 18, fontWeight: "bold" }}>
              {seasons[q] || "\u6625"} \u7b2c{player["\u5e74\u9f84"]}\u5c81 \u7b2c{q + 1}\u5b63\u5ea6
            </div>
            <div style={{ display: "flex", gap: 8 }}>
              {loggedIn && <button style={S.sbtn} onClick={async () => {
                try { const d = await api.listSaves(); setSvs(d.saves || []); setPage("saves"); } catch (_) { }
              }}>\u5b58\u6863</button>}
              <button style={S.sbtn} onClick={() => {
                api.getAchievements().then(d => setAch(d.achievements || d || [])).catch(() => { });
                setPage("achievements");
              }}>\u6210\u5c31</button>
              <button style={S.sbtn} onClick={() => {
                api.getLeaderboard().then(d => setLb(d.leaderboard || d || [])).catch(() => { });
                setPage("leaderboard");
              }}>\u6392\u884c</button>
              <button style={S.sbtn} onClick={() => {
                setPlayer(null); setEvt(null); setEnding(null); setLog([]); setMsg(""); setPage("login");
              }}>\u9000\u51fa</button>
            </div>
          </div>

          {msg && (
            <div style={{ padding: "10px 16px", borderRadius: 8,
              background: "rgba(231,76,60,0.15)", border: "1px solid rgba(231,76,60,0.3)",
              color: "#e74c3c", fontSize: 13, marginBottom: 12 }}>{msg}</div>
          )}

          {/* Three column layout */}
          <div style={{ display: "grid", gridTemplateColumns: "200px 1fr 200px", gap: 12, alignItems: "start" }}>
            {/* Left: Attributes */}
            <div style={S.card}>
              <div style={{ fontSize: 13, fontWeight: "bold", marginBottom: 8, color: "#aaa" }}>\u5c5e\u6027</div>
              {ALL_ATTRS.map(a => {
                const v = player[a] || 0;
                return (
                  <div key={a} style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 3, fontSize: 12 }}>
                    <span>{AICON[a] || "\u2753"}</span>
                    <span style={{ minWidth: 36, color: "#999", fontSize: 11 }}>{a}</span>
                    <div style={{ flex: 1, height: 5, background: "rgba(255,255,255,0.08)", borderRadius: 3, overflow: "hidden" }}>
                      <div style={{
                        width: Math.min(100, Math.max(0, v) / (ATTR_CAPS[a] || 100) * 100) + "%",
                        height: "100%", background: ACOL[a] || "#888", borderRadius: 3
                      }} />
                    </div>
                    <span style={{ minWidth: 24, textAlign: "right", fontWeight: "bold", color: ACOL[a] || "#888" }}>{v}</span>
                  </div>
                );
              })}
              <div style={{ textAlign: "center", marginTop: 4 }}>
                <span style={{ fontSize: 10, color: "#667eea", cursor: "pointer" }}
                  onClick={() => setShowDerived(!showDerived)}>
                  {showDerived ? "\u25bc \u6536\u8d77\u6d3e\u751f" : "\u25b2 \u5c55\u5f00\u6d3e\u751f"}
                </span>
              </div>
              {showDerived && (
                <div style={{ borderTop: "1px solid rgba(255,255,255,0.06)", marginTop: 4, paddingTop: 4 }}>
                  {DERIVED_ATTRS.map(a => {
                    const v = player[a] || 0;
                    return (
                      <div key={a} style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 3, fontSize: 11 }}>
                        <span>{DICON[a] || "\u2753"}</span>
                        <span style={{ minWidth: 40, color: "#777", fontSize: 10 }}>{a}</span>
                        <div style={{ flex: 1, height: 4, background: "rgba(255,255,255,0.06)", borderRadius: 2, overflow: "hidden" }}>
                          <div style={{
                            width: Math.min(100, Math.max(0, v) / 150 * 100) + "%",
                            height: "100%", background: DCOL[a] || "#666", borderRadius: 2
                          }} />
                        </div>
                        <span style={{ minWidth: 20, textAlign: "right", fontWeight: "bold", color: DCOL[a] || "#888", fontSize: 10 }}>{v}</span>
                      </div>
                    );
                  })}
                </div>
              )}
              {player["\u5929\u8d4b"] && player["\u5929\u8d4b"].length > 0 && (
                <div style={{ marginTop: 8, borderTop: "1px solid rgba(255,255,255,0.06)", paddingTop: 8 }}>
                  <div style={{ fontSize: 11, color: "#aaa", marginBottom: 4 }}>\u5929\u8d4b</div>
                  {player["\u5929\u8d4b"].map((t: any, i: number) => (
                    <div key={i} style={{ fontSize: 10, color: "#888", marginBottom: 2 }}>
                      {t.icon || "\u2728"} {t.name || t}
                    </div>
                  ))}
                </div>
              )}
              {ms && sd && (
                <div style={{ marginTop: 8, padding: 8,
                  background: "rgba(102,126,234,0.1)", borderRadius: 8,
                  border: "1px solid rgba(102,126,234,0.2)" }}>
                  <div style={{ fontSize: 12, color: "#667eea", fontWeight: "bold" }}>
                    {SYSTEM_ICONS[ms] || "\u2753"} {SYSTEM_NAMES[ms] || ms}
                  </div>
                  <div style={{ fontSize: 11, color: "#888" }}>
                    \u5883\u754c: \u7b2c{sd.realm || 0}\u5883
                  </div>
                  <div style={{ fontSize: 11, color: "#888" }}>
                    \u8fdb\u5ea6: {sd.progress || 0}/{((sd.realm || 0) + 1) * 30}
                  </div>
                </div>
              )}
            </div>

            {/* Center: Event */}
            <div style={S.card}>
              {evt ? (
                <div>
                  <div style={{ fontSize: 16, fontWeight: "bold", marginBottom: 6 }}>{evt.title}</div>
                  <div style={{ fontSize: 13, color: "#aaa", marginBottom: 16, lineHeight: 1.6 }}>{evt.desc}</div>
                  <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                    {evt.choices?.map((c: any, i: number) => (
                      <button key={i} onClick={() => pick(i)}
                        style={{ width: "100%", textAlign: "left", padding: "12px 16px",
                          borderRadius: 10, border: "1px solid rgba(255,255,255,0.1)",
                          background: "rgba(255,255,255,0.05)", color: "#ccc",
                          fontSize: 13, cursor: "pointer" }}>
                        <div style={{ marginBottom: 4 }}>{c.text}</div>
                        {(evt._actual_effects?.[i] || c.effects) && (
                          <div style={{ display: "flex", flexWrap: "wrap", gap: "3px 8px", fontSize: 10 }}>
                            {Object.entries(evt._actual_effects?.[i] || c.effects).map(([k, v]: [string, any]) => {
                              const n = Number(v);
                              if (isNaN(n)) return null;
                              return (
                                <span key={k} style={{ color: n >= 0 ? "#4caf50" : "#e74c3c", fontWeight: "bold" }}>
                                  {k}{n >= 0 ? "+" : ""}{n}
                                </span>
                              );
                            })}
                          </div>
                        )}
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <div style={{ textAlign: "center", padding: 40, color: "#888" }}>
                  <p>\u52a0\u8f7d\u4e2d...</p>
                </div>
              )}
            </div>

            {/* Right: Log */}
            <div style={S.card}>
              <div style={{ fontSize: 13, fontWeight: "bold", marginBottom: 8, color: "#aaa" }}>\u5386\u7a0b</div>
              <div style={{ maxHeight: 400, overflowY: "auto", fontSize: 11, color: "#888" }}>
                {log.slice(0, 30).map((l: any, i: number) => (
                  <div key={i} style={{ padding: "4px 0", borderBottom: "1px solid rgba(255,255,255,0.03)" }}>
                    <span style={{ color: "#666" }}>
                      {l["\u5e74\u9f84"] == null ? "?" : l["\u5e74\u9f84"]}\u5c81
                    </span>
                    <span style={{ color: "#aaa" }}>
                      {" "}{(l["\u9009\u62e9"] || "").slice(0, 15)}
                      {(l["\u9009\u62e9"] || "").length > 15 ? "..." : ""}
                    </span>
                    <div style={{ color: "#777", fontSize: 10 }}>{l["\u4e8b\u4ef6"] || ""}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (page === "ending") {
    const e = ending || {};
    const al = e.achievement_details || e.achievements || [];
    const achList = Array.isArray(al) ? al : [];
    return (
      <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ ...S.card, width: 440, maxWidth: "90%", textAlign: "center" }}>
          <div style={{ fontSize: 64, marginBottom: 8 }}>{e.icon || "\u{1F3C6}"}</div>
          <h2 style={{ margin: 0, fontSize: 22, color: "#ffd700" }}>{e.name || "\u4eba\u751f\u7ec8\u7ae0"}</h2>
          <div style={{ fontSize: 14, color: "#667eea", fontWeight: "bold", marginTop: 4 }}>
            \u8bc4\u5206: {e.score || 0} \u5206
          </div>
          <p style={{ fontSize: 13, color: "#aaa", margin: "12px 0", lineHeight: 1.6 }}>{e.desc || ""}</p>
          <div style={{ fontSize: 12, color: "#888", marginBottom: 12 }}>
            {e.age_text || ("\u4eab\u5e74 " + (player?.age || player?.["\u5e74\u9f84"] || 0) + " \u5c81")}
          </div>
          {achList.length > 0 && (
            <div style={{ borderTop: "1px solid rgba(255,255,255,0.06)", paddingTop: 12 }}>
              <div style={{ fontSize: 12, color: "#aaa", fontWeight: "bold", marginBottom: 8 }}>
                \u5df2\u89e3\u9501\u6210\u5c31 ({achList.length})
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
                {achList.slice(0, 10).map((a: any, i: number) => (
                  <div key={i} style={{ padding: "6px 8px", borderRadius: 6,
                    background: "rgba(76,175,80,0.08)", border: "1px solid rgba(76,175,80,0.2)",
                    fontSize: 11, color: "#4caf50" }}>
                    <span style={{ fontSize: 14 }}>{a.icon || "\u{1F3C6}"}</span> <strong>{a.name || ""}</strong>
                    <div style={{ fontSize: 9, color: "#888", marginTop: 2 }}>{a.desc || ""}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
          <div style={{ display: "flex", gap: 8, marginTop: 16 }}>
            <button style={{ ...S.btn, flex: 1 }} onClick={() => setPage("login")}>\u518d\u6765\u4e00\u5c40</button>
            <button style={S.sbtn} onClick={() => setPage("login")}>\u8fd4\u56de\u4e3b\u9875</button>
          </div>
        </div>
      </div>
    );
  }

  if (page === "achievements") {
    const sorted = (ach || []).sort((a: any, b: any) => (b.unlocked ? 1 : 0) - (a.unlocked ? 1 : 0));
    const unlockedCount = (ach || []).filter((a: any) => a.unlocked).length;
    const allCount = (ach || []).length;
    return (
      <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ ...S.card, width: 420, maxWidth: "90%", maxHeight: "85vh", overflowY: "auto" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
            <h2 style={{ margin: 0, color: "#fff", fontSize: 18 }}>\u6210\u5c31</h2>
            <button style={S.sbtn} onClick={() => setPage(player ? "game" : "login")}>\u8fd4\u56de</button>
          </div>
          <div style={{ fontSize: 10, color: "#888", marginBottom: 12 }}>
            \u5df2\u89e3\u9501: <strong style={{ color: "#4caf50" }}>{unlockedCount}</strong> / {allCount}
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
            {sorted.map((a: any, i: number) => (
              <div key={i} style={{ padding: 10, borderRadius: 8,
                background: a.unlocked ? "rgba(76,175,80,0.06)" : "rgba(255,255,255,0.03)",
                border: "1px solid " + (a.unlocked ? "rgba(76,175,80,0.2)" : "rgba(255,255,255,0.06)"),
                opacity: a.unlocked ? 1 : 0.55 }}>
                <div style={{ fontSize: 16, marginBottom: 2 }}>{a.icon || "\u{1F3C6}"}</div>
                <div style={{ fontSize: 11, fontWeight: "bold", color: a.unlocked ? "#4caf50" : "#999", margin: "2px 0" }}>
                  {a.name}
                </div>
                <div style={{ fontSize: 9, color: "#777", lineHeight: 1.3 }}>{a.desc || ""}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (page === "leaderboard") {
    return (
      <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ ...S.card, width: 420, maxWidth: "90%" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
            <h2 style={{ margin: 0, color: "#fff", fontSize: 18 }}>\u6392\u884c\u699c</h2>
            <button style={S.sbtn} onClick={() => setPage(player ? "game" : "login")}>\u8fd4\u56de</button>
          </div>
          {(!lb || lb.length === 0) ? (
            <p style={{ textAlign: "center", color: "#888", fontSize: 13, padding: 20 }}>\u6682\u65e0\u6570\u636e</p>
          ) : lb.slice(0, 20).map((e: any, i: number) => (
            <div key={i} style={{ display: "flex", justifyContent: "space-between",
              padding: "6px 0", borderBottom: "1px solid rgba(255,255,255,0.04)", fontSize: 12 }}>
              <span style={{
                color: i === 0 ? "#ffd700" : i === 1 ? "#c0c0c0" : i === 2 ? "#cd7f32" : "#888",
                minWidth: 20
              }}>#{i + 1}</span>
              <span style={{ color: "#ccc", flex: 1, marginLeft: 8 }}>
                {e.username || e.name || "\u672a\u77e5"}
              </span>
              <span style={{ color: "#ffd700", fontWeight: "bold" }}>{e.score || 0} \u5206</span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (page === "saves") {
    return (
      <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ ...S.card, width: 420, maxWidth: "90%" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
            <h2 style={{ margin: 0, color: "#fff", fontSize: 18 }}>\u5b58\u6863\u7ba1\u7406</h2>
            <button style={S.sbtn} onClick={() => setPage(player ? "game" : "login")}>\u8fd4\u56de</button>
          </div>
          {[1, 2, 3, 4, 5].map(slot => {
            const sv = (svs || []).find((s: any) => s.slot === slot);
            return (
              <div key={slot} style={{ display: "flex", justifyContent: "space-between",
                alignItems: "center", padding: "10px 14px", borderRadius: 8,
                border: "1px solid rgba(255,255,255,0.08)",
                background: "rgba(255,255,255,0.03)", marginBottom: 8 }}>
                <div>
                  <div style={{ fontSize: 13, color: "#ccc", fontWeight: "bold" }}>\u6863\u4f4d {slot}</div>
                  {sv ? (
                    <div style={{ fontSize: 11, color: "#888" }}>
                      {sv.player?.name || "\u672a\u77e5"} - {sv.player?.age || 0}\u5c81
                    </div>
                  ) : <div style={{ fontSize: 11, color: "#666" }}>\u7a7a\u6863</div>}
                </div>
                <div style={{ display: "flex", gap: 6 }}>
                  {player && (
                    <button style={{ ...S.sbtn, fontSize: 10, padding: "4px 10px", color: "#4caf50", borderColor: "#4caf50" }}
                      onClick={async () => {
                        try { await api.saveGame(slot, player);
                          const d = await api.listSaves(); setSvs(d.saves || []);
                        } catch (e: any) { setMsg(e.message); }
                      }}>\u5b58\u6863</button>
                  )}
                  {sv && (
                    <button style={{ ...S.sbtn, fontSize: 10, padding: "4px 10px", color: "#667eea", borderColor: "#667eea" }}
                      onClick={async () => {
                        try { const d = await api.loadSave(slot);
                          if (d?.player) { setPlayer(d.player); setPage("game"); await loadEvt(d.player); }
                        } catch (e: any) { setMsg(e.message); }
                      }}>\u8bfb\u53d6</button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  return <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center", color: "#888" }}>
    Loading...
  </div>;
}
