import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fmtDate, fmtTime, rupees } from "./api.js";

/* ---------- toasts ---------- */
const ToastCtx = createContext(() => {});
export function ToastProvider({ children }) {
  const [items, setItems] = useState([]);
  const push = useCallback((text, kind = "ok") => {
    const id = Math.random();
    setItems((xs) => [...xs, { id, text, kind }]);
    setTimeout(() => setItems((xs) => xs.filter((x) => x.id !== id)), 4200);
  }, []);
  return (
    <ToastCtx.Provider value={push}>
      {children}
      <div className="toasts" role="status" aria-live="polite">
        {items.map((t) => (
          <div key={t.id} className={`toast toast-${t.kind}`}>
            <span className="toast-dot" />
            {t.text}
          </div>
        ))}
      </div>
    </ToastCtx.Provider>
  );
}
export const useToast = () => useContext(ToastCtx);

/* ---------- data hook ---------- */
export function useApi(fn, deps = []) {
  const [state, setState] = useState({ data: null, error: null, loading: true });
  const load = useCallback(() => {
    setState((s) => ({ ...s, loading: true }));
    return fn()
      .then((data) => setState({ data, error: null, loading: false }))
      .catch((error) => setState({ data: null, error, loading: false }));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
  useEffect(() => {
    load();
  }, [load]);
  return { ...state, reload: load, setData: (data) => setState((s) => ({ ...s, data })) };
}

export function Loading() {
  return (
    <div className="page-loading">
      <span className="spinner" />
    </div>
  );
}
export function ErrorBox({ error }) {
  return <div className="error-box">{error?.message || "Something went wrong."}</div>;
}

/* ---------- bits ---------- */
export const CAT_ICON = {
  Gaming: "🎮", Dance: "💃", Theatre: "🎭", Adventure: "🧗", Arts: "🎨",
  Informal: "🕵️", Literary: "📜", Music: "🎵", Tech: "💻", Sports: "⚽",
};

export function Badge({ children, tone = "default" }) {
  return <span className={`badge badge-${tone}`}>{children}</span>;
}

export function ClubMark({ name, color, size = 36 }) {
  const initials = name.replace(/&/g, "").split(/\s+/).filter((w) => w[0] && w[0] === w[0].toUpperCase()).slice(0, 2).map((w) => w[0]).join("");
  return (
    <span className="club-mark" style={{ "--c": color, width: size, height: size, fontSize: size * 0.38 }} aria-hidden>
      {initials}
    </span>
  );
}

export function Stat({ label, value, hint, accent }) {
  return (
    <div className={`stat ${accent ? "stat-accent" : ""}`}>
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
      {hint && <div className="stat-hint">{hint}</div>}
    </div>
  );
}

export function SeatBar({ taken, capacity }) {
  const pct = Math.min(100, Math.round((100 * taken) / capacity));
  return (
    <div className="seatbar" title={`${taken} of ${capacity} seats taken`}>
      <div className="seatbar-fill" style={{ width: pct + "%" }} data-hot={pct > 80 || undefined} />
    </div>
  );
}

export function EventCard({ ev, extra }) {
  const left = ev.seats_left;
  return (
    <Link to={`/events/${ev.event_id}`} className="event-card" style={{ "--c": ev.club_color }}>
      <div className="event-card-art">
        <span className="event-card-icon">{CAT_ICON[ev.category]}</span>
        <div className="event-card-date">
          <b>{new Date(ev.event_date + "T00:00:00").getDate()}</b>
          <span>{fmtDate(ev.event_date, { month: "short" })}</span>
        </div>
        {ev.featured ? <span className="event-card-flag">Featured</span> : null}
      </div>
      <div className="event-card-body">
        <div className="event-card-meta">
          <Badge>{ev.category}</Badge>
          <span className="muted small">{ev.club_name}</span>
        </div>
        <h3>{ev.title}</h3>
        <p className="muted small clamp2">{ev.tagline}</p>
        <div className="event-card-foot">
          <span className="small">{fmtTime(ev.start_time)} · {ev.venue}</span>
          <span className="price">{rupees(ev.price)}</span>
        </div>
        <SeatBar taken={ev.taken} capacity={ev.capacity} />
        <div className="event-card-foot small muted">
          <span>{ev.status === "cancelled" ? "Cancelled" : left === 0 ? "Sold out" : left < 15 ? `Only ${left} seats left` : `${left} seats left`}</span>
          {ev.my_status === "registered" && <Badge tone="green">You're in</Badge>}
          {extra}
        </div>
      </div>
    </Link>
  );
}

/* Deterministic QR-style pattern for a ticket code (decorative, not a real QR). */
export function TicketCode({ code, size = 120 }) {
  let h = 0;
  for (const ch of code) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  const n = 17;
  const cells = [];
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const finder = (x < 5 && y < 5) || (x > n - 6 && y < 5) || (x < 5 && y > n - 6);
      if (finder) continue;
      h = (h * 1103515245 + 12345) >>> 0;
      if ((h >>> 16) & 1) cells.push(<rect key={`${x}-${y}`} x={x} y={y} width="1" height="1" />);
    }
  const finder = (x, y) => (
    <g key={`f${x}${y}`}>
      <rect x={x} y={y} width="5" height="5" fill="currentColor" />
      <rect x={x + 1} y={y + 1} width="3" height="3" fill="#fff" />
      <rect x={x + 2} y={y + 2} width="1" height="1" fill="currentColor" />
    </g>
  );
  return (
    <svg viewBox={`-1 -1 ${n + 2} ${n + 2}`} width={size} height={size} className="ticket-code" role="img" aria-label={`Ticket ${code}`}>
      <rect x="-1" y="-1" width={n + 2} height={n + 2} fill="#fff" rx="1" />
      <g fill="currentColor">{cells}</g>
      {finder(0, 0)}
      {finder(n - 5, 0)}
      {finder(0, n - 5)}
    </svg>
  );
}

export function BarChart({ data, height = 180, color = "var(--accent)", format = (v) => v }) {
  const max = Math.max(1, ...data.map((d) => d.value));
  return (
    <div className="barchart" style={{ height }}>
      {data.map((d) => (
        <div className="bar-col" key={d.label} title={`${d.label}: ${format(d.value)}`}>
          <span className="bar-val">{format(d.value)}</span>
          <div className="bar" style={{ height: `${(100 * d.value) / max}%`, background: d.color || color }} />
          <span className="bar-label">{d.label}</span>
        </div>
      ))}
    </div>
  );
}

export function Modal({ title, onClose, children }) {
  useEffect(() => {
    const k = (e) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", k);
    return () => window.removeEventListener("keydown", k);
  }, [onClose]);
  return (
    <div className="modal-back" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div className="modal" role="dialog" aria-modal="true" aria-label={title}>
        <div className="modal-head">
          <h3>{title}</h3>
          <button className="icon-btn" onClick={onClose} aria-label="Close">✕</button>
        </div>
        {children}
      </div>
    </div>
  );
}

export function Empty({ icon = "✨", title, children }) {
  return (
    <div className="empty">
      <div className="empty-icon">{icon}</div>
      <h4>{title}</h4>
      {children && <p className="muted">{children}</p>}
    </div>
  );
}

export function ClaudeMark({ size = 16 }) {
  // Simple starburst glyph used for the "Built with Claude" credit.
  const rays = Array.from({ length: 12 }, (_, i) => {
    const a = (i * Math.PI) / 6;
    return <line key={i} x1={12 + Math.cos(a) * 3} y1={12 + Math.sin(a) * 3} x2={12 + Math.cos(a) * (i % 2 ? 8 : 11)} y2={12 + Math.sin(a) * (i % 2 ? 8 : 11)} />;
  });
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" aria-hidden>
      {rays}
    </svg>
  );
}
