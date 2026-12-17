import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../../api.js";
import { CAT_ICON, Loading, useToast } from "../../ui.jsx";

const CATS = Object.keys(CAT_ICON);
const VENUES = ["Anna Auditorium", "SJT 8th Floor Hall", "TT Gallery 1", "MGB Seminar Hall", "Outdoor Stadium", "Greenos Lawn",
  "Kamaraj Auditorium", "Library Plaza", "SMV Lab 301", "Swimming Pool Arena", "Main Building Quadrangle", "Foodys Courtyard"];
const BLANK = { title: "", category: "Tech", tagline: "", description: "", event_date: "", start_time: "10:00", end_time: "12:00",
  venue: VENUES[0], price: 0, capacity: 100, team_size: "Solo" };

export default function EventEditor() {
  const { id } = useParams();
  const nav = useNavigate();
  const toast = useToast();
  const [form, setForm] = useState(id ? null : BLANK);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (id) api.get(`/events/${id}`).then((r) => setForm(r.event));
  }, [id]);
  if (!form) return <Loading />;
  const f = (k) => ({ value: form[k], onChange: (e) => setForm({ ...form, [k]: e.target.value }) });

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setErr("");
    const payload = Object.fromEntries(Object.keys(BLANK).map((k) => [k, form[k]]));
    try {
      const r = id ? await api.put(`/club/events/${id}`, payload) : await api.post("/club/events", payload);
      toast(id ? (r.notified ? "Saved. Registered students were told about the change." : "Changes saved.") : "Event published!");
      nav(`/club/events/${r.event.event_id}`);
    } catch (ex) {
      setErr(ex.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="container section narrow">
      <span className="eyebrow">{id ? "Edit event" : "New event"}</span>
      <h1>{id ? form.title : "Publish an event"}</h1>
      <form className="form panel" onSubmit={submit}>
        <label>Title<input className="input" required {...f("title")} placeholder="e.g. Robo Sumo" /></label>
        <label>One-line pitch<input className="input" {...f("tagline")} placeholder="Shown on the event card" /></label>
        <label>Description<textarea className="input" rows="5" required {...f("description")} /></label>
        <div className="form-row">
          <label>Category
            <select className="input" {...f("category")}>{CATS.map((c) => <option key={c}>{c}</option>)}</select>
          </label>
          <label>Team size<input className="input" {...f("team_size")} /></label>
        </div>
        <div className="form-row">
          <label>Date<input className="input" type="date" required {...f("event_date")} /></label>
          <label>Starts<input className="input" type="time" required {...f("start_time")} /></label>
          <label>Ends<input className="input" type="time" required {...f("end_time")} /></label>
        </div>
        <div className="form-row">
          <label>Venue
            <input className="input" list="venues" required {...f("venue")} />
            <datalist id="venues">{VENUES.map((v) => <option key={v} value={v} />)}</datalist>
          </label>
          <label>Price (₹)<input className="input" type="number" min="0" required {...f("price")} /></label>
          <label>Capacity<input className="input" type="number" min="1" required {...f("capacity")} /></label>
        </div>
        {id && <p className="muted small">If you change the date, time or venue, everyone registered gets a notification.</p>}
        {err && <div className="notice notice-err">{err}</div>}
        <div className="row gap-s">
          <button type="button" className="btn btn-ghost" onClick={() => nav(-1)}>Cancel</button>
          <button className="btn btn-primary" disabled={busy}>{busy ? "Saving…" : id ? "Save changes" : "Publish event"}</button>
        </div>
      </form>
    </div>
  );
}
