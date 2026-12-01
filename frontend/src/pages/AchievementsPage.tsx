import { S } from "../styles";

interface AchievementItem {
  icon?: string;
  name?: string;
  desc?: string;
  unlocked?: boolean;
  [key: string]: any;
}

interface AchievementsPageProps {
  ach: AchievementItem[];
  onBack: () => void;
}

export default function AchievementsPage({ ach, onBack }: AchievementsPageProps) {
  const sorted = [...(ach || [])].sort((a, b) => (b.unlocked ? 1 : 0) - (a.unlocked ? 1 : 0));
  const unlockedCount = (ach || []).filter(a => a.unlocked).length;
  const allCount = (ach || []).length;
  return (
    <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ ...S.card, width: 420, maxWidth: "90%", maxHeight: "85vh", overflowY: "auto" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
          <h2 style={{ margin: 0, color: "#fff", fontSize: 18 }}>成就</h2>
          <button style={S.sbtn} onClick={onBack}>返回</button>
        </div>
        <div style={{ fontSize: 10, color: "#888", marginBottom: 12 }}>
          已解锁: <strong style={{ color: "#4caf50" }}>{unlockedCount}</strong> / {allCount}
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
          {sorted.map((a, i) => (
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
