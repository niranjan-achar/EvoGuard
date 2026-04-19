export function GlassCard({ children, className = "" }) {
  return <section className={`glass-panel ${className}`.trim()}>{children}</section>;
}
