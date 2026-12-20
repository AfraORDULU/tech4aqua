export type ControlType = "CR1" | "CR2" | "CI" | "INV";
export type CalibrationMethod = "raw" | "platt" | "iso";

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
  control: ControlType;
  investigation: boolean;
  chlorine: number | null;
  coliform: number | null; // koliform sonucu (sayı/100 mL); null = sonuç bekleniyor
  coliformRaw?: string;
  y: 0 | 1 | null; // null = laboratuvar sonucu henüz yok
  risk?: RiskTriple; // veri seti için ZAPE-gruplu test-dışı tahmin
  source: "dataset" | "user";
  sampler?: string;
  notes?: string;
  createdAt?: string;
  resultDate?: string;
  prediction?: Prediction; // kullanıcı kaydı: kayıt anında yapılan tahmin
}

export interface Contribution {
  feature: string;
  value: number;
}

export interface Prediction {
  raw: number;
  calibrated: RiskTriple;
  features: Record<string, number | null>;
  contributions: Contribution[];
  baseline: number;
  memoryN: number;
  weatherAvailable: boolean;
  chlorineRule: number;
  percentile: number; // test-dışı dağılımda ilk %kaç
  modelVersion: string;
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

export interface ModelFile {
  name: string;
  version: string;
  features: string[];
  featureLabels: Record<string, string>;
  featureGroups: Record<string, string>;
  params: Record<string, number>;
  trainedOn: { n: number; positives: number; from: string; to: string };
  trees: TreeNode[];
  calibration: { iso: { x: number[]; y: number[] }; platt: { a: number; b: number } };
  budgets: Record<string, number>;
  labDelayDays: number;
  chlorineRule: { center: number; scale: number; critical: number };
}

export interface Zone {
  zape: string;
  municipality: string;
  volume: number | null;
  population: number | null;
}

export interface MetricRow {
  ROC_AUC: number;
  ROC_AUC_lo: number;
  ROC_AUC_hi: number;
  PR_AUC: number;
  PR_AUC_lo: number;
  PR_AUC_hi: number;
  F1: number;
  Recall: number;
  pozitif_orani: number;
  n: number;
}

export interface GapStats {
  n: number;
  median: number;
  q25: number;
  q75: number;
  le7: number;
  le14: number;
  le30: number;
}

export interface MetricsFile {
  performance: Record<"tum" | "rutin" | "sorusturma", { app: MetricRow; klor: MetricRow; noMemory: MetricRow }>;
  calibration: Record<CalibrationMethod, { curve: { pred: number; obs: number; n: number }[]; ece: number; brier: number; meanPred: number }>;
  policy: {
    routineGap: GapStats;
    investigationGap: GapStats;
    afterPositiveGap: GapStats;
    byYear: { year: number; CR1?: number; CR2?: number; CI?: number; INV?: number; n: number; pos: number }[];
  };
  municipalities: {
    municipality: string;
    n: number;
    pos: number;
    investigation: number;
    zones: number;
    chlorineMedian: number | null;
    rocAuc: number | null;
    prAuc: number | null;
    labs: string[];
  }[];
  validation: string;
}

export interface Settings {
  workDate: string;
  calibration: CalibrationMethod;
  routineIntervalDays: number;
  followUpDays: number;
  chlorineMin: number;
  alarmBudget: number;
  dueSoonDays: number;
}
