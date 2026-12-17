import { useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";
import { useAuth } from "../auth.jsx";
import { useToast } from "../ui.jsx";

const DEMO = {
  student: [["23BCE0001", "Yatin Rao · rich demo profile"], ["25BEC1001", "Another student"]],
  club: [["vgl", "VIT Gaming League"], ["coding", "Coding Club"], ["mystery", "Mystery & Puzzles Society"], ["dance", "Dance Club"]],
};

export default function Login() {
  const { role } = useParams();
  const r = role === "club" ? "club" : "student";
  const { login } = useAuth();
  const nav = useNavigate();
  const loc = useLocation();
  const toast = useToast();
  const [id, setId] = useState("");
  const [pw, setPw] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e, loginId = id, pass = pw) => {
    e?.preventDefault();
    setBusy(true);
    setErr("");
    try {
      const u = await login(loginId, pass, r);
      toast(`Welcome, ${u.name.split(" ")[0]}!`);
      nav(loc.state?.from || (r === "club" ? "/club" : "/student"), { replace: true });
    } catch (ex) {
      setErr(ex.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-wrap">
      <div className="auth-card">
        <div className="seg seg-wide">
          <Link to="/login/student" className={r === "student" ? "on" : ""}>🎓 Student</Link>
          <Link to="/login/club" className={r === "club" ? "on" : ""}>🏛️ Club</Link>
        </div>
        <h2>{r === "club" ? "Club sign in" : "Student sign in"}</h2>
        <p className="muted small">{r === "club" ? "Use your club handle." : "Use your registration number."}</p>
        <form onSubmit={submit} className="form">
          <label>
            {r === "club" ? "Club handle" : "Registration number"}
            <input className="input" value={id} onChange={(e) => setId(e.target.value)} placeholder={r === "club" ? "e.g. coding" : "e.g. 23BCE0001"} autoFocus required />
          </label>
          <label>
            Password
            <input className="input" type="password" value={pw} onChange={(e) => setPw(e.target.value)} required />
          </label>
          {err && <div className="notice notice-err">{err}</div>}
          <button className="btn btn-primary btn-block" disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
        </form>
        <div className="demo-box">
          <span className="eyebrow">Demo accounts · password demo1234</span>
          {DEMO[r].map(([l, label]) => (
            <button key={l} className="demo-row" onClick={() => submit(null, l, "demo1234")} disabled={busy}>
              <b className="mono">{l}</b>
              <span className="muted small">{label}</span>
              <span>→</span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
