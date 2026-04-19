import { GlassCard } from "../ui/GlassCard";

export function ThreatActivity({ events }) {
  return (
    <GlassCard className="activity-shell">
      <div className="activity-head">
        <p className="panel-kicker">Live Events</p>
        <h3 className="panel-title">Threat Feed</h3>
      </div>

      <ul className="activity-list">
        {events.map((event) => (
          <li key={event.id} className="activity-item">
            <span className={`activity-dot activity-${event.severity}`} />
            <div>
              <p className="activity-title">{event.title}</p>
              <p className="activity-meta">{event.detail}</p>
            </div>
            <span className="activity-time">{event.time}</span>
          </li>
        ))}
      </ul>
    </GlassCard>
  );
}
