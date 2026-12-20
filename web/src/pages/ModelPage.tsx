import { useMemo } from "react";
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useStore } from "../lib/store";
import type { MetricRow } from "../lib/types";
import { fmtDate } from "../lib/dates";
import { Card, fmtNum, fmtPct, KV, Notice } from "../components/ui";

const ci = (r: MetricRow | null | undefined, k: "ROC_AUC" | "PR_AUC") =>
  r ? `${fmtNum(r[k])} [${fmtNum(r[`${k}_lo`])}–${fmtNum(r[`${k}_hi`])}]` : "—";

export function ModelPage() {
  const { model, metrics, datasetSamples, settings, setSettings } = useStore();
  const perf = metrics.performance;
  const groups = useMemo(() => {
    const g: Record<string, string[]> = {};
    for (const f of model.features) (g[model.featureGroups[f]] ??= []).push(model.featureLabels[f] ?? f);
    return g;
  }, [model]);

  const rel = useMemo(() => {
    const pts = Array.from({ length: 11 }, (_, i) => ({ x: i / 10, ideal: i / 10 })) as Record<string, number | null>[];
    const series = (["raw", "platt", "iso"] as const).map((m) => metrics.calibration[m].curve.map((c) => ({ x: c.pred, [m]: c.obs })));
    return [...pts, ...series.flat()].sort((a, b) => (a.x as number) - (b.x as number));
  }, [metrics]);

  // Alarm bütçesi simülasyonu (test-dışı tahminler üzerinde)
  const budget = useMemo(() => {
    const evalSub = (pred: (s: (typeof datasetSamples)[number]) => boolean) => {
      const list = datasetSamples.filter(pred).sort((a, b) => b.risk!.raw - a.risk!.raw);
      const k = Math.max(1, Math.round((list.length * settings.alarmBudget) / 100));
      const top = list.slice(0, k);
      const pos = list.filter((s) => s.y === 1).length;
      const hit = top.filter((s) => s.y === 1).length;
      const byCl = [...list].sort((a, b) => (a.chlorine ?? 0.3) - (b.chlorine ?? 0.3)).slice(0, k).filter((s) => s.y === 1).length;
      return { n: list.length, k, pos, hit, recall: pos ? hit / pos : 0, precision: hit / k, clRecall: pos ? byCl / pos : 0 };
    };
    return [
      { name: "Tüm numuneler", ...evalSub(() => true) },
      { name: "Rutin", ...evalSub((s) => !s.investigation) },
      { name: "Soruşturma", ...evalSub((s) => s.investigation) },
    ];
  }, [datasetSamples, settings.alarmBudget]);

  return (
    <div className="page">
      <div className="grid-2">
        <Card title="Model kartı" subtitle={model.name}>
          <KV rows={[
            ["Algoritma", "Gradyan artırmalı karar ağaçları (LightGBM), 200 ağaç"],
            ["Ayarlar", `öğrenme hızı ${model.params.learning_rate}, en fazla derinlik ${model.params.max_depth}, yaprak ${model.params.num_leaves}, en az ${model.params.min_child_samples} numune/yaprak`],
            ["Sınıf ağırlığı", `uygunsuz numuneler ×${fmtNum(model.params.scale_pos_weight)}`],
            ["Eğitim verisi", `${model.trainedOn.n} numune, ${model.trainedOn.positives} uygunsuz (${fmtDate(model.trainedOn.from)} – ${fmtDate(model.trainedOn.to)})`],
            ["Doğrulama", metrics.validation],
            ["Laboratuvar gecikmesi", `${model.labDelayDays} gün (daha yeni sonuçlar belleğe girmez)`],
            ["Girdi olarak kullanılmayan", "numune türü, laboratuvar, numuneyi alan personel, numune gününün havası"],
          ]} />
          <h4 className="sub-h">Özellikler</h4>
          {Object.entries(groups).map(([g, fs]) => (
            <div key={g} className="feat-group"><strong>{g}</strong><span>{fs.join(" · ")}</span></div>
          ))}
        </Card>
        <Card title="Doğrulama sonuçları" subtitle="Model eğitimde görmediği bölgelerde test edildi. Köşeli parantez: %95 güven aralığı.">
          <table className="tbl compact">
            <thead><tr><th>Test kümesi</th><th>Yöntem</th><th className="num">ROC-AUC</th><th className="num">PR-AUC</th><th className="num">Rastgele</th></tr></thead>
            <tbody>
              {(["tum", "rutin", "sorusturma"] as const).flatMap((t) => [
                ["Bu model", perf[t].app], ["Bellek olmadan", perf[t].noMemory], ["Yalnız klor kuralı", perf[t].klor],
              ].map(([name, r], i) => (
                <tr key={`${t}${i}`} className={i === 0 ? "row-strong" : ""}>
                  <td>{i === 0 ? `${{ tum: "Tümü", rutin: "Rutin", sorusturma: "Soruşturma" }[t]} (n=${perf[t].app.n})` : ""}</td>
                  <td>{name as string}</td>
                  <td className="num">{ci(r as MetricRow, "ROC_AUC")}</td>
                  <td className="num">{ci(r as MetricRow, "PR_AUC")}</td>
                  <td className="num">{fmtNum((r as MetricRow).pozitif_orani)}</td>
                </tr>
              )))}
            </tbody>
          </table>
          <Notice tone="warn" title="Sınırlılık">
            Rutin numunelerde (25 uygunsuz, 7 bölge) model yalnız klor kuralından anlamlı biçimde iyi değildir. Genel başarının önemli bir kısmı soruşturma numunelerinden gelir.
          </Notice>
        </Card>
      </div>

      <div className="grid-2">
        <Card title="Kalibrasyon" subtitle="Model %X dediğinde gerçekte ne kadarı uygunsuz? Köşegen: mükemmel kalibrasyon.">
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={rel} margin={{ top: 8, right: 16, left: -8, bottom: 8 }}>
              <CartesianGrid stroke="#e6eaee" />
              <XAxis type="number" dataKey="x" domain={[0, 1]} tickFormatter={(v) => `%${Math.round(v * 100)}`} tick={{ fontSize: 11, fill: "#6b7682" }} />
              <YAxis domain={[0, 1]} tickFormatter={(v) => `%${Math.round(v * 100)}`} tick={{ fontSize: 11, fill: "#6b7682" }} />
              <Tooltip formatter={(v) => `%${(Number(v) * 100).toFixed(0)}`} labelFormatter={(v) => `Tahmin %${(Number(v) * 100).toFixed(0)}`} />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              <Line dataKey="ideal" name="Mükemmel" stroke="#b9c2cc" strokeDasharray="4 4" dot={false} connectNulls />
              <Line dataKey="raw" name="Ham" stroke="#f47230" strokeWidth={2} connectNulls dot={{ r: 3 }} />
              <Line dataKey="platt" name="Platt" stroke="#257de0" strokeWidth={2} connectNulls dot={{ r: 3 }} />
              <Line dataKey="iso" name="İzotonik" stroke="#00a383" strokeWidth={2} connectNulls dot={{ r: 3 }} />
            </LineChart>
          </ResponsiveContainer>
          <table className="tbl compact">
            <thead><tr><th>Yöntem</th><th className="num">ECE</th><th className="num">Brier</th><th className="num">Ort. tahmin</th><th /></tr></thead>
            <tbody>
              {(["raw", "platt", "iso"] as const).map((m) => (
                <tr key={m}>
                  <td>{{ raw: "Ham", platt: "Platt", iso: "İzotonik" }[m]}</td>
                  <td className="num">{fmtNum(metrics.calibration[m].ece, 3)}</td>
                  <td className="num">{fmtNum(metrics.calibration[m].brier, 3)}</td>
                  <td className="num">{fmtNum(metrics.calibration[m].meanPred, 3)}</td>
                  <td>{settings.calibration === m
                    ? <span className="badge res-ok"><i />Kullanımda</span>
                    : <button className="btn-link" onClick={() => setSettings({ calibration: m })}>Kullan</button>}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="fine">Gerçek uygunsuzluk oranı 0,157. ECE: tahminler eşit sayılı 10 kutuya ayrılarak hesaplanır. Kalibrasyon ZAPE-gruplu test-dışı tahminlerle öğrenilmiştir.</p>
        </Card>
        <Card title="Alarm bütçesi" subtitle="Laboratuvar en riskli görünen numunelerin belli bir oranına öncelik verirse gerçek uygunsuzlukların ne kadarı yakalanır?"
          actions={
            <select value={settings.alarmBudget} onChange={(e) => setSettings({ alarmBudget: Number(e.target.value) })}>
              {[5, 10, 15, 20, 30].map((b) => <option key={b} value={b}>Bütçe %{b}</option>)}
            </select>}>
          <table className="tbl">
            <thead><tr><th>Alt küme</th><th className="num">Alarm</th><th className="num">Yakalanan</th><th className="num">Yakalama oranı</th><th className="num">Alarm kesinliği</th><th className="num">Yalnız klor ile yakalama</th></tr></thead>
            <tbody>
              {budget.map((b) => (
                <tr key={b.name}>
                  <td>{b.name} <span className="muted">({b.pos}/{b.n})</span></td>
                  <td className="num">{b.k}</td>
                  <td className="num">{b.hit}</td>
                  <td className="num"><strong>{fmtPct(b.recall, 0)}</strong></td>
                  <td className="num">{fmtPct(b.precision, 0)}</td>
                  <td className="num">{fmtPct(b.clRecall, 0)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="fine">Bütçe her alt kümenin kendi içinde uygulanır. Hesap, tarihsel numunelerin test-dışı tahminleri üzerinden yapılır; yalnız klor sütununda en düşük klorlu numuneler önceliklendirilir (eksik klor 0,3 kabul edilir).</p>
        </Card>
      </div>
    </div>
  );
}
