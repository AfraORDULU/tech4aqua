import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import type { MetricsFile, ModelFile, Sample, Settings, WeatherData, Zone, Prediction } from "./types";
import { buildWeatherIndex, featureVector, type DailyFeatures, type SampleInput } from "./features";
import { calibrate, chlorineRule, explain, predictRaw, topPercent } from "./model";
import { toDay } from "./dates";

const LS_SAMPLES = "t4a.userSamples.v1";
const LS_SETTINGS = "t4a.settings.v1";
const LS_WEATHER = "t4a.weatherExtra.v1";

export const DEFAULT_SETTINGS: Settings = {
  workDate: "2025-11-14",
  calibration: "platt",
  routineIntervalDays: 63,
  followUpDays: 14,
  chlorineMin: 0.2,
  alarmBudget: 10,
  dueSoonDays: 14,
};

interface Store {
  ready: boolean;
  error: string | null;
  model: ModelFile;
  metrics: MetricsFile;
  zones: Zone[];
  weather: WeatherData;
  weatherIdx: Record<string, DailyFeatures>;
  datasetSamples: Sample[];
  userSamples: Sample[];
  /** Çalışma tarihine kadar olan tüm numuneler (veri seti + kullanıcı kayıtları), tarihe göre sıralı */
  samplesAsOf: Sample[];
  allSamples: Sample[];
  oofRawSorted: number[];
  settings: Settings;
  setSettings: (s: Partial<Settings>) => void;
  resetSettings: () => void;
  predict: (input: SampleInput) => Prediction;
  addSample: (s: Sample) => void;
  updateSample: (id: string, patch: Partial<Sample>) => void;
  deleteSample: (id: string) => void;
  extendWeather: (municipality: string, start: string, rain: number[], tmax: number[], tmean: number[]) => void;
}

const Ctx = createContext<Store | null>(null);

function loadLS<T>(key: string, fallback: T): T {
  try {
    const v = localStorage.getItem(key);
    return v ? (JSON.parse(v) as T) : fallback;
  } catch {
    return fallback;
  }
}

function saveLS(key: string, v: unknown) {
  try {
    localStorage.setItem(key, JSON.stringify(v));
  } catch {
    /* depolama kapalıysa sessizce geç */
  }
}

