import { Link } from "react-router-dom";
import { api } from "../api.js";
import { ClubMark, ErrorBox, Loading, useApi } from "../ui.jsx";

export default function Clubs() {
  const { data, error, loading } = useApi(() => api.get("/clubs"), []);
  if (loading) return <Loading />;
  if (error) return <ErrorBox error={error} />;
  return (
    <div className="container section">
      <div className="section-head">
        <span className="eyebrow">Directory</span>
        <h1>Clubs</h1>
      </div>
      <div className="club-grid">
        {data.clubs.map((c) => (
          <Link key={c.slug} to={`/events?club=${c.slug}`} className="club-card" style={{ "--c": c.color }}>
            <ClubMark name={c.name} color={c.color} size={52} />
            <h3>{c.name}</h3>
            <p className="muted small">{c.tagline}</p>
            <div className="club-card-foot small">
              <span>{c.category}</span>
              <span>Since {c.founded}</span>
              <span>{c.members} members</span>
            </div>
            <span className="btn btn-ghost btn-sm">{c.upcoming} upcoming events →</span>
          </Link>
        ))}
      </div>
    </div>
  );
}
