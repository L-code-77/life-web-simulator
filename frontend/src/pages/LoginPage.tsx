import { S } from "../styles";

interface LoginPageProps {
  msg: string;
  loggedIn: boolean;
  guest: boolean;
  isLogin: boolean;
  user: string;
  pw: string;
  name: string;
  setIsLogin: (value: boolean) => void;
  setUser: (value: string) => void;
  setPw: (value: string) => void;
  setName: (value: string) => void;
  setGuest: (value: boolean) => void;
  setMsg: (value: string) => void;
  onAuth: () => void;
  onStart: () => void;
  onLogout: () => void;
}

export default function LoginPage({
  msg, loggedIn, guest, isLogin, user, pw, name,
  setIsLogin, setUser, setPw, setName, setGuest, setMsg,
  onAuth, onStart, onLogout,
}: LoginPageProps) {
  return (
    <div style={{ ...S.page, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ ...S.card, width: 400, maxWidth: "90%", textAlign: "center" }}>
        <h1 style={{ margin: "0 0 8px", fontSize: 28,
          background: "linear-gradient(135deg,#667eea,#764ba2)",
          WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>
          人生模拟器
        </h1>
        <p style={{ fontSize: 13, color: "#888", marginBottom: 20 }}>
          从出生到死亡，每一次选择都影响你的命运轨迹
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
                登录
              </button>
              <button onClick={() => setIsLogin(false)}
                style={{ padding: "8px 20px", borderRadius: 8, border: "none",
                  background: !isLogin ? "linear-gradient(135deg,#667eea,#764ba2)" : "transparent",
                  color: !isLogin ? "#fff" : "#888", cursor: "pointer", fontSize: 13, fontWeight: "bold" }}>
                注册
              </button>
            </div>
            <input style={S.inp} placeholder="用户名" value={user}
              onChange={e => setUser(e.target.value)} />
            <div style={{ height: 8 }} />
            <input style={S.inp} type="password" placeholder="密码" value={pw}
              onChange={e => setPw(e.target.value)} />
            <div style={{ height: 16 }} />
            <button style={{ ...S.btn, width: "100%" }} onClick={onAuth}>
              {isLogin ? "登录" : "注册"}
            </button>
            <div style={{ marginTop: 12, fontSize: 12, color: "#666" }}>
              <span style={{ cursor: "pointer", color: "#667eea" }}
                onClick={() => { setGuest(true); setMsg(""); }}>
                游客模式
              </span>
            </div>
          </div>
        )}
        {(loggedIn || guest) && (
          <div>
            <input style={S.inp} placeholder="输入玩家名称" value={name}
              onChange={e => setName(e.target.value)} />
            <div style={{ height: 12 }} />
            <button style={{ ...S.btn, width: "100%" }} onClick={onStart}>
              开始新游戏
            </button>
            {loggedIn && (
              <div style={{ marginTop: 8 }}>
                <button style={S.sbtn} onClick={onLogout}>
                  切换账号
                </button>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
