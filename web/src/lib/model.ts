/**
 * LightGBM ağaçlarının tarayıcıda değerlendirilmesi, kalibrasyon ve açıklama.
 * Açıklama: Saabas yöntemi — her ağaçta karar yolu boyunca düğüm değerindeki
 * değişim, o düğümü bölen özelliğe yazılır (log-odds ölçeğinde).
 */
import type { CalibrationMethod, Contribution, ModelFile, RiskTriple, TreeNode } from "./types";

const sigmoid = (z: number) => 1 / (1 + Math.exp(-z));

function goLeft(node: TreeNode, x: number): boolean {
  const t = node.t as number;
  if (Number.isNaN(x)) {
    if (node.m === "NaN") return node.dl as boolean;
    x = 0; // LightGBM: eksik değer türü tanımsızsa NaN, 0 olarak karşılaştırılır
  }
  if (node.m === "Zero" && x === 0) return node.dl as boolean;
  // LightGBM eşikleri çoğu zaman bir veri değerine eşittir; toplama sırasından
  // doğan 1e-13 düzeyindeki kayan nokta farkları sonucu değiştirmesin diye
  // eşitlik küçük bir toleransla değerlendirilir.
  return x <= t + 1e-9 * Math.max(1, Math.abs(t));
}

export function rawScore(model: ModelFile, x: number[]): number {
  let s = 0;
  for (const tree of model.trees) {
    let n: TreeNode = tree;
    while (n.v === undefined) n = goLeft(n, x[n.f as number]) ? (n.l as TreeNode) : (n.r as TreeNode);
    s += n.v;
  }
  return s;
}

export function predictRaw(model: ModelFile, x: number[]): number {
  return sigmoid(rawScore(model, x));
}

export function explain(model: ModelFile, x: number[]): { baseline: number; contributions: Contribution[] } {
  const contrib = new Array(model.features.length).fill(0);
  let baseline = 0;
  for (const tree of model.trees) {
    let n: TreeNode = tree;
    if (n.v !== undefined) { baseline += n.v; continue; }
    baseline += n.iv as number;
    while (n.v === undefined) {
      const next: TreeNode = goLeft(n, x[n.f as number]) ? (n.l as TreeNode) : (n.r as TreeNode);
      const nextVal = next.v !== undefined ? next.v : (next.iv as number);
      contrib[n.f as number] += nextVal - (n.iv as number);
      n = next;
    }
  }
  const contributions = model.features
    .map((feature, i) => ({ feature, value: contrib[i] }))
    .sort((a, b) => Math.abs(b.value) - Math.abs(a.value));
  return { baseline, contributions };
}

function interp(x: number, xs: number[], ys: number[]): number {
  if (x <= xs[0]) return ys[0];
  if (x >= xs[xs.length - 1]) return ys[ys.length - 1];
  let lo = 0, hi = xs.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (xs[mid] <= x) lo = mid; else hi = mid;
  }
  const t = xs[hi] === xs[lo] ? 0 : (x - xs[lo]) / (xs[hi] - xs[lo]);
  return ys[lo] + t * (ys[hi] - ys[lo]);
}

export function calibrate(model: ModelFile, p: number): RiskTriple {
  const { iso, platt } = model.calibration;
  const q = Math.min(Math.max(p, 1e-6), 1 - 1e-6);
  return {
    raw: p,
    iso: interp(p, iso.x, iso.y),
    platt: sigmoid(platt.a * Math.log(q / (1 - q)) + platt.b),
  };
}

export function pick(r: RiskTriple | undefined, m: CalibrationMethod): number | null {
  return r ? r[m] : null;
}

/** Yalnız klor kuralı: klor düştükçe risk artar (eğitilmeyen sabit dönüşüm). */
export function chlorineRule(model: ModelFile, cl: number | null, fill = 0.3): number {
  const { center, scale } = model.chlorineRule;
  const v = cl == null || Number.isNaN(cl) ? fill : cl;
  return 1 / (1 + Math.exp((v - center) / scale));
}

export type RiskLevel = "kritik" | "yuksek" | "orta" | "dusuk";

export const LEVEL_LABEL: Record<RiskLevel, string> = {
  kritik: "Kritik",
  yuksek: "Yüksek",
  orta: "Orta",
  dusuk: "Düşük",
};

/** Seviye, ham skorun test-dışı dağılımdaki yerine göre belirlenir (alarm bütçeleri). */
export function riskLevel(model: ModelFile, raw: number): RiskLevel {
  const b = model.budgets;
  if (raw >= b["5"]) return "kritik";
  if (raw >= b["15"]) return "yuksek";
  if (raw >= b["30"]) return "orta";
  return "dusuk";
}

/** Ham skor, test-dışı tahminlerin ilk yüzde kaçına girer? */
export function topPercent(sortedOofRaw: number[], raw: number): number {
  // sortedOofRaw artan sırada
  let lo = 0, hi = sortedOofRaw.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (sortedOofRaw[mid] < raw) lo = mid + 1; else hi = mid;
  }
  const above = sortedOofRaw.length - lo;
  return Math.max(0.1, (above / sortedOofRaw.length) * 100);
}
