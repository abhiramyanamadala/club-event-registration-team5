import { useState } from "react";
import { Link } from "react-router-dom";
import { api, fmtDate } from "../../api.js";
import { CAT_ICON, ClubMark, Empty, ErrorBox, Loading, useApi, useToast } from "../../ui.jsx";

const MEDAL = { Winner: "🥇", "Runner-up": "🥈", "Second runner-up": "🥉", "Special mention": "🎖️", Participant: "📜" };

export default function Profile() {
  const { data, error, loading, setData } = useApi(() => api.get("/student/profile"), []);
  const toast = useToast();
  const [editing, setEditing] = useState(null);
  if (loading) return <Loading />;
  if (error) return <ErrorBox error={error} />;
  const { user, achievements, history, attended, clubs, all_interests } = data;
  const maxHist = Math.max(1, ...history.map((h) => h.n));

  const save = async () => {
    try {
      const r = await api.put("/student/profile", { interests: editing });
      setData(r);
      setEditing(null);
      toast("Interests saved. Your picks are updated.");
    } catch (e) {
      toast(e.message, "err");
    }
  };

  return (
    <div className="container section">
      <div className="profile-head">
        <span className="avatar avatar-xl">{user.name.split(" ").map((w) => w[0]).join("")}</span>
        <div>
          <h1>{user.name}</h1>
          <p className="muted"><span className="mono">{user.login}</span> · {user.programme} · Year {user.year} · {user.hostel}</p>
        </div>
      </div>

      <div className="profile-grid">
        <section className="panel">
          <div className="row-between">
            <h3>Interests</h3>
            {editing ? (
              <span className="row gap-s">
                <button className="btn btn-ghost btn-sm" onClick={() => setEditing(null)}>Cancel</button>
                <button className="btn btn-primary btn-sm" onClick={save}>Save</button>
              </span>
            ) : (
              <button className="btn btn-ghost btn-sm" onClick={() => setEditing(user.interests)}>Edit</button>
            )}
          </div>
          <div className="chips">
            {(editing ? all_interests : user.interests).map((i) => {
              const on = editing ? editing.includes(i) : true;
              return (
                <button
                  key={i}
                  className={`chip ${on ? "on" : ""}`}
                  disabled={!editing}
                  onClick={() => setEditing(on ? editing.filter((x) => x !== i) : [...editing, i])}
                >
                  {CAT_ICON[i]} {i}
                </button>
              );
            })}
          </div>
          <h3 className="block-title">What you actually go to</h3>
          {history.length === 0 && <p className="muted small">No history yet.</p>}
          {history.map((h) => (
            <div key={h.category} className="hbar">
              <span>{CAT_ICON[h.category]} {h.category}</span>
              <div><i style={{ width: `${(100 * h.n) / maxHist}%` }} /></div>
              <b>{h.n}</b>
            </div>
          ))}
          {clubs.length > 0 && (
            <>
              <h3 className="block-title">Clubs you show up for</h3>
              <div className="club-strip compact">
                {clubs.map((c) => (
                  <Link key={c.slug} to={`/events?club=${c.slug}`} className="club-chip" style={{ "--c": c.color }}>
                    <ClubMark name={c.name} color={c.color} size={28} />
                    <span><b>{c.name}</b><small>{c.n} attended</small></span>
                  </Link>
                ))}
              </div>
            </>
          )}
        </section>

        <section>
          <h3>Achievements <span className="muted small">{achievements.length}</span></h3>
          {achievements.length === 0 ? (
            <Empty icon="🏆" title="No results yet">Take part in competitions and your wins land here.</Empty>
          ) : (
            <div className="ach-grid">
              {achievements.map((a) => (
                <div key={a.achievement_id} className="ach-card" style={{ "--c": a.club_color || "#ff8a3d" }}>
                  <span className="ach-medal">{MEDAL[a.rank]}</span>
                  <b>{a.rank}</b>
                  <span>{a.title.split(", ").slice(1).join(", ")}</span>
                  <small className="muted">{a.club_name} · {a.event_date && fmtDate(a.event_date, { day: "numeric", month: "short", year: "numeric" })}</small>
                </div>
              ))}
            </div>
          )}
          <h3 className="block-title">Past events <span className="muted small">{attended.length}</span></h3>
          <div className="timeline">
            {attended.map((e) => (
              <Link key={e.event_id} to={`/events/${e.event_id}`} className="tl-item" style={{ "--c": e.club_color }}>
                <span className="tl-dot" />
                <span className="small muted">{fmtDate(e.event_date, { day: "numeric", month: "short", year: "numeric" })}</span>
                <b>{CAT_ICON[e.category]} {e.title}</b>
                <small className="muted">{e.club_name}</small>
              </Link>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
