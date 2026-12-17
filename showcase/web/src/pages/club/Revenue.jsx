import { api, money } from "../../api.js";
import { useAuth } from "../../auth.jsx";
import { BarChart, ClubMark, ErrorBox, Loading, useApi } from "../../ui.jsx";

export default function Revenue() {
  const { user } = useAuth();
  const { data, error, loading } = useApi(() => api.get("/club/dashboard"), []);
  if (loading) return <Loading />;
  if (error) return <ErrorBox error={error} />;
  const { leaderboard, events, club } = data;
  const total = leaderboard.reduce((s, c) => s + c.revenue, 0);
  const mine = events.filter((e) => e.revenue > 0).sort((a, b) => b.revenue - a.revenue);
  return (
    <div className="container section">
      <div className="section-head">
        <span className="eyebrow">Revenue</span>
        <h1>Money in, across campus</h1>
        <p className="muted">Net of refunds. Campus total: <b>{money(total)}</b></p>
      </div>
      <div className="panel">
        <h3>Total revenue by club</h3>
        <BarChart
          height={240}
          data={leaderboard.map((c) => ({ label: c.slug.length <= 3 ? c.slug.toUpperCase() : c.slug[0].toUpperCase() + c.slug.slice(1), value: c.revenue, color: c.club_id === user.club_id ? c.color : "rgba(255,255,255,.18)" }))}
          format={(v) => "₹" + (v >= 1000 ? (v / 1000).toFixed(1) + "k" : v)}
        />
      </div>
      <div className="two-col">
        <div className="panel">
          <h3>Leaderboard</h3>
          {leaderboard.map((c, i) => (
            <div key={c.club_id} className={`lb-row ${c.club_id === user.club_id ? "me" : ""}`}>
              <span className="lb-rank">{i + 1}</span>
              <ClubMark name={c.name} color={c.color} size={28} />
              <span className="grow">{c.name}<small className="muted"> · {c.events} events</small></span>
              <b>{money(c.revenue)}</b>
            </div>
          ))}
        </div>
        <div className="panel">
          <h3>{club.name}: revenue per event</h3>
          {mine.length === 0 && <p className="muted">No paid events yet.</p>}
          {mine.map((e) => (
            <div key={e.event_id} className="hbar">
              <span className="clip">{e.title}</span>
              <div><i style={{ width: `${(100 * e.revenue) / mine[0].revenue}%`, background: club.color }} /></div>
              <b>{money(e.revenue)}</b>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
