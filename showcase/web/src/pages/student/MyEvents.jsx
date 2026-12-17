import { useState } from "react";
import { Link } from "react-router-dom";
import { api, fmtDate, fmtTime, rupees } from "../../api.js";
import { Badge, CAT_ICON, Empty, ErrorBox, Loading, TicketCode, useApi } from "../../ui.jsx";

const TONE = { registered: "green", attended: "accent", cancelled: "default", removed: "red" };
const LABEL = { registered: "Booked", attended: "Attended", cancelled: "Cancelled", removed: "Removed by club" };

export default function MyEvents() {
  const { data, error, loading } = useApi(() => api.get("/student/registrations"), []);
  const [tab, setTab] = useState("upcoming");
  if (loading) return <Loading />;
  if (error) return <ErrorBox error={error} />;
  const regs = data.registrations;
  const groups = {
    upcoming: regs.filter((r) => !r.is_past && r.reg_status === "registered" && r.status === "scheduled").reverse(),
    past: regs.filter((r) => r.is_past && ["attended", "registered"].includes(r.reg_status)),
    other: regs.filter((r) => ["cancelled", "removed"].includes(r.reg_status) || r.status === "cancelled"),
  };
  const list = groups[tab];
  return (
    <div className="container section">
      <div className="section-head">
        <span className="eyebrow">My tickets</span>
        <h1>Your events</h1>
      </div>
      <div className="seg">
        {[["upcoming", "Upcoming"], ["past", "History"], ["other", "Cancelled"]].map(([k, l]) => (
          <button key={k} className={tab === k ? "on" : ""} onClick={() => setTab(k)}>
            {l} <span className="count">{groups[k].length}</span>
          </button>
        ))}
      </div>
      {list.length === 0 ? (
        <Empty icon="🎟️" title="Nothing here yet"><Link to="/events">Browse events</Link></Empty>
      ) : tab === "upcoming" ? (
        <div className="ticket-grid">
          {list.map((e) => (
            <Link key={e.event_id} to={`/events/${e.event_id}`} className="ticket ticket-link" style={{ "--c": e.club_color }}>
              <div className="ticket-top">
                <span className="eyebrow">{CAT_ICON[e.category]} {e.club_name}</span>
                <b>{e.title}</b>
                <span className="small muted">{fmtDate(e.event_date, { weekday: "long", day: "numeric", month: "short" })} · {fmtTime(e.start_time)}</span>
                <span className="small muted">{e.venue}</span>
              </div>
              <div className="ticket-bottom">
                <TicketCode code={e.ticket_code} size={92} />
                <div>
                  <span className="muted small">Ticket ID</span>
                  <b className="mono">{e.ticket_code}</b>
                  <span className="small">{e.added_by_club ? "Added by club" : `Paid ${rupees(e.amount_paid)}`}</span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      ) : (
        <div className="list">
          {list.map((e) => (
            <Link key={e.event_id} to={`/events/${e.event_id}`} className="list-row">
              <span className="list-icon" style={{ "--c": e.club_color }}>{CAT_ICON[e.category]}</span>
              <span className="grow"><b>{e.title}</b><small className="muted">{e.club_name} · {fmtDate(e.event_date, { day: "numeric", month: "short", year: "numeric" })}</small></span>
              <Badge tone={e.status === "cancelled" ? "red" : TONE[e.reg_status]}>{e.status === "cancelled" ? "Event cancelled" : LABEL[e.reg_status]}</Badge>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