export function StoreProvider({ children }: { children: ReactNode }) {
  const [base, setBase] = useState<{
    model: ModelFile; metrics: MetricsFile; zones: Zone[]; weather: WeatherData; samples: Sample[];
  } | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [userSamples, setUserSamples] = useState<Sample[]>(() => loadLS(LS_SAMPLES, []));
  const [settings, setSettingsState] = useState<Settings>(() => ({ ...DEFAULT_SETTINGS, ...loadLS(LS_SETTINGS, {}) }));
  const [weatherExtra, setWeatherExtra] = useState<Record<string, { start: string; rain: number[]; tmax: number[]; tmean: number[] }>>(
    () => loadLS(LS_WEATHER, {}),
  );

  useEffect(() => {
    const get = (f: string) => fetch(`${import.meta.env.BASE_URL}data/${f}`).then((r) => {
      if (!r.ok) throw new Error(`${f} yüklenemedi (${r.status})`);
      return r.json();
    });
    Promise.all([get("model.json"), get("metrics.json"), get("zones.json"), get("weather.json"), get("samples.json")])
      .then(([model, metrics, zones, weather, s]) =>
        setBase({ model, metrics, zones, weather, samples: s.samples.map((x: Sample) => ({ ...x, source: "dataset" as const })) }),
      )
      .catch((e) => setError(String(e)));
  }, []);

  useEffect(() => saveLS(LS_SAMPLES, userSamples), [userSamples]);
  useEffect(() => saveLS(LS_SETTINGS, settings), [settings]);
  useEffect(() => saveLS(LS_WEATHER, weatherExtra), [weatherExtra]);

  // Canlı indirilen hava verisi varsa seriyi uzat
  const weather = useMemo<WeatherData>(() => {
    if (!base) return {};
    const out: WeatherData = {};
    for (const [m, w] of Object.entries(base.weather)) {
      const ext = weatherExtra[m];
      if (!ext) { out[m] = w; continue; }
      const offset = toDay(ext.start) - toDay(w.start);
      const rain = [...w.rain], tmax = [...w.tmax], tmean = [...w.tmean];
      ext.rain.forEach((v, i) => { rain[offset + i] = v; tmax[offset + i] = ext.tmax[i]; tmean[offset + i] = ext.tmean[i]; });
      for (let i = 0; i < rain.length; i++) if (rain[i] === undefined) { rain[i] = null; tmax[i] = null; tmean[i] = null; }
      out[m] = { ...w, rain, tmax, tmean };
    }
    return out;
  }, [base, weatherExtra]);

  const weatherIdx = useMemo(() => buildWeatherIndex(weather), [weather]);

  const allSamples = useMemo(() => {
    const all = [...(base?.samples ?? []), ...userSamples];
    return all.sort((a, b) => (a.date === b.date ? a.id.localeCompare(b.id) : a.date < b.date ? -1 : 1));
  }, [base, userSamples]);

  const samplesAsOf = useMemo(() => allSamples.filter((s) => s.date <= settings.workDate), [allSamples, settings.workDate]);

  const oofRawSorted = useMemo(
    () => (base?.samples ?? []).map((s) => s.risk!.raw).sort((a, b) => a - b),
    [base],
  );

  const setSettings = useCallback((s: Partial<Settings>) => setSettingsState((p) => ({ ...p, ...s })), []);
  const resetSettings = useCallback(() => setSettingsState(DEFAULT_SETTINGS), []);

  const predict = useCallback(
    (input: SampleInput): Prediction => {
      const model = base!.model;
      // Bellek yalnız çalışma tarihine kadar bilinen kayıtlardan kurulur
      const history = allSamples.filter((s) => s.date <= settings.workDate);
      const { x, named } = featureVector(model.features, input, history, weatherIdx);
      const raw = predictRaw(model, x);
      const ex = explain(model, x);
      const features: Record<string, number | null> = {};
      model.features.forEach((f, i) => { features[f] = Number.isNaN(x[i]) ? null : x[i]; });
      const cls = history.map((s) => s.chlorine).filter((v): v is number => v != null).sort((a, b) => a - b);
      const fill = cls.length ? cls[Math.floor(cls.length / 2)] : 0.3;
      return {
        raw,
        calibrated: calibrate(model, raw),
        features,
        contributions: ex.contributions,
        baseline: ex.baseline,
        memoryN: named.HIST_N,
        weatherAvailable: !Number.isNaN(named.RAIN_14D),
        chlorineRule: chlorineRule(model, input.chlorine, fill),
        percentile: topPercent(oofRawSorted, raw),
        modelVersion: `${model.name} · ${model.version}`,
      };
    },
    [base, allSamples, settings.workDate, weatherIdx, oofRawSorted],
  );

  const addSample = useCallback((s: Sample) => setUserSamples((p) => [...p, s]), []);
  const updateSample = useCallback(
    (id: string, patch: Partial<Sample>) => setUserSamples((p) => p.map((s) => (s.id === id ? { ...s, ...patch } : s))),
    [],
  );
  const deleteSample = useCallback((id: string) => setUserSamples((p) => p.filter((s) => s.id !== id)), []);
  const extendWeather = useCallback(
    (municipality: string, start: string, rain: number[], tmax: number[], tmean: number[]) =>
      setWeatherExtra((p) => ({ ...p, [municipality]: { start, rain, tmax, tmean } })),
    [],
  );

  const value = useMemo<Store | null>(() => {
    if (!base) return null;
    return {
      ready: true, error, model: base.model, metrics: base.metrics, zones: base.zones, weather, weatherIdx,
      datasetSamples: base.samples, userSamples, samplesAsOf, allSamples, oofRawSorted, settings, setSettings,
      resetSettings, predict, addSample, updateSample, deleteSample, extendWeather,
    };
  }, [base, error, weather, weatherIdx, userSamples, samplesAsOf, allSamples, oofRawSorted, settings, setSettings,
    resetSettings, predict, addSample, updateSample, deleteSample, extendWeather]);

  if (error) return <div className="boot boot-error">Veri yüklenemedi: {error}</div>;
  if (!value) return <div className="boot">Veriler yükleniyor…</div>;
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useStore(): Store {
  const s = useContext(Ctx);
  if (!s) throw new Error("StoreProvider eksik");
  return s;
}
