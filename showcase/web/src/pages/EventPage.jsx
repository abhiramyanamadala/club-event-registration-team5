import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api, fmtDate, fmtTime, money, rupees } from "../api.js";
import { useAuth } from "../auth.jsx";
import { Badge, CAT_ICON, ClubMark, ErrorBox, Loading, Modal, SeatBar, TicketCode, useApi, useToast } from "../ui.jsx";

export default function EventPage() {
  const { id } = useParams();
  const { user, setWallet } = useAuth();
  const toast = useToast();
  const nav = useNavigate();
  const { data, error, loading, setData } = useApi(() => api.get(`/events/${id}`), [id, user?.user_id]);
  const [confirm, setConfirm] = useState(null);
  const [busy, setBusy] = useState(false);
  if (loading && !data) return <Loading />;
  if (error) return <div className="container section"><ErrorBox error={error} /></div>;
  const ev = data.event;

  const act = async (kind) => {
    setBusy(true);
    try {
      const r = await api.post(`/events/${id}/${kind}`);
      setData({ event: r.event });
      setWallet(r.wallet);
      toast(kind === "register" ? `You're in! Ticket ${r.event.my_ticket}` : r.refunded ? `Cancelled. ${money(r.refunded)} refunded to your wallet.` : "Registration cancelled.");
      setConfirm(null);
    } catch (e) {
      toast(e.message, "err");
    } finally {
      setBusy(false);
    }
  };

  const registered = ev.my_status === "registered" || ev.my_status === "attended";
  let cta;
  if (ev.status === "cancelled") cta = <div className="notice notice-err">This event was cancelled by the club. Any fees were refunded.</div>;
  else if (ev.is_past) cta = <div className="notice">This event has already happened.</div>;
  else if (!user) cta = <Link to="/login/student" state={{ from: `/events/${id}` }} className="btn btn-primary btn-lg btn-block">Sign in to register</Link>;
  else if (user.role === "club") cta = <div className="notice">You're signed in as a club. Students register from their account.</div>;
  else if (registered) cta = <button className="btn btn-ghost btn-block" onClick={() => setConfirm("cancel")}>Cancel my registration</button>;
  else if (ev.my_status === "removed") cta = <div className="notice notice-err">The club removed you from this event. Contact them to be added back.</div>;
  else if (ev.seats_left === 0) cta = <button className="btn btn-block" disabled>Sold out</button>;
  else cta = <button className="btn btn-primary btn-lg btn-block" onClick={() => setConfirm("register")}>Register · {rupees(ev.price)}</button>;

  return (
    <div className="event-page">
      <section className="event-hero" style={{ "--c": ev.club_color }}>
        <div className="container">
          <button className="link-btn" onClick={() => nav(-1)}>← Back</button>
          <div className="event-hero-row">
            <div className="event-hero-icon">{CAT_ICON[ev.category]}</div>
            <div>
              <div className="row gap-s">
                <Badge>{ev.category}</Badge>
                {ev.featured ? <Badge tone="accent">Featured</Badge> : null}
                {ev.status === "cancelled" && <Badge tone="red">Cancelled</Badge>}
              </div>
              <h1>{ev.title}</h1>
              <p className="lead">{ev.tagline}</p>
            </div>
          </div>
        </div>
      </section>
      <div className="container event-body">
        <div className="event-main">
          <div className="info-grid">
            <div><span>📅 Date</span><b>{fmtDate(ev.event_date, { weekday: "long", day: "numeric", month: "long", year: "numeric" })}</b></div>
            <div><span>⏰ Time</span><b>{fmtTime(ev.start_time)} – {fmtTime(ev.end_time)}</b></div>
            <div><span>📍 Venue</span><b>{ev.venue}</b></div>
            <div><span>👥 Team</span><b>{ev.team_size}</b></div>
          </div>
          <h3>About this event</h3>
          <p className="prose">{ev.description}</p>
          <h3>Organised by</h3>
          <Link to={`/events?club=${ev.club_slug}`} className="org-card">
            <ClubMark name={ev.club_name} color={ev.club_color} size={44} />
            <div>
              <b>{ev.club_name}</b>
              <div className="muted small">See all their events →</div>
            </div>
          </Link>
        </div>
        <aside className="event-side">
          <div className="side-card">
            <div className="side-price">{rupees(ev.price)}</div>
            <SeatBar taken={ev.taken} capacity={ev.capacity} />
            <p className="muted small">{ev.taken} registered · {ev.seats_left} of {ev.capacity} seats left</p>
            {user?.role === "student" && !registered && ev.price > 0 && (
              <p className="small">Wallet balance: <b>{money(user.wallet)}</b>{user.wallet < ev.price && <> · <Link to="/student/wallet">Top up</Link></>}</p>
            )}
            {cta}
          </div>
          {registered && ev.my_ticket && (
            <div className="ticket">
              <div className="ticket-top">
                <span className="eyebrow">Your ticket</span>
                <b>{ev.title}</b>
                <span className="small muted">{fmtDate(ev.event_date)} · {fmtTime(ev.start_time)} · {ev.venue}</span>
              </div>
              <div className="ticket-bottom">
                <TicketCode code={ev.my_ticket} size={110} />
                <div>
                  <span className="muted small">Ticket ID</span>
                  <b className="mono">{ev.my_ticket}</b>
                  <span className="small">{ev.my_status === "attended" ? "✅ Checked in" : "Show this at the door"}</span>
                </div>
              </div>
            </div>
          )}
        </aside>
      </div>

      {confirm && (
        <Modal title={confirm === "register" ? "Confirm registration" : "Cancel registration?"} onClose={() => setConfirm(null)}>
          {confirm === "register" ? (
            <>
              <p>{ev.title} · {fmtDate(ev.event_date)} at {fmtTime(ev.start_time)}</p>
              <div className="pay-summary">
                <div><span>Wallet balance</span><b>{money(user.wallet)}</b></div>
                <div><span>Event fee</span><b>− {money(ev.price)}</b></div>
                <div className="pay-total"><span>Balance after</span><b>{money(user.wallet - ev.price)}</b></div>
              </div>
              {user.wallet < ev.price ? (
                <Link to="/student/wallet" className="btn btn-primary btn-block">Top up wallet first</Link>
              ) : (
                <button className="btn btn-primary btn-block" disabled={busy} onClick={() => act("register")}>
                  {busy ? "Registering…" : `Pay ${rupees(ev.price)} and register`}
                </button>
              )}
            </>
          ) : (
            <>
              <p>You'll lose your seat{ev.price > 0 ? " and the fee goes back to your wallet straight away" : ""}.</p>
              <button className="btn btn-danger btn-block" disabled={busy} onClick={() => act("cancel")}>
                {busy ? "Cancelling…" : "Yes, cancel"}
              </button>
            </>
          )}
        </Modal>
      )}
    </div>
  );
}
