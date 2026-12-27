import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import type { MetricsFile, ModelFile, Prediction, Reason, Sample, WeatherData, Zone } from "./types";
import { buildWeatherIndex, featureVector, type DailyFeatures, type SampleInput } from "./features";
import { chlorineRule, explain, lrCalibrated, platt, predictRaw } from "./model";

interface Data {
  model: ModelFile;
  metrics: MetricsFile;
  zones: Zone[];
  samples: Sample[];
  weatherIdx: Record<string, DailyFeatures>;
  weatherRange: { from: string; to: string };
  predict: (input: SampleInput, override?: Partial<Record<string, number>>) => Prediction;
}

const Ctx = createContext<Data | null>(null);

const MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];

export const num = (v: number, d = 2) => v.toLocaleString("tr-TR", { minimumFractionDigits: d, maximumFractionDigits: d });
export const pct = (v: number, d = 0) => `%${(v * 100).toLocaleString("tr-TR", { minimumFractionDigits: d, maximumFractionDigits: d })}`;

function describe(f: string, v: number, label: string): string {
  if (Number.isNaN(v)) {
    if (f === "Desinfetante residual") return "Serbest klor ölçülmemiş";
    if (f.startsWith("HIST_")) return "Bölgenin sonucu bilinen geçmişi yok";
    return `${label} bilinmiyor`;
  }
  switch (f) {
    case "Desinfetante residual": return `Serbest klor ${num(v)} mg/L`;
    case "FLAG_CLORO_CRITICO": return v ? "Klor kritik eşiğin (0,20 mg/L) altında" : "Klor kritik eşiğin (0,20 mg/L) üstünde";
    case "MES": return `Numune ${MONTHS[v - 1]} ayında alınıyor`;
    case "RAIN_3D": return `Son 3 günde ${num(v, 1)} mm yağış`;
    case "RAIN_7D": return `Son 7 günde ${num(v, 1)} mm yağış`;
    case "RAIN_14D": return `Son 14 günde ${num(v, 1)} mm yağış`;
    case "WET_DAYS_7D": return `Son 7 günün ${v} günü yağışlı`;
    case "DAYS_SINCE_RAIN": return `Son yağıştan bu yana ${v} gün`;
    case "TMEAN_7D": return `Son 7 günün ortalama sıcaklığı ${num(v, 1)} °C`;
    case "RAIN_EWMA": return `Son günlerin yağış eğilimi ${num(v, 1)} mm`;
    case "TMAX_EWMA": return `Son günlerin sıcaklık eğilimi ${num(v, 1)} °C`;
    case "HIST_POS_RATE": return `Bölgenin geçmiş uygunsuzluk oranı ${pct(v)}`;
    case "HIST_LAST_POS": return v ? "Bölgenin bilinen son sonucu uygunsuz" : "Bölgenin bilinen son sonucu uygun";
    case "HIST_DAYS_LAST_POS": return v >= 730 ? "Bölgede son 2 yılda uygunsuz sonuç yok" : `Bölgedeki son uygunsuz sonuçtan bu yana ${v} gün`;
    case "HIST_CL_MEAN": return `Bölgenin geçmiş klor ortalaması ${num(v)} mg/L`;
    case "HIST_CL_LAST": return `Bölgenin bilinen son klor değeri ${num(v)} mg/L`;
    case "HIST_N": return v ? `Bölgede sonucu bilinen ${v} geçmiş numune var` : "Bölgenin sonucu bilinen geçmiş numunesi yok";
    case "HIST_DAYS_LAST": return `Bölgedeki son numuneden bu yana ${v} gün`;
    case "SAMP_90D": return `Bölgeden son 90 günde ${v} numune alınmış`;
    case "SAMP_365D": return `Bölgeden son 1 yılda ${v} numune alınmış`;
    default: return `${label}: ${num(v)}`;
  }
}

export function DataProvider({ children }: { children: ReactNode }) {
  const [raw, setRaw] = useState<null | { model: ModelFile; metrics: MetricsFile; zones: Zone[]; samples: Sample[]; weather: WeatherData }>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const get = (f: string) => fetch(`${import.meta.env.BASE_URL}data/${f}`).then((r) => {
      if (!r.ok) throw new Error(`${f} yüklenemedi`);
      return r.json();
    });
    Promise.all([get("model.json"), get("metrics.json"), get("zones.json"), get("samples.json"), get("weather.json")])
      .then(([model, metrics, zones, s, weather]) => setRaw({ model, metrics, zones, samples: s.samples, weather }))
      .catch((e) => setError(String(e.message ?? e)));
  }, []);

  const value = useMemo<Data | null>(() => {
    if (!raw) return null;
    const { model } = raw;
    const weatherIdx = buildWeatherIndex(raw.weather);
    const w = Object.values(raw.weather)[0];
    const end = new Date(Date.parse(w.start) + (w.rain.length - 1) * 86_400_000).toISOString().slice(0, 10);
    const predict = (input: SampleInput, override?: Partial<Record<string, number>>): Prediction => {
      const { x, named } = featureVector(model.features, input, raw.samples, weatherIdx);
      if (override) {
        for (const [k, v] of Object.entries(override)) {
          const j = model.features.indexOf(k);
          if (j >= 0 && v !== undefined) { x[j] = v; named[k] = v; }
        }
      }
      const r = predictRaw(model, x);
      const { contrib } = explain(model, x);
      const reasons: Reason[] = model.features.map((f, j) => ({
        feature: f,
        value: contrib[j],
        text: describe(f, x[j], model.featureLabels[f] ?? f),
      }));
      // Klor ve "klor kritik eşiğin altında" bayrağı tek bir gerekçe olarak gösterilir
      const cl = reasons.find((c) => c.feature === "Desinfetante residual");
      const flag = reasons.find((c) => c.feature === "FLAG_CLORO_CRITICO");
      if (cl && flag) {
        cl.value += flag.value;
        if (!Number.isNaN(x[model.features.indexOf("Desinfetante residual")]) && flag.text.includes("altında")) cl.text += " (kritik eşiğin altında)";
        reasons.splice(reasons.indexOf(flag), 1);
      }
      const groups = new Map<string, number>();
      model.features.forEach((f, j) => groups.set(model.featureGroups[f], (groups.get(model.featureGroups[f]) ?? 0) + contrib[j]));
      const seen = new Set<string>();
      const sig = reasons
        .filter((c) => Math.abs(c.value) > 0.05)
        .sort((a, b) => Math.abs(b.value) - Math.abs(a.value))
        .filter((c) => (seen.has(c.text) ? false : (seen.add(c.text), true)));
      return {
        risk: platt(model, r),
        raw: r,
        lr: lrCalibrated(model, x),
        klor: chlorineRule(model, input.chlorine),
        named,
        groups: [...groups.entries()].map(([group, value]) => ({ group, value })),
        up: sig.filter((c) => c.value > 0).sort((a, b) => b.value - a.value).slice(0, 3),
        down: sig.filter((c) => c.value < 0).sort((a, b) => a.value - b.value).slice(0, 3),
        memoryN: named.HIST_N ?? 0,
        weatherOk: !Number.isNaN(named.RAIN_7D),
      };
    };
    return { model, metrics: raw.metrics, zones: raw.zones, samples: raw.samples, weatherIdx, weatherRange: { from: w.start, to: end }, predict };
  }, [raw]);

  if (error) return <div className="loading">Veri yüklenemedi: {error}</div>;
  if (!value) return <div className="loading">Model ve veri yükleniyor…</div>;
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useData(): Data {
  const v = useContext(Ctx);
  if (!v) throw new Error("DataProvider eksik");
  return v;
}
