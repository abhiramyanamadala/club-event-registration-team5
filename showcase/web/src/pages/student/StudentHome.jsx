import { Link } from "react-router-dom";
import { api, fmtDate, fmtStamp, fmtTime, money } from "../../api.js";
import { CAT_ICON, Empty, ErrorBox, EventCard, Loading, Stat, useApi } from "../../ui.jsx";

const NOTE_ICON = { welcome: "👋", achievement: "🏆", rescheduled: "🕒", cancelled: "⛔", removed: "➖", added: "➕", registered: "🎟️" };

function greeting() {
  const h = new Date().getHours();
  return h < 12 ? "Good morning" : h < 17 ? "Good afternoon" : "Good evening";
}

export default function StudentHome() {
  const { data, error, loading } = useApi(() => api.get("/student/dashboard"), []);
  if (loading) return <Loading />;
  if (error) return <ErrorBox error={error} />;
  const { user, stats, upcoming, recommended, achievements, notifications } = data;
  const next = upcoming[0];
  return (
    <div className="container section dash">
      <div className="dash-head">
        <div>
          <span className="eyebrow">{user.programme} · Year {user.year} · {user.hostel}</span>
          <h1>{greeting()}, {user.name.split(" ")[0]} 👋</h1>
        </div>
        <Link to="/events" className="btn btn-primary">Find events</Link>
      </div>

      <div className="stats-row">
        <Stat label="Wallet" value={money(stats.wallet)} hint={<Link to="/student/wallet">Top up →</Link>} accent />
        <Stat label="Upcoming" value={stats.upcoming} hint="events booked" />
        <Stat label="Attended" value={stats.attended} hint="events so far" />
        <Stat label="Achievements" value={stats.achievements} hint={<Link to="/student/profile">View all →</Link>} />
      </div>

      <div className="dash-grid">
        <div>
          {next ? (
            <Link to={`/events/${next.event_id}`} className="next-up" style={{ "--c": next.club_color }}>
              <span className="eyebrow">Next up</span>
              <h2>{CAT_ICON[next.category]} {next.title}</h2>
              <p>{fmtDate(next.event_date, { weekday: "long", day: "numeric", month: "long" })} · {fmtTime(next.start_time)} · {next.venue}</p>
              <span className="btn btn-sm btn-light">View ticket →</span>
            </Link>
          ) : (
            <Empty icon="🎟️" title="Nothing booked yet">Pick something from the recommendations below.</Empty>
          )}

          {upcoming.length > 1 && (
            <>
              <h3 className="block-title">Also booked</h3>
              <div className="list">
                {upcoming.slice(1).map((e) => (
                  <Link key={e.event_id} to={`/events/${e.event_id}`} className="list-row">
                    <span className="list-icon" style={{ "--c": e.club_color }}>{CAT_ICON[e.category]}</span>
                    <span className="grow"><b>{e.title}</b><small className="muted">{e.club_name}</small></span>
                    <span className="small">{fmtDate(e.event_date)} · {fmtTime(e.start_time)}</span>
                  </Link>
                ))}
              </div>
            </>
          )}

          <div className="row-between block-title">
            <h3>Picked for you</h3>
            <Link to="/student/profile" className="small">Edit interests</Link>
          </div>
          <div className="card-grid card-grid-2">
            {recommended.map((e) => (
              <EventCard key={e.event_id} ev={e} extra={<span className="reason">{e.reason}</span>} />
            ))}
          </div>
        </div>

        <aside className="dash-side">
          <div className="panel">
            <h3>Notifications</h3>
            {notifications.length === 0 && <p className="muted small">All quiet.</p>}
            {notifications.map((n) => (
              <div key={n.notification_id} className="note">
                <span>{NOTE_ICON[n.kind] || "🔔"}</span>
                <div>
                  <p>{n.message}</p>
                  <small className="muted">{fmtStamp(n.created_at)}</small>
                </div>
              </div>
            ))}
          </div>
          <div className="panel">
            <div className="row-between"><h3>Recent wins</h3><Link to="/student/profile" className="small">All →</Link></div>
            {achievements.length === 0 && <p className="muted small">Your results will show up here.</p>}
            {achievements.map((a) => (
              <div key={a.achievement_id} className="mini-ach">
                <span className="medal">{{ Winner: "🥇", "Runner-up": "🥈", "Second runner-up": "🥉", "Special mention": "🎖️" }[a.rank] || "📜"}</span>
                <div><b>{a.rank}</b><small className="muted">{a.title.split(", ").slice(1).join(", ")}</small></div>
              </div>
            ))}
          </div>
          <div className="panel">
            <h3>Your interests</h3>
            <div className="chips">
              {user.interests.map((i) => <span key={i} className="chip on">{CAT_ICON[i]} {i}</span>)}
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}
