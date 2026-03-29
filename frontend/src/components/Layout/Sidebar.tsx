import { NavLink } from "react-router-dom";

/**
 * Sidebar — design system: bg-sky-100, border-r border-slate-200.
 * Colapsable: al colapsar solo se muestran iconos y ocupa menos espacio.
 */
interface SidebarProps {
  collapsed: boolean;
  onToggle: () => void;
}

export function Sidebar({ collapsed, onToggle }: SidebarProps) {
  return (
    <aside
      className={`
        fixed left-0 top-0 h-screen z-10
        border-r border-slate-200 bg-sky-100 transition-all duration-200
        flex flex-col
        ${collapsed ? "w-16" : "w-56"}
      `}
    >
      <div className={`border-b border-slate-200 flex items-center ${collapsed ? "justify-center p-2" : "justify-between p-4"}`}>
        {!collapsed && (
          <span className="font-semibold text-slate-800">Sistema LLM</span>
        )}
        <button
          type="button"
          onClick={onToggle}
          className="p-2 rounded-lg hover:bg-sky-200 text-slate-600 flex-shrink-0"
          aria-label={collapsed ? "Expandir menú" : "Colapsar menú"}
          title={collapsed ? "Expandir menú" : "Colapsar menú"}
        >
          {collapsed ? (
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 5l7 7-7 7M5 5l7 7-7 7" />
            </svg>
          ) : (
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 19l-7-7 7-7M18 19l-7-7 7-7" />
            </svg>
          )}
        </button>
      </div>
      <nav className="p-2 flex-1">
        <NavLink
          to="/"
          end
          className={({ isActive }) =>
            `flex items-center gap-3 px-3 py-2 rounded-lg transition-all duration-200 ${
              isActive ? "active-link bg-sky-200/20 border-l-4 border-sky-500" : "hover:bg-sky-200"
            } ${collapsed ? "justify-center" : ""}`
          }
        >
          <span className="text-slate-700" aria-hidden>💬</span>
          {!collapsed && <span className="text-slate-800 font-medium">Chat</span>}
        </NavLink>
        <NavLink
          to="/documentos"
          className={({ isActive }) =>
            `flex items-center gap-3 px-3 py-2 rounded-lg transition-all duration-200 ${
              isActive ? "active-link bg-sky-200/20 border-l-4 border-sky-500" : "hover:bg-sky-200"
            } ${collapsed ? "justify-center" : ""}`
          }
        >
          <span className="text-slate-700" aria-hidden>📄</span>
          {!collapsed && <span className="text-slate-800 font-medium">Documentos</span>}
        </NavLink>
      </nav>
    </aside>
  );
}
