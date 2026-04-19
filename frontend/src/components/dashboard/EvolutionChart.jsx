import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

import { GlassCard } from "../ui/GlassCard";

export function EvolutionChart({ data }) {
  return (
    <GlassCard className="evolution-shell">
      <div className="evolution-head">
        <p className="panel-kicker">Autonomous Retraining</p>
        <h3 className="panel-title">Model Evolution</h3>
      </div>

      <div className="evolution-chart-wrap">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 8, right: 20, left: -10, bottom: 0 }}>
            <defs>
              <linearGradient id="accFill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#00e9ff" stopOpacity={0.36} />
                <stop offset="95%" stopColor="#00e9ff" stopOpacity={0.03} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="4 4" stroke="rgba(255,255,255,0.08)" />
            <XAxis dataKey="version" stroke="#95accf" tickLine={false} axisLine={false} />
            <YAxis
              stroke="#95accf"
              tickLine={false}
              axisLine={false}
              domain={[0.82, 1]}
              tickFormatter={(value) => `${Math.round(value * 100)}%`}
            />
            <Tooltip
              formatter={(value) => `${(Number(value) * 100).toFixed(2)}%`}
              contentStyle={{
                background: "rgba(9, 19, 41, 0.92)",
                border: "1px solid rgba(255,255,255,0.14)",
                borderRadius: "14px",
              }}
            />
            <Area type="monotone" dataKey="accuracy" stroke="#00e9ff" strokeWidth={2} fill="url(#accFill)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </GlassCard>
  );
}
