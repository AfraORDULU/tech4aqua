/**
 * LightGBM ağaçlarının tarayıcıda değerlendirilmesi, kalibrasyon, lojistik
 * regresyon ve açıklama.
 * Açıklama: Saabas yöntemi. Her ağaçta karar yolu boyunca düğüm değerindeki
 * değişim, o düğümü bölen özelliğe yazılır (log-odds ölçeğinde).
 */
import type { ModelFile, TreeNode } from "./types";

const sigmoid = (z: number) => 1 / (1 + Math.exp(-z));
const logit = (p: number) => {
  const q = Math.min(Math.max(p, 1e-6), 1 - 1e-6);
  return Math.log(q / (1 - q));
};

function goLeft(node: TreeNode, x: number): boolean {
  const t = node.t as number;
  if (Number.isNaN(x)) {
    if (node.m === "NaN") return node.dl as boolean;
    x = 0; // LightGBM: eksik değer türü tanımsızsa NaN, 0 olarak karşılaştırılır
  }
  if (node.m === "Zero" && x === 0) return node.dl as boolean;
  // Eşikler çoğu zaman bir veri değerine eşittir; 1e-13 düzeyindeki kayan
  // nokta farkları sonucu değiştirmesin diye küçük bir tolerans kullanılır.
  return x <= t + 1e-9 * Math.max(1, Math.abs(t));
}

export function predictRaw(model: ModelFile, x: number[]): number {
  let s = 0;
  for (const tree of model.trees) {
    let n: TreeNode = tree;
    while (n.v === undefined) n = goLeft(n, x[n.f as number]) ? (n.l as TreeNode) : (n.r as TreeNode);
    s += n.v;
  }
  return sigmoid(s);
}

export function explain(model: ModelFile, x: number[]): { baseline: number; contrib: number[] } {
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
  return { baseline, contrib };
}

/** LightGBM ham skoruna Platt kalibrasyonu. */
export function platt(model: ModelFile, raw: number): number {
  const { a, b } = model.calibration.platt;
  return sigmoid(a * logit(raw) + b);
}

/** Lojistik regresyon (medyanla doldurma, standartlaştırma) ham olasılığı. */
export function lrRaw(model: ModelFile, x: number[]): number {
  const m = model.lr;
  let z = m.intercept;
  for (let j = 0; j < x.length; j++) {
    const v = Number.isNaN(x[j]) ? m.median[j] : x[j];
    z += m.coef[j] * ((v - m.mean[j]) / m.scale[j]);
  }
  return sigmoid(z);
}

export function lrCalibrated(model: ModelFile, x: number[]): number {
  const { a, b } = model.lr.platt;
  return sigmoid(a * logit(lrRaw(model, x)) + b);
}

/** Yalnız klor kuralı: klor düştükçe risk artar (eğitilmeyen sabit dönüşüm). */
export function chlorineRule(model: ModelFile, cl: number | null, fill = 0.3): number {
  const { center, scale } = model.chlorineRule;
  const v = cl == null || Number.isNaN(cl) ? fill : cl;
  return 1 / (1 + Math.exp((v - center) / scale));
}

export type Level = "dusuk" | "orta" | "yuksek";

export const LEVEL_LABEL: Record<Level, string> = { dusuk: "Düşük", orta: "Orta", yuksek: "Yüksek" };

/** Kalibre olasılığa göre seviye. Veri setindeki ortalama uygunsuzluk oranı %16'dır. */
export function level(p: number): Level {
  if (p >= 0.3) return "yuksek";
  if (p >= 0.1) return "orta";
  return "dusuk";
}
