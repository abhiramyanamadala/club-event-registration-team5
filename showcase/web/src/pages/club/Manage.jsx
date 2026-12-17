import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, fmtDate, fmtStamp, fmtTime, money, rupees } from "../../api.js";
import { Badge, ErrorBox, Loading, Modal, SeatBar, Stat, useApi, useToast } from "../../ui.jsx";

const TONE = { registered: "green", attended: "accent", cancelled: "default", removed: "red" };

function AddPerson({ ev, onDone, onClose }) {
  const toast = useToast();
  const [q, setQ] = useState("");
  const [hits, setHits] = useState([]);
  const [pick, setPick] = useState(null);
  const [charge, setCharge] = useState(false);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (q.length < 2 || pick) return setHits([]);
    const t = setTimeout(() => api.get(`/club/students?q=${encodeURIComponent(q)}`).then((r) => setHits(r.students)), 200);
    return () => clearTimeout(t);
  }, [q, pick]);
  const add = async () => {
    setBusy(true);
    try {
      const r = await api.post(`/club/events/${ev.event_id}/participants`, { login: pick?.login || q, charge });
      toast(`${pick?.name || q} added to ${ev.title}`);
      onDone(r);
    } catch (e) {
      toast(e.message, "err");
    } finally {
      setBusy(false);
    }
  };
  return (
    <Modal title="Add a participant" onClose={onClose}>
      <label className="form">
        Search by name or registration number
        <input className="input" autoFocus value={pick ? `${pick.name} (${pick.login})` : q} onChange={(e) => { setPick(null); setQ(e.target.value); }} placeholder="e.g. Ananya or 24BIT" />
      </label>
      {hits.length > 0 && (
        <div className="hits">
          {hits.map((s) => (
            <button key={s.user_id} className="demo-row" onClick={() => setPick(s)}>
              <b>{s.name}</b><span className="mono small muted">{s.login}</span><span className="small muted">{s.programme}</span>
            </button>
          ))}
        </div>
      )}
      {ev.price > 0 && (
        <div className="seg seg-wide">
          <button className={!charge ? "on" : ""} onClick={() => setCharge(false)}>Complimentary</button>
          <button className={charge ? "on" : ""} onClick={() => setCharge(true)}>Charge {rupees(ev.price)} from wallet</button>
        </div>
      )}
      <button className="btn btn-primary btn-block" disabled={busy || (!pick && q.length < 4)} onClick={add}>{busy ? "Adding…" : "Add to list"}</button>
    </Modal>
  );
}

function Reschedule({ ev, onDone, onClose }) {
  const toast = useToast();
  const [f, setF] = useState({ event_date: ev.event_date, start_time: ev.start_time, end_time: ev.end_time, venue: ev.venue });
  const [busy, setBusy] = useState(false);
  const save = async () => {
    setBusy(true);
    try {
      const r = await api.put(`/club/events/${ev.event_id}`, f);
      toast(r.notified ? `Moved. ${ev.taken} people were notified.` : "No changes.");
      onDone();
    } catch (e) {
      toast(e.message, "err");
    } finally {
      setBusy(false);
    }
  };
  const bind = (k) => ({ value: f[k], onChange: (e) => setF({ ...f, [k]: e.target.value }) });
  return (
    <Modal title="Change time or venue" onClose={onClose}>
      <div className="form">
        <label>Date<input className="input" type="date" {...bind("event_date")} /></label>
        <div className="form-row">
          <label>Starts<input className="input" type="time" {...bind("start_time")} /></label>
          <label>Ends<input className="input" type="time" {...bind("end_time")} /></label>
        </div>
        <label>Venue<input className="input" {...bind("venue")} /></label>
        <p className="muted small">Everyone registered gets a notification with the new details.</p>
        <button className="btn btn-primary btn-block" disabled={busy} onClick={save}>{busy ? "Saving…" : "Save and notify"}</button>
      </div>
    </Modal>
  );
}

