import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";
import { login as apiLogin, me, refreshToken, type UserMe } from "../api/auth";

const ACCESS_KEY = "agente2026_access";
const REFRESH_KEY = "agente2026_refresh";

interface AuthState {
  user: UserMe | null;
  accessToken: string | null;
  isChecking: boolean;
  isAuthenticated: boolean;
}

interface AuthContextValue extends AuthState {
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  setUser: (user: UserMe | null) => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<UserMe | null>(null);
  const [accessToken, setAccessToken] = useState<string | null>(() =>
    localStorage.getItem(ACCESS_KEY)
  );
  const [isChecking, setIsChecking] = useState(true);

  const doLogout = useCallback(() => {
    setUser(null);
    setAccessToken(null);
    localStorage.removeItem(ACCESS_KEY);
    localStorage.removeItem(REFRESH_KEY);
  }, []);

  const loadUser = useCallback(
    async (token: string) => {
      try {
        const data = await me(token);
        setUser(data);
      } catch {
        const stored = localStorage.getItem(REFRESH_KEY);
        if (stored) {
          try {
            const { access } = await refreshToken(stored);
            setAccessToken(access);
            localStorage.setItem(ACCESS_KEY, access);
            const data = await me(access);
            setUser(data);
            return;
          } catch {
            doLogout();
          }
        } else {
          doLogout();
        }
      }
    },
    [doLogout]
  );

  useEffect(() => {
    if (!accessToken) {
      setIsChecking(false);
      return;
    }
    loadUser(accessToken).finally(() => setIsChecking(false));
  }, [accessToken, loadUser]);

  const login = useCallback(
    async (username: string, password: string) => {
      const { access, refresh } = await apiLogin(username, password);
      localStorage.setItem(ACCESS_KEY, access);
      localStorage.setItem(REFRESH_KEY, refresh);
      setAccessToken(access);
      const userData = await me(access);
      setUser(userData);
    },
    []
  );

  const value: AuthContextValue = {
    user,
    accessToken,
    isChecking,
    isAuthenticated: !!user && !!accessToken,
    login,
    logout: doLogout,
    setUser,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth debe usarse dentro de AuthProvider");
  return ctx;
}
