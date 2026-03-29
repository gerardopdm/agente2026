import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { LoginForm } from "../components/LoginForm";

/**
 * Pantalla de login. Si ya está autenticado, redirige al área principal (o a from).
 */
export function LoginPage() {
  const { isAuthenticated, isChecking, login } = useAuth();
  const location = useLocation();
  const from = (location.state as { from?: { pathname: string } } | null)?.from?.pathname ?? "/";

  if (isChecking) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50">
        <p className="text-slate-500">Cargando…</p>
      </div>
    );
  }

  if (isAuthenticated) {
    return <Navigate to={from} replace />;
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-slate-50 p-4">
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-8 w-full max-w-md">
        <h1 className="text-xl font-bold text-slate-800 mb-2">Agente LLM 2026</h1>
        <p className="text-slate-500 text-sm mb-6">Inicia sesión para continuar</p>
        <LoginForm onLogin={login} />
      </div>
    </div>
  );
}
