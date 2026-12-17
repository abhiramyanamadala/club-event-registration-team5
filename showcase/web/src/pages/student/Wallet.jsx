import { useState } from "react";
import { Link } from "react-router-dom";
import { api, fmtStamp, money } from "../../api.js";
import { useAuth } from "../../auth.jsx";
import { ErrorBox, Loading, Modal, useApi, useToast } from "../../ui.jsx";

const KIND = { topup: ["＋", "Top-up", "pos"], refund: ["↩", "Refund", "pos"], payment: ["−", "Payment", "neg"] };

export default function Wallet() {
  const { data, error, loading, setData } = useApi(() => api.get("/student/wallet"), []);
  const { user, setWallet } = useAuth();
  const toast = useToast();
  const [open, setOpen] = useState(false);
  const [amount, setAmount] = useState(500);
  const [busy, setBusy] = useState(false);
  const [filter, setFilter] = useState("all");
  if (loading) return <Loading />;
  if (error) return <ErrorBox error={error} />;

  const topup = async () => {
    setBusy(true);
    try {
      const r = await api.post("/student/wallet/topup", { amount: Number(amount) });
      setData(r);
      setWallet(r.balance);
      toast(`${money(amount)} added to your wallet`);
      setOpen(false);
    } catch (e) {
      toast(e.message, "err");
    } finally {
      setBusy(false);
    }
  };
  const txns = data.transactions.filter((t) => filter === "all" || t.kind === filter);

  return (
    <div className="container section">
      <div className="section-head">
        <span className="eyebrow">Wallet</span>
        <h1>Your EventHub wallet</h1>
      </div>
      <div className="wallet-top">
        <div className="wallet-card">
          <div className="wallet-chip" />
          <span className="muted small">Available balance</span>
          <div className="wallet-balance">{money(data.balance)}</div>
          <div className="row-between">
            <span className="mono small">{user.login}</span>
            <span className="small">{user.name}</span>
          </div>
        </div>
        <div className="wallet-side">
          <div className="stat"><div className="stat-label">Added so far</div><div className="stat-value">{money(data.added)}</div></div>
          <div className="stat"><div className="stat-label">Spent on events</div><div className="stat-value">{money(data.spent)}</div></div>
          <button className="btn btn-primary btn-lg" onClick={() => setOpen(true)}>＋ Add money</button>
          <p className="muted small">Cancelling before the event refunds the full fee here instantly.</p>
        </div>
      </div>

      <div className="row-between block-title">
        <h3>Transactions</h3>
        <div className="seg">
          {[["all", "All"], ["payment", "Payments"], ["refund", "Refunds"], ["topup", "Top-ups"]].map(([k, l]) => (
            <button key={k} className={filter === k ? "on" : ""} onClick={() => setFilter(k)}>{l}</button>
          ))}
        </div>
      </div>
      <div className="list">
        {txns.map((t) => {
          const [icon, label, tone] = KIND[t.kind];
          return (
            <div key={t.txn_id} className="list-row">
              <span className={`txn-icon ${tone}`}>{icon}</span>
              <span className="grow">
                <b>{t.event_id ? <Link to={`/events/${t.event_id}`}>{t.event_title}</Link> : label}</b>
                <small className="muted">{t.note} · {fmtStamp(t.created_at)}</small>
              </span>
              <b className={`amt ${tone}`}>{t.amount > 0 ? "+" : "−"}{money(Math.abs(t.amount))}</b>
            </div>
          );
        })}
      </div>

      {open && (
        <Modal title="Add money" onClose={() => setOpen(false)}>
          <div className="chips">
            {[200, 500, 1000, 2000].map((v) => (
              <button key={v} className={`chip ${Number(amount) === v ? "on" : ""}`} onClick={() => setAmount(v)}>{money(v)}</button>
            ))}
          </div>
          <label className="form">
            Amount (₹50 – ₹10,000)
            <input className="input" type="number" min="50" max="10000" value={amount} onChange={(e) => setAmount(e.target.value)} />
          </label>
          <p className="muted small">Demo only: no real payment happens. In a live version this step would open a UPI app.</p>
          <button className="btn btn-primary btn-block" disabled={busy} onClick={topup}>{busy ? "Adding…" : `Add ${money(amount || 0)}`}</button>
        </Modal>
      )}
    </div>
  );
}
