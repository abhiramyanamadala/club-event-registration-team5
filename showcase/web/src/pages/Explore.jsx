import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api, fmtDate, fmtTime, rupees } from "../api.js";
import { Badge, CAT_ICON, Empty, ErrorBox, EventCard, Loading, useApi } from "../ui.jsx";

const PRICES = [["", "Any price"], ["free", "Free"], ["under200", "Under ₹200"], ["200to400", "₹200–₹400"], ["400plus", "₹400+"]];

export default function Explore() {
  const [params, setParams] = useSearchParams();
  const [view, setView] = useState("grid");
  const qs = params.toString();
  const events = useApi(() => api.get("/events?" + qs), [qs]);
  const meta = useApi(() => Promise.all([api.get("/stats"), api.get("/clubs")]), []);
  const set = (k, v) => {
    const p = new URLSearchParams(params);
    v ? p.set(k, v) : p.delete(k);
    setParams(p, { replace: true });
  };
  const [stats, clubs] = meta.data || [null, null];
  const byDay = useMemo(() => {
    const groups = {};
    (events.data?.events || []).forEach((e) => (groups[e.event_date] ||= []).push(e));
    return groups;
  }, [events.data]);

  return (
    <div className="container section">
      <div className="section-head">
        <span className="eyebrow">Explore</span>
        <h1>Find your event</h1>
        <p className="muted">Hackathons, gaming, dance, theatre, music and informals across campus.</p>
      </div>

      <div className="filters">
        <input
          className="input search"
          placeholder="Search events or clubs…"
          defaultValue={params.get("q") || ""}
          onChange={(e) => set("q", e.target.value)}
          aria-label="Search"
        />
        <select className="input" value={params.get("club") || ""} onChange={(e) => set("club", e.target.value)} aria-label="Club">
          <option value="">All clubs</option>
          {clubs?.clubs.map((c) => <option key={c.slug} value={c.slug}>{c.name}</option>)}
        </select>
        <select className="input" value={params.get("price") || ""} onChange={(e) => set("price", e.target.value)} aria-label="Price">
          {PRICES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
        </select>
        <select className="input" value={params.get("sort") || ""} onChange={(e) => set("sort", e.target.value)} aria-label="Sort">
          <option value="">Soonest first</option>
          <option value="popular">Most popular</option>
          <option value="price">Lowest price</option>
        </select>
        <div className="seg">
          <button className={view === "grid" ? "on" : ""} onClick={() => setView("grid")}>Cards</button>
          <button className={view === "table" ? "on" : ""} onClick={() => setView("table")}>Table</button>
        </div>
      </div>
      <div className="chips">
        <button className={`chip ${!params.get("category") ? "on" : ""}`} onClick={() => set("category", "")}>All</button>
        {stats?.categories.map((c) => (
          <button key={c} className={`chip ${params.get("category") === c ? "on" : ""}`} onClick={() => set("category", c)}>
            {CAT_ICON[c]} {c}
          </button>
        ))}
      </div>

      {events.loading && !events.data ? (
        <Loading />
      ) : events.error ? (
        <ErrorBox error={events.error} />
      ) : events.data.events.length === 0 ? (
        <Empty icon="🔍" title="No events match">Try clearing a filter.</Empty>
      ) : view === "grid" ? (
        Object.entries(byDay).map(([day, evs]) => (
          <div key={day} className="day-group">
            <h3 className="day-head">
              {fmtDate(day, { weekday: "long", day: "numeric", month: "long" })} <span className="muted small">{evs.length} events</span>
            </h3>
            <div className="card-grid">{evs.map((ev) => <EventCard key={ev.event_id} ev={ev} />)}</div>
          </div>
        ))
      ) : (
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr><th>Event</th><th>Club</th><th>Category</th><th>When</th><th>Venue</th><th>Team</th><th>Seats</th><th>Price</th></tr>
            </thead>
            <tbody>
              {events.data.events.map((e) => (
                <tr key={e.event_id}>
                  <td><Link to={`/events/${e.event_id}`}><b>{e.title}</b></Link></td>
                  <td>{e.club_name}</td>
                  <td><Badge>{e.category}</Badge></td>
                  <td>{fmtDate(e.event_date)} · {fmtTime(e.start_time)}</td>
                  <td>{e.venue}</td>
                  <td>{e.team_size}</td>
                  <td>{e.seats_left}/{e.capacity}</td>
                  <td>{rupees(e.price)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
