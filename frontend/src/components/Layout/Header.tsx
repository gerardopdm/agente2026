import { useAuth } from "../../auth/AuthContext";

/**
 * Cabecera del layout: usuario actual y cerrar sesión.
 */
export function Header() {
  const { user, logout } = useAuth();
  const displayName =
    user?.first_name || user?.last_name
      ? [user.first_name, user.last_name].filter(Boolean).join(" ")
      : user?.username ?? "Usuario";

  return (
    <header className="h-14 border-b border-slate-200 bg-white flex items-center justify-between px-4">
      <div className="text-slate-900 font-bold text-sm">Agente IA</div>
      <div className="flex items-center gap-3">
        <span className="text-slate-700 font-medium" title={user?.email ?? undefined}>
          {displayName}
        </span>
        <button
          type="button"
          onClick={logout}
          className="px-4 py-2 rounded-lg border border-slate-200 text-slate-600 hover:bg-slate-50 transition-colors text-sm font-medium"
        >
          Cerrar sesión
        </button>
      </div>
    </header>
  );
}
