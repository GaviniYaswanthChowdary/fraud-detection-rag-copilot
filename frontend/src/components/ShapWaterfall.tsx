import type { ShapContribution } from "../types";

interface ShapWaterfallProps {
  baseProbability: number;
  contributors: ShapContribution[];
}

// Hand-rolled bar chart rather than a charting library: this is a single,
// simple diverging-bar visualization -- pulling in a chart dependency for
// one component isn't worth the bundle weight or the indirection.
export default function ShapWaterfall({ baseProbability, contributors }: ShapWaterfallProps) {
  const maxAbs = Math.max(...contributors.map((c) => Math.abs(c.shap_value)), 0.001);

  return (
    <div className="shap-waterfall">
      <div className="shap-waterfall-header">
        <span>Feature attributions (SHAP, log-odds space)</span>
        <span className="shap-base-note">Average transaction base rate: {(baseProbability * 100).toFixed(1)}%</span>
      </div>
      <ul className="shap-bars">
        {contributors.map((c) => {
          const widthPct = (Math.abs(c.shap_value) / maxAbs) * 50;
          const increases = c.direction === "increases_fraud_risk";
          return (
            <li key={c.feature} className="shap-bar-row">
              <span className="shap-feature-name" title={String(c.value)}>
                {c.feature}
                <span className="shap-feature-value"> = {formatValue(c.value)}</span>
              </span>
              <div className="shap-bar-track">
                <div className="shap-bar-center" />
                <div
                  className={`shap-bar-fill ${increases ? "shap-bar-increase" : "shap-bar-decrease"}`}
                  style={{
                    width: `${widthPct}%`,
                    [increases ? "left" : "right"]: "50%",
                  }}
                />
              </div>
              <span className={`shap-value ${increases ? "shap-value-increase" : "shap-value-decrease"}`}>
                {c.shap_value > 0 ? "+" : ""}
                {c.shap_value.toFixed(3)}
              </span>
            </li>
          );
        })}
      </ul>
      <p className="shap-caveat">
        Note: this reflects the model's raw margin score, which is shifted by cost-sensitive
        training (scale_pos_weight) and is not a calibrated probability on its own -- see the
        predicted probability above for the actual decision-relevant number.
      </p>
    </div>
  );
}

function formatValue(value: unknown): string {
  if (typeof value === "boolean") return value ? "yes" : "no";
  if (typeof value === "number") return Number.isInteger(value) ? String(value) : value.toFixed(2);
  return String(value);
}
