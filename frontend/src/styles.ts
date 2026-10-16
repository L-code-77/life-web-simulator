import React from "react";
// Shared styles and constants
export const S: Record<string, React.CSSProperties> = {
  page: { minHeight: "100vh", background: "linear-gradient(135deg,#0f0c29,#302b63,#24243e)", color: "#e0e0e0", fontFamily: "'Segoe UI',sans-serif" },
  card: { background: "rgba(255,255,255,0.05)", borderRadius: 16, border: "1px solid rgba(255,255,255,0.08)", padding: 24 },
  inp: { width: "100%", padding: "10px 14px", background: "rgba(255,255,255,0.06)", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 10, color: "#fff", fontSize: 14, outline: "none", boxSizing: "border-box" },
  btn: { padding: "10px 24px", borderRadius: 10, border: "none", background: "linear-gradient(135deg,#667eea,#764ba2)", color: "#fff", fontSize: 14, fontWeight: "bold", cursor: "pointer" },
  sbtn: { padding: "6px 16px", borderRadius: 8, border: "1px solid rgba(255,255,255,0.2)", background: "transparent", color: "#ccc", fontSize: 12, cursor: "pointer" },
};

export const DERIVED_ATTRS = ["学术能力","战斗力","商业嗅觉","社交影响力","创造力","抗压阈值"];
export const ALL_ATTRS = ["体力","智力","魅力","财富","快乐","健康","道德","意志力","学识","职业声望","人脉","运气"];

export const DICON: Record<string,string> = {学术能力:"🎓", 战斗力:"⚔️", 商业嗅觉:"💰", 社交影响力:"🤝", 创造力:"🎨", 抗压阈值:"🛡️"};
export const DCOL: Record<string,string> = {学术能力:"#1abc9c", 战斗力:"#e74c3c", 商业嗅觉:"#f39c12", 社交影响力:"#00bcd4", 创造力:"#e91e63", 抗压阈值:"#9b59b6"};
export const AICON: Record<string,string> = { 体力:"❤️",智力:"🧠",魅力:"💃",财富:"💰",快乐:"😊",健康:"🏥",道德:"🎭",意志力:"🎯",学识:"🎓",职业声望:"👔",人脉:"🤝",运气:"🍀" };
export const ACOL: Record<string,string> = { 体力:"#e74c3c",智力:"#3498db",魅力:"#e91e63",财富:"#f39c12",快乐:"#f1c40f",健康:"#2ecc71",道德:"#9b59b6",意志力:"#e67e22",学识:"#1abc9c",职业声望:"#d35400",人脉:"#00bcd4",运气:"#ff9800" };
export const SYSTEM_NAMES: Record<string,string> = {cultivation:"修仙·超脱",vampire:"血族觉醒",beast:"兽化变体",mech:"机械飞升",spirit:"通灵·冥界",art:"艺术通神",magic:"魔法奥秘",psychic:"异能觉醒",faith:"信仰·神性"};
export const SYSTEM_ICONS: Record<string,string> = {cultivation:"🔮",vampire:"🧛",beast:"🐾",mech:"⚙",spirit:"👻",art:"🎨",magic:"✨",psychic:"🧠",faith:"✝"};
export const ATTR_CAPS: Record<string,number> = {体力:200,智力:150,魅力:150,财富:1000,快乐:100,健康:100,道德:100,意志力:200,运气:80,人脉:150,学识:200,职业声望:200};
export const DERIVED_CAPS: Record<string,number> = {学术能力:150,战斗力:150,商业嗅觉:150,社交影响力:150,创造力:150,抗压阈值:150};
