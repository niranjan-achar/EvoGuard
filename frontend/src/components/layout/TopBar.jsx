import { StatusBadge } from "../ui/StatusBadge";

export function TopBar({ modelReady, activeSection }) {
  return (
    <header className="glass-panel topbar-shell">
      <div>
        <p className="topbar-kicker">Operational Overview</p>
        <h2 className="topbar-title">Malware Detection Dashboard</h2>
      </div>
      <div className="topbar-meta">
        <StatusBadge label={modelReady ? "Model Online" : "Model Offline"} intent={modelReady ? "safe" : "warn"} />
        <StatusBadge label={activeSection.replace("-", " ")} intent="neutral" />
      </div>
    </header>
  );
}
