import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { api } from "./api.js";

const AuthCtx = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(undefined); // undefined = loading
  const refresh = useCallback(() => api.get("/auth/me").then((r) => setUser(r.user)).catch(() => setUser(null)), []);
  useEffect(() => {
    refresh();
  }, [refresh]);
  const login = async (login, password, role) => {
    const r = await api.post("/auth/login", { login, password, role });
    setUser(r.user);
    return r.user;
  };
  const logout = async () => {
    await api.post("/auth/logout");
    setUser(null);
  };
  const setWallet = (wallet) => setUser((u) => (u ? { ...u, wallet } : u));
  return <AuthCtx.Provider value={{ user, login, logout, refresh, setWallet }}>{children}</AuthCtx.Provider>;
}

export const useAuth = () => useContext(AuthCtx);

export function RequireRole({ role, children }) {
  const { user } = useAuth();
  const loc = useLocation();
  if (user === undefined) return <div className="page-loading"><span className="spinner" /></div>;
  if (!user || user.role !== role) return <Navigate to={`/login/${role}`} state={{ from: loc.pathname }} replace />;
  return children;
}
