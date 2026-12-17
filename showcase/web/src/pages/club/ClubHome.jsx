import { Link } from "react-router-dom";
import { api, fmtDate, fmtStamp, money } from "../../api.js";
import { BarChart, ClubMark, ErrorBox, Loading, SeatBar, Stat, useApi } from "../../ui.jsx";

export default function ClubHome() {
  const { data, error, loading } = useApi(() => api.get("/club/dashboard"), []);
  if (loading) return <Loading />;
  if (error) return <ErrorBox error={error} />;
  const { club, stats, events, monthly, leaderboard, recent } = data;
  const upcoming = events.filter((e) => !e.is_past && e.status === "scheduled");
  const months = monthly.slice(-8).map((m) => ({
    label: new Date(m.month + "-01").toLocaleDateString("en-IN", { month: "short" }),
    value: m.revenue,
  }));
  return (
    <div className="container section dash">
      <div className="dash-head">
        <div className="row gap-m">
          <ClubMark name={club.name} color={club.color} size={56} />
          <div>
            <span className="eyebrow">{club.category} · since {club.founded} · {club.members} members</span>
            <h1>{club.name}</h1>
          </div>
        </div>
        <Link to="/club/events/new" className="btn btn-primary">＋ New event</Link>
      </div>

      <div className="stats-row">
        <Stat label="Total revenue" value={money(stats.revenue)} hint={`#${stats.rank} of ${leaderboard.length} clubs`} accent />
        <Stat label="Registrations" value={stats.registrations.toLocaleString("en-IN")} hint="across all events" />
        <Stat label="Upcoming events" value={stats.upcoming} hint={`${stats.events} in total`} />
        <Stat label="Seats filled" value={stats.fill_rate + "%"} hint="for upcoming events" />
      </div>

      <div className="dash-grid">
        <div>
          <div className="panel">
            <div className="row-between"><h3>Revenue by month</h3><Link to="/club/revenue" className="small">Details →</Link></div>
            {months.length ? <BarChart data={months} format={(v) => money(v)} color={club.color} /> : <p className="muted">No paid events yet.</p>}
          </div>
          <div className="row-between block-title">
            <h3>Upcoming events</h3>
            <Link to="/club/events" className="small">Manage all →</Link>
          </div>
          <div className="list">
            {upcoming.map((e) => (
              <Link key={e.event_id} to={`/club/events/${e.event_id}`} className="list-row">
                <span className="grow">
                  <b>{e.title}</b>
                  <small className="muted">{fmtDate(e.event_date)} · {e.start_time} · {e.venue}</small>
                </span>
                <span className="w-160">
                  <small className="muted">{e.taken}/{e.capacity} seats</small>
                  <SeatBar taken={e.taken} capacity={e.capacity} />
                </span>
                <b className="w-90 right">{money(e.revenue)}</b>
              </Link>
            ))}
            {upcoming.length === 0 && <p className="muted">No upcoming events. <Link to="/club/events/new">Create one</Link>.</p>}
          </div>
        </div>
        <aside className="dash-side">
          <div className="panel">
            <h3>Latest sign-ups</h3>
            {recent.map((r, i) => (
              <div key={i} className="note">
                <span>{r.status === "cancelled" ? "↩" : r.status === "removed" ? "➖" : "🎟️"}</span>
                <div>
                  <p><b>{r.name}</b> {r.status === "cancelled" ? "cancelled" : r.status === "removed" ? "was removed from" : "joined"} {r.title}</p>
                  <small className="muted">{fmtStamp(r.registered_at)}</small>
                </div>
              </div>
            ))}
          </div>
          <div className="panel">
            <h3>Club leaderboard</h3>
            {leaderboard.slice(0, 6).map((c, i) => (
              <div key={c.club_id} className={`lb-row ${c.club_id === club.club_id ? "me" : ""}`}>
                <span className="lb-rank">{i + 1}</span>
                <ClubMark name={c.name} color={c.color} size={26} />
                <span className="grow small">{c.name}</span>
                <b className="small">{money(c.revenue)}</b>
              </div>
            ))}
          </div>
        </aside>
      </div>
    </div>
  );
}
