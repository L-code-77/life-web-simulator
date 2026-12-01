import { S } from "../styles";
import type { Player } from "../types";

interface SaveItem {
  slot: number;
  player?: Record<string, any>;
  age?: number;
  [key: string]: any;
}

interface SavesPageProps {
  svs: SaveItem[];
  player: Player | null;
  onBack: () => void;
  onSave: (slot: number) => Promise<void>;
  onLoad: (slot: number) => Promise<void>;
}

export default function SavesPage({ svs, player, onBack, onSave, onLoad }: SavesPageProps) {
  return (
    <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ ...S.card, width: 420, maxWidth: "90%" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
          <h2 style={{ margin: 0, color: "#fff", fontSize: 18 }}>存档管理</h2>
          <button style={S.sbtn} onClick={onBack}>返回</button>
        </div>
        {[1, 2, 3, 4, 5].map(slot => {
          const sv = (svs || []).find(s => s.slot === slot);
          return (
            <div key={slot} style={{ display: "flex", justifyContent: "space-between",
              alignItems: "center", padding: "10px 14px", borderRadius: 8,
              border: "1px solid rgba(255,255,255,0.08)",
              background: "rgba(255,255,255,0.03)", marginBottom: 8 }}>
              <div>
                <div style={{ fontSize: 13, color: "#ccc", fontWeight: "bold" }}>档位 {slot}</div>
                {sv ? (
                  <div style={{ fontSize: 11, color: "#888" }}>
                    {sv.player?.name || "未知"} - {sv.player?.["年龄"] ?? sv.age ?? 0}岁
                  </div>
                ) : <div style={{ fontSize: 11, color: "#666" }}>空档</div>}
              </div>
              <div style={{ display: "flex", gap: 6 }}>
                {player && (
                  <button style={{ ...S.sbtn, fontSize: 10, padding: "4px 10px", color: "#4caf50", borderColor: "#4caf50" }}
                    onClick={() => onSave(slot)}>存档</button>
                )}
                {sv && (
                  <button style={{ ...S.sbtn, fontSize: 10, padding: "4px 10px", color: "#667eea", borderColor: "#667eea" }}
                    onClick={() => onLoad(slot)}>读取</button>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