export default function Manage() {
  const { id } = useParams();
  const toast = useToast();
  const { data, error, loading, setData, reload } = useApi(() => api.get(`/club/events/${id}/participants`), [id]);
  const [modal, setModal] = useState(null);
  const [q, setQ] = useState("");
  const [status, setStatus] = useState("active");
  const people = useMemo(() => {
    if (!data) return [];
    return data.participants.filter((p) =>
      (status === "all" || (status === "active" ? ["registered", "attended"].includes(p.status) : p.status === status)) &&
      (!q || (p.name + p.login).toLowerCase().includes(q.toLowerCase())));
  }, [data, q, status]);
  if (loading && !data) return <Loading />;
  if (error) return <div className="container section"><ErrorBox error={error} /></div>;
  const ev = data.event;
  const live = ev.status === "scheduled";
  const counts = data.participants.reduce((m, p) => ({ ...m, [p.status]: (m[p.status] || 0) + 1 }), {});

  const call = async (fn, msg) => {
    try {
      const r = await fn();
      setData(r);
      if (msg) toast(msg);
    } catch (e) {
      toast(e.message, "err");
    }
  };
  const exportCsv = () => {
    const lines = [["Name", "Reg no", "Programme", "Status", "Paid", "Registered at", "Ticket"],
      ...people.map((p) => [p.name, p.login, p.programme, p.status, p.amount_paid, p.registered_at, p.ticket_code])];
    const blob = new Blob([lines.map((l) => l.map((x) => `"${String(x ?? "").replace(/"/g, '""')}"`).join(",")).join("\n")], { type: "text/csv" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `${ev.title.replace(/\W+/g, "_")}_participants.csv`;
    a.click();
  };

  return (
    <div className="container section">
      <Link to="/club/events" className="link-btn">← All events</Link>
      <div className="dash-head">
        <div>
          <div className="row gap-s"><Badge>{ev.category}</Badge>{!live && <Badge tone="red">Cancelled</Badge>}{ev.is_past && <Badge>Finished</Badge>}</div>
          <h1>{ev.title}</h1>
          <p className="muted">{fmtDate(ev.event_date, { weekday: "long", day: "numeric", month: "long" })} · {fmtTime(ev.start_time)}–{fmtTime(ev.end_time)} · {ev.venue} · {rupees(ev.price)}</p>
        </div>
        {live && !ev.is_past && (
          <div className="row gap-s wrap">
            <button className="btn btn-ghost" onClick={() => setModal("move")}>🕒 Change time</button>
            <Link to={`/club/events/${id}/edit`} className="btn btn-ghost">✎ Edit</Link>
            <button className="btn btn-danger-ghost" onClick={() => setModal("cancel")}>Cancel event</button>
          </div>
        )}
      </div>

      <div className="stats-row">
        <Stat label="Revenue" value={money(ev.revenue)} accent />
        <Stat label="Registered" value={(counts.registered || 0) + (counts.attended || 0)} hint={<SeatBar taken={ev.taken} capacity={ev.capacity} />} />
        <Stat label="Checked in" value={counts.attended || 0} />
        <Stat label="Cancelled / removed" value={(counts.cancelled || 0) + (counts.removed || 0)} />
      </div>

      <div className="filters">
        <input className="input search" placeholder="Search people…" value={q} onChange={(e) => setQ(e.target.value)} />
        <div className="seg">
          {[["active", "Active"], ["attended", "Checked in"], ["cancelled", "Cancelled"], ["removed", "Removed"], ["all", "All"]].map(([k, l]) => (
            <button key={k} className={status === k ? "on" : ""} onClick={() => setStatus(k)}>{l}</button>
          ))}
        </div>
        <button className="btn btn-ghost" onClick={exportCsv}>⇩ CSV</button>
        {live && <button className="btn btn-primary" onClick={() => setModal("add")}>＋ Add person</button>}
      </div>

      <div className="table-wrap">
        <table className="table">
          <thead>
            <tr><th>Participant</th><th>Programme</th><th>Status</th><th>Paid</th><th>Joined</th><th>Result</th><th className="right">Actions</th></tr>
          </thead>
          <tbody>
            {people.map((p) => (
              <tr key={p.registration_id}>
                <td><b>{p.name}</b><div className="mono small muted">{p.login}</div></td>
                <td className="small">{p.programme}<div className="muted">Year {p.year} · {p.hostel}</div></td>
                <td><Badge tone={TONE[p.status]}>{p.status === "attended" ? "Checked in" : p.status}</Badge>{p.added_by_club ? <div className="small muted">added by club</div> : null}</td>
                <td>{money(p.amount_paid)}</td>
                <td className="small muted">{fmtStamp(p.registered_at)}</td>
                <td>
                  {p.status === "attended" ? (
                    <select className="input input-sm" value={p.rank || ""} onChange={(e) => e.target.value && call(() => api.post(`/club/events/${id}/participants/${p.registration_id}/award`, { rank: e.target.value }), `${p.name}: ${e.target.value}`)}>
                      <option value="">—</option>
                      {data.ranks.map((r) => <option key={r}>{r}</option>)}
                    </select>
                  ) : <span className="muted">—</span>}
                </td>
                <td className="right nowrap">
                  {["registered", "attended"].includes(p.status) && live && (
                    <button className="btn btn-ghost btn-sm" onClick={() => call(() => api.post(`/club/events/${id}/participants/${p.registration_id}/attendance`, { present: p.status !== "attended" }))}>
                      {p.status === "attended" ? "Undo check-in" : "Check in"}
                    </button>
                  )}{" "}
                  {p.status === "registered" && live && (
                    <button className="btn btn-danger-ghost btn-sm" onClick={() => setModal({ remove: p })}>Remove</button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {people.length === 0 && <p className="muted pad">Nobody matches.</p>}
      </div>

      {modal === "add" && <AddPerson ev={ev} onClose={() => setModal(null)} onDone={(r) => { setData(r); setModal(null); }} />}
      {modal === "move" && <Reschedule ev={ev} onClose={() => setModal(null)} onDone={() => { reload(); setModal(null); }} />}
      {modal === "cancel" && (
        <Modal title="Cancel this event?" onClose={() => setModal(null)}>
          <p>All {ev.taken} registered people will be notified and refunded in full ({money(ev.revenue)}). This can't be undone.</p>
          <button className="btn btn-danger btn-block" onClick={async () => {
            try {
              const r = await api.post(`/club/events/${id}/cancel`);
              toast(`Event cancelled. ${money(r.refunded)} refunded.`);
              setModal(null);
              reload();
            } catch (e) { toast(e.message, "err"); }
          }}>Yes, cancel and refund everyone</button>
        </Modal>
      )}
      {modal?.remove && (
        <Modal title={`Remove ${modal.remove.name}?`} onClose={() => setModal(null)}>
          <p>They'll get a notification and lose their seat.</p>
          <div className="row gap-s">
            {modal.remove.amount_paid > 0 && (
              <button className="btn btn-danger grow" onClick={() => { call(() => api.del(`/club/events/${id}/participants/${modal.remove.registration_id}`, { refund: true }), `Removed and refunded ${money(modal.remove.amount_paid)}`); setModal(null); }}>
                Remove and refund {money(modal.remove.amount_paid)}
              </button>
            )}
            <button className="btn btn-danger-ghost grow" onClick={() => { call(() => api.del(`/club/events/${id}/participants/${modal.remove.registration_id}`, { refund: false }), "Removed"); setModal(null); }}>
              Remove{modal.remove.amount_paid > 0 ? " without refund" : ""}
            </button>
          </div>
        </Modal>
      )}
    </div>
  );
}
