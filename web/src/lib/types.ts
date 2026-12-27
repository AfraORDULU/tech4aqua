export interface RiskTriple {
  raw: number;
  iso: number;
  platt: number;
}

export interface Sample {
  id: string;
  date: string; // YYYY-MM-DD
  zape: string;
  municipality: string;
  lab: string | null;
  control: string;
  investigation: boolean;
  chlorine: number | null;
  coliform: number | null;
  y: 0 | 1 | null;
  risk?: RiskTriple; // bölge-gruplu test-dışı LightGBM tahmini
  riskLr?: number; // bölge-gruplu test-dışı lojistik regresyon tahmini (Platt)
}

export interface WeatherSeries {
  start: string;
  lat: number;
  lon: number;
  elevation: number;
  rain: (number | null)[];
  tmax: (number | null)[];
  tmean: (number | null)[];
}

export type WeatherData = Record<string, WeatherSeries>;

export interface TreeNode {
  v?: number;
  f?: number;
  t?: number;
  d?: string;
  dl?: boolean;
  m?: string;
  iv?: number;
  l?: TreeNode;
  r?: TreeNode;
}

export interface LrModel {
  C: number;
  median: number[];
  mean: number[];
  scale: number[];
  coef: number[];
  intercept: number;
  platt: { a: number; b: number };
}

export type Rhythm = Record<"HIST_N" | "SAMP_90D" | "SAMP_365D" | "HIST_DAYS_LAST", number>;

export interface ModelFile {
  name: string;
  version: string;
  features: string[];
  featureLabels: Record<string, string>;
  featureGroups: Record<string, string>;
  trainedOn: { n: number; positives: number; from: string; to: string };
  trees: TreeNode[];
  calibration: { iso: { x: number[]; y: number[] }; platt: { a: number; b: number } };
  chlorineRule: { center: number; scale: number; critical: number };
  labDelayDays: number;
  lr: LrModel;
  rhythm: { rutin: Rhythm; sorusturma: Rhythm };
}

export interface Zone {
  zape: string;
  municipality: string;
  volume: number | null;
  population: number | null;
}

export interface CmpCell {
  pr: number;
  prLo: number;
  prHi: number;
  roc: number;
}

export interface CmpRow {
  label: string;
  tum: CmpCell;
  rutin: CmpCell;
  sorusturma: CmpCell;
  forwardPr: number | null;
  ece: number | null;
}

export interface MetricRow {
  ROC_AUC: number;
  PR_AUC: number;
  PR_AUC_lo: number;
  PR_AUC_hi: number;
  pozitif_orani: number;
  n: number;
}

export interface MetricsFile {
  comparison: CmpRow[];
  yearly: { year: number; n: number; investigationShare: number; posRate: number; rocLgbm: number | null; rocKlor: number | null }[];
  appEce: { raw: number; platt: number };
  performance: Record<"tum" | "rutin" | "sorusturma", { app: MetricRow; klor: MetricRow; noMemory: MetricRow }>;
  calibration: Record<"raw" | "platt" | "iso", { curve: { pred: number; obs: number; n: number }[]; ece: number; brier: number; meanPred: number }>;
}

export interface Reason {
  feature: string;
  text: string;
  value: number; // log-odds katkısı
}

export interface Prediction {
  risk: number; // LightGBM + Platt
  raw: number;
  lr: number; // lojistik regresyon + Platt
  klor: number; // yalnız klor kuralı
  named: Record<string, number>;
  groups: { group: string; value: number }[];
  up: Reason[];
  down: Reason[];
  memoryN: number;
  weatherOk: boolean;
}
