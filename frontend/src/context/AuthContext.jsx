import { createContext, useContext, useEffect, useState } from "react";
import API from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const raw = localStorage.getItem("verinexus_user");
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  });
  const [token, setToken] = useState(() => localStorage.getItem("verinexus_token"));

  useEffect(() => {
    if (token && !user) {
      API.get("/api/auth/me")
        .then((res) => {
          setUser(res.data);
          localStorage.setItem("verinexus_user", JSON.stringify(res.data));
        })
        .catch(() => {
          logout();
        });
    }
  }, [token]);

  const setSession = (accessToken, userProfile) => {
    localStorage.setItem("verinexus_token", accessToken);
    localStorage.setItem("verinexus_user", JSON.stringify(userProfile));
    setToken(accessToken);
    setUser(userProfile);
  };

  const logout = () => {
    localStorage.removeItem("verinexus_token");
    localStorage.removeItem("verinexus_user");
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, isAuthenticated: Boolean(token && user), setSession, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
