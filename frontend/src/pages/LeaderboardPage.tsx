import { S } from "../styles";

interface LeaderboardItem {
  username?: string;
  name?: string;
  score?: number;
  [key: string]: any;
}

interface LeaderboardPageProps {
  lb: LeaderboardItem[];
  onBack: () => void;
}

export default function LeaderboardPage({ lb, onBack }: LeaderboardPageProps) {
  return (
    <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ ...S.card, width: 420, maxWidth: "90%" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
          <h2 style={{ margin: 0, color: "#fff", fontSize: 18 }}>排行榜</h2>
          <button style={S.sbtn} onClick={onBack}>返回</button>
        </div>
        {(!lb || lb.length === 0) ? (
          <p style={{ textAlign: "center", color: "#888", fontSize: 13, padding: 20 }}>暂无数据</p>
        ) : lb.slice(0, 20).map((e, i) => (
          <div key={i} style={{ display: "flex", justifyContent: "space-between",
            padding: "6px 0", borderBottom: "1px solid rgba(255,255,255,0.04)", fontSize: 12 }}>
            <span style={{
              color: i === 0 ? "#ffd700" : i === 1 ? "#c0c0c0" : i === 2 ? "#cd7f32" : "#888",
              minWidth: 20
            }}>#{i + 1}</span>
            <span style={{ color: "#ccc", flex: 1, marginLeft: 8 }}>
              {e.username || e.name || "未知"}
            </span>
            <span style={{ color: "#ffd700", fontWeight: "bold" }}>{e.score || 0} 分</span>
          </div>
        ))}
      </div>
    </div>
  );
}
