import React, { createContext, useContext, useEffect, useState } from "react";
import { accounts } from "../api/index.js";
import { tokens } from "../api/client.js";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(tokens.access));

  useEffect(() => {
    const onLogout = () => setUser(null);
    window.addEventListener("fixnow:logout", onLogout);
    if (tokens.access) {
      accounts.profile().then(setUser).catch(() => tokens.clear()).finally(() => setLoading(false));
    }
    return () => window.removeEventListener("fixnow:logout", onLogout);
  }, []);

  async function login(username, password) {
    tokens.set(await accounts.login({ username, password }));
    setUser(await accounts.profile());
    window.location.hash = "#/dashboard";
  }

  function logout() {
    tokens.clear();
    setUser(null);
    window.location.hash = "#/";
  }

  return <AuthContext.Provider value={{ user, setUser, loading, login, logout }}>{children}</AuthContext.Provider>;
}
