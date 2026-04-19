import { navItems } from "../../data/navItems";

export function Sidebar({ activeSection, onSectionChange }) {
  return (
    <aside className="glass-panel sidebar-shell hidden shrink-0 lg:flex">
      <div>
        <h1 className="brand-heading">Aegis-AI</h1>
        <p className="brand-subtitle">Cyber Defense Console</p>
      </div>

      <nav className="sidebar-nav" aria-label="Dashboard Sections">
        {navItems.map((item) => (
          <button
            key={item.id}
            className={`sidebar-item ${activeSection === item.id ? "sidebar-item-active" : ""}`}
            type="button"
            onClick={() => onSectionChange(item.id)}
          >
            {item.label}
          </button>
        ))}
      </nav>

      <div className="sidebar-footer">
        <p>Engine Mode</p>
        <strong>Hybrid Static + Dynamic</strong>
      </div>
    </aside>
  );
}
