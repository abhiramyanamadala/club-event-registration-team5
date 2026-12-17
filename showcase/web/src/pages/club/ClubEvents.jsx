import { useState } from "react";
import { Link } from "react-router-dom";
import { api, fmtDate, fmtTime, money, rupees } from "../../api.js";
import { Badge, Empty, ErrorBox, Loading, SeatBar, useApi } from "../../ui.jsx";

export default function ClubEvents() {
  const { data, error, loading } = useApi(() => api.get("/club/dashboard"), []);
  const [tab, setTab] = useState("upcoming");
  if (loading) return <Loading />;
  if (error) return <ErrorBox error={error} />;
  const groups = {
    upcoming: data.events.filter((e) => !e.is_past && e.status === "scheduled"),
    past: data.events.filter((e) => e.is_past && e.status === "scheduled").reverse(),
    cancelled: data.events.filter((e) => e.status === "cancelled"),
  };
  return (
    <div className="container section">
      <div className="dash-head">
        <div>
          <span className="eyebrow">{data.club.name}</span>
          <h1>Events</h1>
        </div>
        <Link to="/club/events/new" className="btn btn-primary">＋ New event</Link>
      </div>
      <div className="seg">
        {Object.keys(groups).map((k) => (
          <button key={k} className={tab === k ? "on" : ""} onClick={() => setTab(k)}>
            {k[0].toUpperCase() + k.slice(1)} <span className="count">{groups[k].length}</span>
          </button>
        ))}
      </div>
      {groups[tab].length === 0 ? (
        <Empty icon="📅" title={`No ${tab} events`} />
      ) : (
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr><th>Event</th><th>When</th><th>Venue</th><th>Price</th><th>Seats</th><th>Revenue</th><th></th></tr>
            </thead>
            <tbody>
              {groups[tab].map((e) => (
                <tr key={e.event_id}>
                  <td><b>{e.title}</b><div><Badge>{e.category}</Badge></div></td>
                  <td>{fmtDate(e.event_date)}<div className="muted small">{fmtTime(e.start_time)}–{fmtTime(e.end_time)}</div></td>
                  <td>{e.venue}</td>
                  <td>{rupees(e.price)}</td>
                  <td className="w-160">{e.taken}/{e.capacity}<SeatBar taken={e.taken} capacity={e.capacity} /></td>
                  <td><b>{money(e.revenue)}</b></td>
                  <td className="right nowrap">
                    <Link to={`/club/events/${e.event_id}`} className="btn btn-ghost btn-sm">People</Link>{" "}
                    {tab === "upcoming" && <Link to={`/club/events/${e.event_id}/edit`} className="btn btn-ghost btn-sm">Edit</Link>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
