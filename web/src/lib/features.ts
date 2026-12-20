/**
 * Numune anında bilinen bilgilerden model özelliklerini üretir.
 * Python tarafındaki src/weather.py, src/ablation.py (EWMA), src/history.py ve
 * src/final.py (örnekleme davranışı) ile birebir aynı tanımlar kullanılır.
 * Eşitlik: `npm run verify` (scripts/verify.ts) 522 numunenin tamamında sınar.
 */
import type { Sample, WeatherData, WeatherSeries } from "./types";
import { toDay, monthOf } from "./dates";

export const LAB_DELAY_DAYS = 2;
const CAP_DAYS = 730;
const PRIOR_RATE = 0.1;
const PRIOR_WEIGHT = 1.0;

export const WEATHER_FEATURES = [
  "RAIN_3D", "RAIN_7D", "RAIN_14D", "WET_DAYS_7D", "DAYS_SINCE_RAIN", "TMEAN_7D", "RAIN_EWMA", "TMAX_EWMA",
] as const;

type Num = number; // NaN = eksik

export interface DailyFeatures {
  start: number; // gün numarası
  cols: Record<string, Float64Array>;
}

/** Belediye için her gün D'ye ait hava özelliklerini (yalnız D-1 ve öncesinden) hesaplar. */
export function buildDailyWeather(w: WeatherSeries): DailyFeatures {
  const n = w.rain.length;
  const rain = Float64Array.from(w.rain, (v) => (v == null ? NaN : v));
  const tmax = Float64Array.from(w.tmax, (v) => (v == null ? NaN : v));
  const tmean = Float64Array.from(w.tmean, (v) => (v == null ? NaN : v));
  const mk = () => new Float64Array(n).fill(NaN);
  const c: Record<string, Float64Array> = {};
  for (const k of WEATHER_FEATURES) c[k] = mk();

  const rollSum = (arr: Float64Array, i: number, k: number): Num => {
    // D-1 .. D-k toplamı; pencere eksikse NaN (pandas rolling ile aynı)
    if (i - k < 0) return NaN;
    let s = 0;
    for (let j = i - k; j < i; j++) {
      if (Number.isNaN(arr[j])) return NaN;
      s += arr[j];
    }
    return s;
  };

  let last = -1;
  let rNum = 0, rDen = 0, tNum = 0, tDen = 0;
  const a = 0.5;
  for (let i = 0; i < n; i++) {
    c.RAIN_3D[i] = rollSum(rain, i, 3);
    c.RAIN_7D[i] = rollSum(rain, i, 7);
    c.RAIN_14D[i] = rollSum(rain, i, 14);
    if (i >= 7) {
      let wd = 0, ok = true;
      for (let j = i - 7; j < i; j++) {
        if (Number.isNaN(rain[j])) { ok = false; break; }
        if (rain[j] >= 1.0) wd++;
      }
      c.WET_DAYS_7D[i] = ok ? wd : NaN;
      const tm = rollSum(tmean, i, 7);
      c.TMEAN_7D[i] = Number.isNaN(tm) ? NaN : tm / 7;
    }
    c.DAYS_SINCE_RAIN[i] = last >= 0 ? Math.min(i - last, 60) : NaN;
    if (rain[i] >= 1.0) last = i;
    // pandas ewm(alpha=0.5, adjust=True), seri D-1'den başlar
    if (i >= 1) {
      const xr = rain[i - 1], xt = tmax[i - 1];
      if (!Number.isNaN(xr)) { rNum = xr + (1 - a) * rNum; rDen = 1 + (1 - a) * rDen; }
      else { rNum *= 1 - a; rDen *= 1 - a; }
      if (!Number.isNaN(xt)) { tNum = xt + (1 - a) * tNum; tDen = 1 + (1 - a) * tDen; }
      else { tNum *= 1 - a; tDen *= 1 - a; }
      c.RAIN_EWMA[i] = rDen > 0 ? rNum / rDen : NaN;
      c.TMAX_EWMA[i] = tDen > 0 ? tNum / tDen : NaN;
    }
  }
  return { start: toDay(w.start), cols: c };
}

