/**
 * Eşitlik testi: tarayıcıdaki özellik ve model hesaplaması, Python'daki
 * (experiments/f_web_veri.py) hesaplamayla aynı sonucu veriyor mu?
 * Her numune, kendi tarihindeki bilgiyle yeniden hesaplanır.
 * Çalıştırma: npm run verify
 */
import { readFileSync } from "node:fs";
import { buildWeatherIndex, featureVector } from "../src/lib/features";
import { predictRaw, explain, lrRaw } from "../src/lib/model";
import type { ModelFile, Sample, WeatherData } from "../src/lib/types";

const read = (p: string) => JSON.parse(readFileSync(new URL(p, import.meta.url), "utf8"));
const model: ModelFile = read("../public/data/model.json");
const weather: WeatherData = read("../public/data/weather.json");
const samples: Sample[] = read("../public/data/samples.json").samples;
const parity: { features: string[]; rows: { id: string; x: (number | null)[]; p: number; pLr: number }[] } = read("./fixtures/parity.json");

const widx = buildWeatherIndex(weather);
let maxFeat = 0, maxP = 0, maxExpl = 0, maxLr = 0, worst = "";
const byId = new Map(samples.map((s) => [s.id, s]));
for (const row of parity.rows) {
  const s = byId.get(row.id)!;
  const { x } = featureVector(model.features, s, samples, widx);
  row.x.forEach((v, j) => {
    const a = v == null ? NaN : v;
    const b = x[j];
    if (Number.isNaN(a) !== Number.isNaN(b)) throw new Error(`${row.id} ${parity.features[j]}: eksiklik farklı (py=${a}, ts=${b})`);
    if (!Number.isNaN(a)) {
      const d = Math.abs(a - b);
      if (d > maxFeat) { maxFeat = d; worst = `${row.id} ${parity.features[j]}`; }
    }
  });
  const p = predictRaw(model, x);
  maxP = Math.max(maxP, Math.abs(p - row.p));
  maxLr = Math.max(maxLr, Math.abs(lrRaw(model, x) - row.pLr));
  const e = explain(model, x);
  const z = e.baseline + e.contrib.reduce((a, c) => a + c, 0);
  maxExpl = Math.max(maxExpl, Math.abs(1 / (1 + Math.exp(-z)) - p));
}
console.log(`Numune sayısı            : ${parity.rows.length}`);
console.log(`En büyük özellik farkı   : ${maxFeat.toExponential(2)}  (${worst})`);
console.log(`En büyük olasılık farkı  : ${maxP.toExponential(2)}`);
console.log(`Açıklama toplamı farkı   : ${maxExpl.toExponential(2)}`);
console.log(`Lojistik regresyon farkı : ${maxLr.toExponential(2)}`);
const ok = maxFeat < 1e-4 && maxP < 1e-6 && maxExpl < 1e-9 && maxLr < 1e-6;
console.log(ok ? "SONUÇ: GEÇTİ — tarayıcı hesaplaması Python ile aynı." : "SONUÇ: BAŞARISIZ");
process.exit(ok ? 0 : 1);
