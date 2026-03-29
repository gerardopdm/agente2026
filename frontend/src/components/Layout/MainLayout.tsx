import { useState, useCallback } from "react";
import { Outlet } from "react-router-dom";
import { Sidebar } from "./Sidebar";
import { Header } from "./Header";

const SIDEBAR_STORAGE_KEY = "agente2026-sidebar-collapsed";

function getStoredSidebarCollapsed(): boolean {
  if (typeof window === "undefined") return false;
  try {
    const stored = localStorage.getItem(SIDEBAR_STORAGE_KEY);
    return stored === "true";
  } catch {
    return false;
  }
}

/**
 * Layout base F1: sidebar fija colapsable + área de contenido. Solo el contenido central hace scroll.
 * El estado colapsado/expandido se persiste en localStorage.
 */
export function MainLayout() {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(getStoredSidebarCollapsed);

  const handleToggleSidebar = useCallback(() => {
    setSidebarCollapsed((c) => {
      const next = !c;
      try {
        localStorage.setItem(SIDEBAR_STORAGE_KEY, String(next));
      } catch {
        /* ignore */
      }
      return next;
    });
  }, []);

  return (
    <div className="h-screen flex overflow-hidden">
      <Sidebar collapsed={sidebarCollapsed} onToggle={handleToggleSidebar} />
      <div
        className={`flex-1 flex flex-col min-w-0 transition-[margin] duration-200 ${sidebarCollapsed ? "ml-16" : "ml-56"}`}
      >
        <Header />
        <main className="flex-1 flex flex-col min-h-0 overflow-auto p-6 bg-slate-50">
          <div className="flex-1 flex flex-col min-h-0">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}
