import { GlassCard } from "../ui/GlassCard";

export function StatsGrid({ stats }) {
  return (
    <section className="stats-grid">
      {stats.map((item) => (
        <GlassCard key={item.label} className="stat-card">
          <p className="stat-label">{item.label}</p>
          <p className="stat-value">{item.value}</p>
          {item.meta ? <p className="stat-meta">{item.meta}</p> : null}
        </GlassCard>
      ))}
    </section>
  );
}