export function buildWeatherIndex(data: WeatherData): Record<string, DailyFeatures> {
  const out: Record<string, DailyFeatures> = {};
  for (const [k, v] of Object.entries(data)) out[k] = buildDailyWeather(v);
  return out;
}

export function weatherFeatures(idx: Record<string, DailyFeatures>, municipality: string, date: string): Record<string, Num> {
  const out: Record<string, Num> = {};
  const d = idx[municipality];
  const i = d ? toDay(date) - d.start : -1;
  const inRange = d && i >= 0 && i < d.cols.RAIN_3D.length;
  for (const k of WEATHER_FEATURES) out[k] = inRange ? d!.cols[k][i] : NaN;
  return out;
}

/** Bölge belleği: aynı ZAPE'de, sonucu bilinen ve en az 2 gün önce alınmış numuneler. */
export function memoryFeatures(history: Sample[], zape: string, date: string): Record<string, Num> {
  const D = toDay(date);
  const same = history.filter((s) => s.zape === zape);
  const known = same
    .filter((s) => s.y !== null && toDay(s.date) <= D - LAB_DELAY_DAYS)
    .sort((a, b) => toDay(a.date) - toDay(b.date));
  const prev = same.filter((s) => toDay(s.date) < D);
  const out: Record<string, Num> = {
    HIST_POS_RATE: NaN, HIST_LAST_POS: NaN, HIST_DAYS_LAST_POS: NaN, HIST_CL_MEAN: NaN, HIST_CL_LAST: NaN,
    HIST_N: known.length, HIST_DAYS_LAST: NaN,
    SAMP_90D: prev.filter((s) => toDay(s.date) >= D - 90).length,
    SAMP_365D: prev.filter((s) => toDay(s.date) >= D - 365).length,
  };
  if (known.length === 0) return out;
  const pos = known.filter((s) => s.y === 1);
  const last = known[known.length - 1];
  out.HIST_POS_RATE = (pos.length + PRIOR_WEIGHT * PRIOR_RATE) / (known.length + PRIOR_WEIGHT);
  out.HIST_LAST_POS = last.y as number;
  out.HIST_DAYS_LAST = Math.min(D - toDay(last.date), CAP_DAYS);
  out.HIST_DAYS_LAST_POS = pos.length
    ? Math.min(D - Math.max(...pos.map((s) => toDay(s.date))), CAP_DAYS)
    : CAP_DAYS;
  const cls = known.map((s) => s.chlorine).filter((v): v is number => v != null && Number.isFinite(v));
  if (cls.length) out.HIST_CL_MEAN = cls.reduce((a, b) => a + b, 0) / cls.length;
  out.HIST_CL_LAST = last.chlorine == null ? NaN : last.chlorine;
  return out;
}

export interface SampleInput {
  date: string;
  zape: string;
  municipality: string;
  chlorine: number | null;
}

export function featureVector(
  features: string[],
  input: SampleInput,
  history: Sample[],
  weatherIdx: Record<string, DailyFeatures>,
): { x: Num[]; named: Record<string, Num> } {
  const cl = input.chlorine == null ? NaN : input.chlorine;
  const named: Record<string, Num> = {
    "Desinfetante residual": cl,
    MES: monthOf(input.date),
    FLAG_CLORO_CRITICO: !Number.isNaN(cl) && cl < 0.2 ? 1 : 0,
    ...weatherFeatures(weatherIdx, input.municipality, input.date),
    ...memoryFeatures(history, input.zape, input.date),
  };
  // Python tarafında da özellikler 6 ondalığa yuvarlanarak eğitildi (f_web_veri.py)
  const r6 = (v: number) => (Number.isNaN(v) ? NaN : Math.round(v * 1e6) / 1e6);
  return { x: features.map((f) => r6(named[f] ?? NaN)), named };
}
