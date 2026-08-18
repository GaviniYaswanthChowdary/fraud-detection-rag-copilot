interface RiskGaugeProps {
  probability: number;
  threshold: number;
}

function riskColor(probability: number, threshold: number): string {
  if (probability >= threshold) return "var(--risk-high)";
  if (probability >= threshold * 0.5) return "var(--risk-medium)";
  return "var(--risk-low)";
}

export default function RiskGauge({ probability, threshold }: RiskGaugeProps) {
  const pct = Math.round(probability * 100);
  const thresholdPct = Math.min(100, Math.max(0, threshold * 100));
  const color = riskColor(probability, threshold);

  return (
    <div className="risk-gauge">
      <div className="risk-gauge-header">
        <span className="risk-gauge-label">Predicted fraud probability</span>
        <span className="risk-gauge-value" style={{ color }}>
          {pct}%
        </span>
      </div>
      <div className="risk-gauge-track">
        <div className="risk-gauge-fill" style={{ width: `${pct}%`, background: color }} />
        <div className="risk-gauge-threshold" style={{ left: `${thresholdPct}%` }} title={`Alert threshold: ${thresholdPct.toFixed(1)}%`} />
      </div>
      <div className="risk-gauge-footer">
        <span>0%</span>
        <span>Alert threshold: {thresholdPct.toFixed(1)}%</span>
        <span>100%</span>
      </div>
    </div>
  );
}
