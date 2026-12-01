import {
  S, AICON, ACOL, ALL_ATTRS, DERIVED_ATTRS, DICON, DCOL,
  SYSTEM_NAMES, SYSTEM_ICONS, ATTR_CAPS, DERIVED_CAPS, realmThreshold,
} from "../styles";
import type { GameEvent, LogEntry, Player } from "../types";

interface GamePageProps {
  player: Player | null;
  evt: GameEvent | null;
  log: LogEntry[];
  msg: string;
  msgKind?: "error" | "success";
  titleMeta?: Record<string, { name: string; icon: string }>;
  loggedIn: boolean;
  showDerived: boolean;
  onToggleDerived: () => void;
  onPick: (index: number) => void;
  onOpenSaves: () => void;
  onOpenAchievements: () => void;
  onOpenLeaderboard: () => void;
  onExit: () => void;
}

export default function GamePage({
  player, evt, log, msg, msgKind, titleMeta, loggedIn, showDerived,
  onToggleDerived, onPick, onOpenSaves, onOpenAchievements,
  onOpenLeaderboard, onExit,
}: GamePageProps) {
  if (!player) {
    return <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center", color: "#888" }}>
      加载中...
    </div>;
  }
  const q = player["季度"] || 1;
  const ms = player.main_system;
  const sd = ms ? (player.hidden_systems || {})[ms] : null;
  const seasons = ["春", "夏", "秋", "冬"];

  return (
    <div style={{ ...S.page, padding: 16 }}>
      <div style={{ maxWidth: 960, margin: "0 auto" }}>
        {/* Header */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
          <div style={{ fontSize: 18, fontWeight: "bold" }}>
            {seasons[q - 1] || "春"} 第{player["年龄"]}岁 第{q}季度
          </div>
          <div style={{ display: "flex", gap: 8 }}>
            {loggedIn && <button style={S.sbtn} onClick={onOpenSaves}>存档</button>}
            <button style={S.sbtn} onClick={onOpenAchievements}>成就</button>
            <button style={S.sbtn} onClick={onOpenLeaderboard}>排行</button>
            <button style={S.sbtn} onClick={onExit}>退出</button>
          </div>
        </div>

        {msg && (
          <div style={{ padding: "10px 16px", borderRadius: 8,
            background: msgKind === "success" ? "rgba(76,175,80,0.15)" : "rgba(231,76,60,0.15)",
            border: "1px solid " + (msgKind === "success" ? "rgba(76,175,80,0.3)" : "rgba(231,76,60,0.3)"),
            color: msgKind === "success" ? "#4caf50" : "#e74c3c", fontSize: 13, marginBottom: 12 }}>{msg}</div>
        )}

        {/* Three column layout */}
        <div style={{ display: "grid", gridTemplateColumns: "200px 1fr 200px", gap: 12, alignItems: "start" }}>
          {/* Left: Attributes */}
          <div style={S.card}>
            <div style={{ fontSize: 13, fontWeight: "bold", marginBottom: 8, color: "#aaa" }}>属性</div>
            {ALL_ATTRS.map(a => {
              const v = player[a] || 0;
              return (
                <div key={a} style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 3, fontSize: 12 }}>
                  <span>{AICON[a] || "❓"}</span>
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
                onClick={onToggleDerived}>
                {showDerived ? "▼ 收起派生" : "▲ 展开派生"}
              </span>
            </div>
            {showDerived && (
              <div style={{ borderTop: "1px solid rgba(255,255,255,0.06)", marginTop: 4, paddingTop: 4 }}>
                {DERIVED_ATTRS.map(a => {
                  const v = player[a] || 0;
                  return (
                    <div key={a} style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 3, fontSize: 11 }}>
                      <span>{DICON[a] || "❓"}</span>
                      <span style={{ minWidth: 40, color: "#777", fontSize: 10 }}>{a}</span>
                      <div style={{ flex: 1, height: 4, background: "rgba(255,255,255,0.06)", borderRadius: 2, overflow: "hidden" }}>
                        <div style={{
                          width: Math.min(100, Math.max(0, v) / (DERIVED_CAPS[a] || 200) * 100) + "%",
                          height: "100%", background: DCOL[a] || "#666", borderRadius: 2
                        }} />
                      </div>
                      <span style={{ minWidth: 20, textAlign: "right", fontWeight: "bold", color: DCOL[a] || "#888", fontSize: 10 }}>{v}</span>
                    </div>
                  );
                })}
              </div>
            )}
            {player["天赋"] && player["天赋"].length > 0 && (
              <div style={{ marginTop: 8, borderTop: "1px solid rgba(255,255,255,0.06)", paddingTop: 8 }}>
                <div style={{ fontSize: 11, color: "#aaa", marginBottom: 4 }}>天赋</div>
                {player["天赋"].map((t: any, i: number) => (
                  <div key={i} style={{ fontSize: 10, color: "#888", marginBottom: 2 }}>
                    {t.icon || "✨"} {t.name || t}
                  </div>
                ))}
              </div>
            )}
            {player["已获得称号"] && player["已获得称号"].length > 0 && (
              <div style={{ marginTop: 8, borderTop: "1px solid rgba(255,255,255,0.06)", paddingTop: 8 }}>
                <div style={{ fontSize: 11, color: "#aaa", marginBottom: 4 }}>称号</div>
                {player["已获得称号"].map((tid: string, i: number) => (
                  <div key={i} style={{ fontSize: 10, color: "#ffd700", marginBottom: 2 }}>
                    {titleMeta?.[tid]?.icon || "🏅"} {titleMeta?.[tid]?.name || tid}
                  </div>
                ))}
              </div>
            )}
            {ms && sd && (
              <div style={{ marginTop: 8, padding: 8,
                background: "rgba(102,126,234,0.1)", borderRadius: 8,
                border: "1px solid rgba(102,126,234,0.2)" }}>
                <div style={{ fontSize: 12, color: "#667eea", fontWeight: "bold" }}>
                  {SYSTEM_ICONS[ms] || "❓"} {SYSTEM_NAMES[ms] || ms}
                </div>
                <div style={{ fontSize: 11, color: "#888" }}>
                  境界: 第{sd.realm || 0}境
                </div>
                <div style={{ fontSize: 11, color: "#888" }}>
                  进度: {sd.progress || 0}/{realmThreshold(sd.realm || 0)}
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
                  {evt.choices?.map((c, i) => (
                    <button key={i} disabled={!!c.disabled}
                      onClick={() => { if (!c.disabled) onPick(i); }}
                      style={{ width: "100%", textAlign: "left", padding: "12px 16px",
                        borderRadius: 10, border: "1px solid rgba(255,255,255,0.1)",
                        background: "rgba(255,255,255,0.05)", color: "#ccc",
                        fontSize: 13, cursor: c.disabled ? "not-allowed" : "pointer",
                        opacity: c.disabled ? 0.45 : 1 }}>
                      <div style={{ marginBottom: 4 }}>{c.text}</div>
                      {(evt._actual_effects?.[i] || c.effects) && (
                        <div style={{ display: "flex", flexWrap: "wrap", gap: "3px 8px", fontSize: 10 }}>
                          {Object.entries(evt._actual_effects?.[i] || c.effects).map(([k, v]) => {
                            if (typeof v === "boolean") return null;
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
                <p>加载中...</p>
              </div>
            )}
          </div>

          {/* Right: Log */}
          <div style={S.card}>
            <div style={{ fontSize: 13, fontWeight: "bold", marginBottom: 8, color: "#aaa" }}>历程</div>
            <div style={{ maxHeight: 400, overflowY: "auto", fontSize: 11, color: "#888" }}>
              {log.slice(0, 30).map((l, i) => (
                <div key={i} style={{ padding: "4px 0", borderBottom: "1px solid rgba(255,255,255,0.03)" }}>
                  <span style={{ color: "#666" }}>
                    {l["年龄"] == null ? "?" : l["年龄"]}岁
                  </span>
                  <span style={{ color: "#aaa" }}>
                    {" "}{(l["选择"] || "").slice(0, 15)}
                    {(l["选择"] || "").length > 15 ? "..." : ""}
                  </span>
                  <div style={{ color: "#777", fontSize: 10 }}>{l["事件"] || ""}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
