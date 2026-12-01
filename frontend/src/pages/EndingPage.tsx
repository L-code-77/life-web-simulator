import { S } from "../styles";
import type { Ending, Player } from "../types";

interface EndingPageProps {
  ending: Ending | null;
  player: Player | null;
  onRestart: () => void;
  onHome: () => void;
}

export default function EndingPage({ ending, player, onRestart, onHome }: EndingPageProps) {
  const e = ending || {} as Ending;
  const al = e.achievement_details || e.achievements || [];
  const achList = Array.isArray(al) ? al : [];
  const titleList = Array.isArray(e.title_details) && e.title_details.length > 0
    ? e.title_details
    : (Array.isArray(e.titles) ? e.titles : []);
  return (
    <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ ...S.card, width: 440, maxWidth: "90%", textAlign: "center" }}>
        <div style={{ fontSize: 64, marginBottom: 8 }}>{e.icon || "\u{1F3C6}"}</div>
        <h2 style={{ margin: 0, fontSize: 22, color: "#ffd700" }}>{e.name || "人生终章"}</h2>
        <div style={{ fontSize: 14, color: "#667eea", fontWeight: "bold", marginTop: 4 }}>
          评分: {e.score || 0} 分
        </div>
        <p style={{ fontSize: 13, color: "#aaa", margin: "12px 0", lineHeight: 1.6 }}>{e.desc || ""}</p>
        <div style={{ fontSize: 12, color: "#888", marginBottom: 12 }}>
          {e.age_text || ("享年 " + (player?.age || player?.["年龄"] || 0) + " 岁")}
        </div>
        {titleList.length > 0 && (
          <div style={{ borderTop: "1px solid rgba(255,255,255,0.06)", paddingTop: 12 }}>
            <div style={{ fontSize: 12, color: "#aaa", fontWeight: "bold", marginBottom: 8 }}>
              已获称号 ({titleList.length})
            </div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 6, justifyContent: "center" }}>
              {titleList.map((t: any, i: number) => (
                <span key={i} style={{ padding: "4px 10px", borderRadius: 999,
                  background: "rgba(255,215,0,0.08)", border: "1px solid rgba(255,215,0,0.25)",
                  fontSize: 11, color: "#ffd700" }}>
                  {t.icon || "🏅"} {t.name || t}
                </span>
              ))}
            </div>
          </div>
        )}
        {achList.length > 0 && (
          <div style={{ borderTop: "1px solid rgba(255,255,255,0.06)", paddingTop: 12 }}>
            <div style={{ fontSize: 12, color: "#aaa", fontWeight: "bold", marginBottom: 8 }}>
              已解锁成就 ({achList.length})
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6,
              maxHeight: 180, overflowY: "auto", paddingRight: 4 }}>
              {achList.map((a: any, i: number) => (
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
          <button style={{ ...S.btn, flex: 1 }} onClick={onRestart}>再来一局</button>
          <button style={S.sbtn} onClick={onHome}>返回主页</button>
        </div>
      </div>
    </div>
  );
}
