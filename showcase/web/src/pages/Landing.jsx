import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";
import { useAuth } from "../auth.jsx";
import { CAT_ICON, ClaudeMark, ClubMark, EventCard, useApi } from "../ui.jsx";

function useCountdown(target) {
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    const t = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(t);
  }, []);
  const diff = Math.max(0, new Date(target + "T09:00:00+05:30").getTime() - now);
  return {
    days: Math.floor(diff / 864e5),
    hours: Math.floor(diff / 36e5) % 24,
    minutes: Math.floor(diff / 6e4) % 60,
    seconds: Math.floor(diff / 1e3) % 60,
  };
}

function Countdown({ start }) {
  const c = useCountdown(start);
  return (
    <div className="countdown" aria-label="Countdown to Riviera'27">
      {Object.entries(c).map(([k, v]) => (
        <div key={k} className="cd-cell">
          <b>{String(v).padStart(2, "0")}</b>
          <span>{k}</span>
        </div>
      ))}
    </div>
  );
}

export default function Landing() {
  const { user } = useAuth();
  const stats = useApi(() => api.get("/stats"), []);
  const featured = useApi(() => api.get("/events?featured=1&sort=popular"), []);
  const clubs = useApi(() => api.get("/clubs"), []);
  const s = stats.data;
  const home = user?.role === "club" ? "/club" : "/student";

  return (
    <div className="landing">
      <section className="hero">
        <div className="hero-glow" aria-hidden />
        <div className="container hero-inner">
          <div className="hero-copy">
            <span className="eyebrow">Vellore campus · Riviera'27 · 11–14 Feb 2027</span>
            <h1>
              Every fest. Every club.
              <br />
              <span className="grad-text">One pass.</span>
            </h1>
            <p className="lead">
              Find events, pay from your wallet in one tap, carry your ticket on your phone and keep every win on your
              profile. Clubs get a live dashboard for registrations, schedules and revenue.
            </p>
            <div className="hero-cta">
              {user ? (
                <Link to={home} className="btn btn-primary btn-lg">Go to my dashboard →</Link>
              ) : (
                <>
                  <Link to="/events" className="btn btn-primary btn-lg">Explore events</Link>
                  <Link to="/login/student" className="btn btn-ghost btn-lg">Sign in</Link>
                </>
              )}
            </div>
            {s && <Countdown start={s.fest.start} />}
          </div>
          <div className="hero-ticket" aria-hidden>
            <div className="float-ticket t1">
              <span>🎮</span>
              <div><b>VGL x VALORANT</b><small>Thu 11 Feb · SMV Lab 301</small></div>
            </div>
            <div className="float-ticket t2">
              <span>🎵</span>
              <div><b>Glow in the Dark</b><small>Sun 14 Feb · Outdoor Stadium</small></div>
            </div>
            <div className="float-ticket t3">
              <span>🏆</span>
              <div><b>Winner, Autumn Code Sprint</b><small>Added to your profile</small></div>
            </div>
            <div className="float-ticket t4">
              <span>👛</span>
              <div><b>₹1,850</b><small>Wallet balance</small></div>
            </div>
          </div>
        </div>
        {s && (
          <div className="container hero-stats">
            <div><b>{s.events}</b><span>upcoming events</span></div>
            <div><b>{s.clubs}</b><span>clubs</span></div>
            <div><b>{s.students}</b><span>students</span></div>
            <div><b>{s.registrations.toLocaleString("en-IN")}</b><span>registrations</span></div>
          </div>
        )}
      </section>

      <div className="marquee" aria-hidden>
        <div className="marquee-track">
          {[...Object.entries(CAT_ICON), ...Object.entries(CAT_ICON)].map(([c, i], n) => (
            <span key={n}>{i} {c} <em>✦</em></span>
          ))}
        </div>
      </div>

      <section className="container section" id="portals">
        <div className="section-head">
          <span className="eyebrow">Choose your side</span>
          <h2>Two portals, one campus</h2>
        </div>
        <div className="portal-grid">
          <Link to={user?.role === "student" ? "/student" : "/login/student"} className="portal portal-student">
            <div className="portal-emoji">🎓</div>
            <h3>I'm a student</h3>
            <p>Browse every event, register and pay from your wallet, keep tickets handy, track interests and collect achievements.</p>
            <ul>
              <li>Personal picks based on your interests</li>
              <li>Wallet with instant refunds</li>
              <li>Tickets, history and certificates</li>
            </ul>
            <span className="portal-go">Enter student portal →</span>
          </Link>
          <Link to={user?.role === "club" ? "/club" : "/login/club"} className="portal portal-club">
            <div className="portal-emoji">🏛️</div>
            <h3>I run a club</h3>
            <p>Publish events, reschedule in seconds, manage the guest list, check people in, award results and watch revenue roll in.</p>
            <ul>
              <li>Add or remove participants</li>
              <li>Change times and notify everyone</li>
              <li>Revenue per event and across clubs</li>
            </ul>
            <span className="portal-go">Enter club portal →</span>
          </Link>
        </div>
      </section>

      <section className="container section">
        <div className="section-head row-between">
          <div>
            <span className="eyebrow">Don't miss</span>
            <h2>Featured at Riviera'27</h2>
          </div>
          <Link to="/events" className="btn btn-ghost">See all events →</Link>
        </div>
        <div className="card-grid">
          {featured.data?.events.slice(0, 6).map((ev) => <EventCard key={ev.event_id} ev={ev} />)}
        </div>
      </section>

      <section className="container section" id="how">
        <div className="section-head">
          <span className="eyebrow">How it works</span>
          <h2>From scroll to stage in three taps</h2>
        </div>
        <div className="steps">
          <div className="step"><span>01</span><h4>Find your thing</h4><p className="muted">Filter by category, price or club, or let your interests pick for you.</p></div>
          <div className="step"><span>02</span><h4>Pay from your wallet</h4><p className="muted">Top up once and register in a tap. Cancel before the event for a full refund.</p></div>
          <div className="step"><span>03</span><h4>Show your ticket</h4><p className="muted">Clubs scan you in at the door and your results land on your profile.</p></div>
        </div>
      </section>

      <section className="container section">
        <div className="section-head row-between">
          <div>
            <span className="eyebrow">The people behind it</span>
            <h2>Clubs on EventHub</h2>
          </div>
          <Link to="/clubs" className="btn btn-ghost">All clubs →</Link>
        </div>
        <div className="club-strip">
          {clubs.data?.clubs.map((c) => (
            <Link key={c.slug} to={`/events?club=${c.slug}`} className="club-chip" style={{ "--c": c.color }}>
              <ClubMark name={c.name} color={c.color} size={34} />
              <span>
                <b>{c.name}</b>
                <small>{c.upcoming} upcoming</small>
              </span>
            </Link>
          ))}
        </div>
      </section>

      <section className="container section">
        <div className="claude-band">
          <div className="claude-band-icon"><ClaudeMark size={34} /></div>
          <div>
            <h3>Built with Claude Pro</h3>
            <p className="muted">
              The backend, mock data, React frontend and tests for this site were designed and written with Claude, on a
              Claude Pro plan, as a showcase of the Team 5 Software Engineering project.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
