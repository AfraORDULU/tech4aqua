import { level, LEVEL_LABEL } from "./lib/model";
import { pct } from "./lib/data";

export function LevelChip({ p }: { p: number }) {
  const l = level(p);
  return <span className={`chip chip-${l}`}>{LEVEL_LABEL[l]}</span>;
}

export function RiskBar({ p, muted = false }: { p: number; muted?: boolean }) {
  return (
    <span className="riskbar" title={pct(p, 1)}>
      <span className="riskbar-track">
        <span className={muted ? "riskbar-fill muted" : `riskbar-fill fill-${level(p)}`} style={{ width: `${Math.max(2, Math.min(100, p * 100))}%` }} />
      </span>
      <span className="riskbar-num">{pct(p)}</span>
    </span>
  );
}

export function Card({ title, sub, children, className = "" }: { title?: string; sub?: string; children: React.ReactNode; className?: string }) {
  return (
    <section className={`card ${className}`}>
      {title && (
        <div className="card-head">
          <h2>{title}</h2>
          {sub && <p className="card-sub">{sub}</p>}
        </div>
      )}
      {children}
    </section>
  );
}

export function typeLabel(investigation: boolean) {
  return investigation ? "Soruşturma" : "Rutin";
}
