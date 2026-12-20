import type { ReactNode } from "react";
import type { RiskLevel } from "../lib/model";
import { LEVEL_LABEL } from "../lib/model";

export const CONTROL_LABEL: Record<string, string> = {
  CR1: "CR1 · Rutin kontrol 1",
  CR2: "CR2 · Rutin kontrol 2",
  CI: "CI · Denetim kontrolü",
  INV: "Soruşturma",
};

export const MUNI_LABEL: Record<string, string> = { CHAVES: "Chaves", MONTALEGRE: "Montalegre", BOTICAS: "Boticas" };

export function fmtNum(v: number | null | undefined, d = 2): string {
  if (v == null || Number.isNaN(v)) return "—";
  return v.toLocaleString("tr-TR", { minimumFractionDigits: d, maximumFractionDigits: d });
}

export function fmtPct(v: number | null | undefined, d = 1): string {
  if (v == null || Number.isNaN(v)) return "—";
  return `%${(v * 100).toLocaleString("tr-TR", { minimumFractionDigits: d, maximumFractionDigits: d })}`;
}

export function shortZone(z: string): string {
  const i = z.indexOf("/");
  return i >= 0 ? z.slice(i + 1) : z;
}

export function Card({ title, subtitle, actions, children, className = "" }: {
  title?: ReactNode; subtitle?: ReactNode; actions?: ReactNode; children: ReactNode; className?: string;
}) {
  return (
    <section className={`card ${className}`}>
      {(title || actions) && (
        <header className="card-head">
          <div>
            {title && <h3>{title}</h3>}
            {subtitle && <p className="card-sub">{subtitle}</p>}
          </div>
          {actions && <div className="card-actions">{actions}</div>}
        </header>
      )}
      <div className="card-body">{children}</div>
    </section>
  );
}

export function Kpi({ label, value, note, tone }: { label: string; value: ReactNode; note?: ReactNode; tone?: "warn" | "bad" | "ok" }) {
  return (
    <div className={`kpi ${tone ? `kpi-${tone}` : ""}`}>
      <div className="kpi-label">{label}</div>
      <div className="kpi-value">{value}</div>
      {note && <div className="kpi-note">{note}</div>}
    </div>
  );
}

export function RiskBadge({ level }: { level: RiskLevel }) {
  return <span className={`badge risk-${level}`}><i />{LEVEL_LABEL[level]}</span>;
}

export function ResultBadge({ y }: { y: 0 | 1 | null }) {
  if (y === null) return <span className="badge res-pending"><i />Sonuç bekleniyor</span>;
  return y === 1 ? <span className="badge res-bad"><i />Uygunsuz</span> : <span className="badge res-ok"><i />Uygun</span>;
}

export function TypeTag({ investigation, control }: { investigation: boolean; control?: string }) {
  return (
    <span className={`tag ${investigation ? "tag-inv" : "tag-rut"}`}>
      {investigation ? "Soruşturma" : control ? control : "Rutin"}
    </span>
  );
}

export function Field({ label, hint, children }: { label: string; hint?: ReactNode; children: ReactNode }) {
  return (
    <label className="field">
      <span className="field-label">{label}</span>
      {children}
      {hint && <span className="field-hint">{hint}</span>}
    </label>
  );
}

export function Notice({ tone = "info", title, children }: { tone?: "info" | "warn" | "bad"; title?: string; children: ReactNode }) {
  return (
    <div className={`notice notice-${tone}`}>
      {title && <strong>{title}</strong>}
      <div>{children}</div>
    </div>
  );
}

export function KV({ rows }: { rows: [ReactNode, ReactNode][] }) {
  return (
    <dl className="kv">
      {rows.map(([k, v], i) => (
        <div key={i}>
          <dt>{k}</dt>
          <dd>{v}</dd>
        </div>
      ))}
    </dl>
  );
}

const ICONS: Record<string, string> = {
  dashboard: "M3 3h7v9H3zM14 3h7v5h-7zM14 12h7v9h-7zM3 16h7v5H3z",
  plus: "M12 5v14M5 12h14",
  archive: "M3 5h18v4H3zM5 9v10h14V9M10 13h4",
  map: "M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2zM9 4v14M15 6v14",
  calendar: "M4 6h16v14H4zM4 10h16M8 3v4M16 3v4",
  cloud: "M7 18h10a4 4 0 0 0 .5-7.97A6 6 0 0 0 6.1 9.6 4.2 4.2 0 0 0 7 18z",
  policy: "M6 3h9l4 4v14H6zM15 3v4h4M9 12h7M9 16h7M9 8h3",
  model: "M4 19h16M7 16V9M12 16V5M17 16v-4",
  info: "M12 8h.01M11 12h1v5h1M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z",
};

export function Icon({ name, size = 18 }: { name: keyof typeof ICONS | string; size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7"
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d={ICONS[name] ?? ICONS.info} />
    </svg>
  );
}

export function Empty({ children }: { children: ReactNode }) {
  return <div className="empty">{children}</div>;
}
