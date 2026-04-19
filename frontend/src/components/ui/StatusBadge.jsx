const intentClasses = {
  neutral: "badge-neutral",
  safe: "badge-safe",
  warn: "badge-warn",
  danger: "badge-danger",
};

export function StatusBadge({ label, intent = "neutral" }) {
  return <span className={`status-badge ${intentClasses[intent] || intentClasses.neutral}`}>{label}</span>;
}
