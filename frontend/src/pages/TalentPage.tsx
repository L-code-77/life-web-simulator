import { S } from "../styles";
import type { Talent } from "../types";

interface TalentPageProps {
  tp: Talent[];
  selT: Talent[];
  maxSelect: number;
  onToggle: (talent: Talent) => void;
  onConfirm: () => void;
  onRedraw: () => void;
  onBack: () => void;
}

export default function TalentPage({
  tp, selT, maxSelect, onToggle, onConfirm, onRedraw, onBack,
}: TalentPageProps) {
  return (
    <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center", padding: 16 }}>
      <div style={{ ...S.card, width: 600, maxWidth: "100%", maxHeight: "90vh", overflowY: "auto" }}>
        <h2 style={{ margin: "0 0 4px", color: "#fff", fontSize: 20, textAlign: "center" }}>
          抽取天赋 (选{maxSelect}个)
        </h2>
        <p style={{ fontSize: 12, color: "#888", textAlign: "center", margin: "0 0 16px" }}>
          选择你的天赋，影响你的人生起点
        </p>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
          {tp.map((t, i) => {
            const id = t.id || t.name;
            const sel = !!selT.find(x => (x.id || x.name) === id);
            const rc = t.rarity === "SSR" ? "#ffd700" : t.rarity === "SR" ? "#c084fc" : t.rarity === "R" ? "#88ccff" : "#aaa";
            return (
              <div key={i} onClick={() => onToggle(t)}
                style={{ padding: 12, borderRadius: 10,
                  background: sel ? "rgba(102,126,234,0.2)" : "rgba(255,255,255,0.04)",
                  border: "1px solid " + (sel ? "#667eea" : "rgba(255,255,255,0.06)"),
                  cursor: "pointer", transition: "all 0.2s" }}>
                <div style={{ fontSize: 24 }}>{t.icon || "✨"}</div>
                <div style={{ fontSize: 14, fontWeight: "bold", color: rc, marginTop: 4 }}>{t.name}</div>
                <div style={{ fontSize: 11, color: "#aaa", marginTop: 4, lineHeight: 1.4 }}>{t.desc || ""}</div>
                <div style={{ display: "flex", gap: 6, marginTop: 6 }}>
                  <span style={{ fontSize: 10, color: rc, padding: "2px 8px", borderRadius: 4, border: "1px solid " + rc }}>
                    {t.rarity || ""}
                  </span>
                  {sel ? <span style={{ fontSize: 10, color: "#4caf50", padding: "2px 8px", borderRadius: 4, border: "1px solid #4caf50" }}>
                    已选择</span> : null}
                </div>
              </div>
            );
          })}
        </div>
        <div style={{ display: "flex", gap: 10, marginTop: 16, justifyContent: "center" }}>
          <button style={S.sbtn} onClick={onRedraw}>重新抽取</button>
          <button style={{ ...S.btn, minWidth: 160 }} onClick={onConfirm}>
            {selT.length > 0 ? "确定选择 (" + selT.length + "/" + maxSelect + ")" : "确定选择"}
          </button>
          <button style={{ ...S.sbtn, color: "#e74c3c", borderColor: "#e74c3c" }}
            onClick={onBack}>返回</button>
        </div>
      </div>
    </div>
  );
}
