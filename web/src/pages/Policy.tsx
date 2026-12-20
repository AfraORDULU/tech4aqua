import type { ChangeEvent } from "react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useStore, DEFAULT_SETTINGS } from "../lib/store";
import type { GapStats } from "../lib/types";
import { Card, Field, fmtNum, fmtPct, Kpi, Notice } from "../components/ui";

function gapNote(g: GapStats) {
  return `çeyrekler ${fmtNum(g.q25, 0)}–${fmtNum(g.q75, 0)} gün · ≤14 gün ${fmtPct(g.le14, 0)}`;
}

export function Policy() {
  const { metrics, settings, setSettings, resetSettings } = useStore();
  const p = metrics.policy;
  const years = p.byYear.map((r) => ({ ...r, CR1: r.CR1 ?? 0, CR2: r.CR2 ?? 0, CI: r.CI ?? 0, INV: r.INV ?? 0 }));
  const num = (k: keyof typeof settings) => (e: ChangeEvent<HTMLInputElement>) => {
    const v = Number(e.target.value.replace(",", "."));
    if (!Number.isNaN(v)) setSettings({ [k]: v } as never);
  };

  return (
    <div className="page">
      <Card title="Gözlenen numune alma politikası" subtitle="Tarihsel kayıtlardan hesaplanmıştır (2008–2025, 522 numune).">
        <div className="kpis inner">
          <Kpi label="Rutin numune aralığı (medyan)" value={`${fmtNum(p.routineGap.median, 0)} gün`} note={gapNote(p.routineGap)} />
          <Kpi label="Soruşturma numunesi aralığı" value={`${fmtNum(p.investigationGap.median, 0)} gün`} note={gapNote(p.investigationGap)} />
          <Kpi label="Uygunsuz sonuçtan sonraki numune" value={`${fmtNum(p.afterPositiveGap.median, 0)} gün`} note={gapNote(p.afterPositiveGap)} />
          <Kpi label="Rutin izlenen bölge" value="7 / 72" note="diğer 65 bölgede yalnız soruşturma" />
        </div>
      </Card>

      <Card title="Yıllara göre kontrol türü" subtitle="CR1, CR2: rutin kontrol programları · CI: denetim kontrolü · Soruşturma: bir sorun şüphesiyle alınan ek numune">
        <ResponsiveContainer width="100%" height={260}>
          <BarChart data={years} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
            <CartesianGrid vertical={false} stroke="#e6eaee" />
            <XAxis dataKey="year" tick={{ fontSize: 11, fill: "#6b7682" }} />
            <YAxis tick={{ fontSize: 11, fill: "#6b7682" }} />
            <Tooltip />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Bar dataKey="CR1" stackId="a" fill="#257de0" stroke="#fff" />
            <Bar dataKey="CR2" stackId="a" fill="#7fb2ee" stroke="#fff" />
            <Bar dataKey="CI" stackId="a" fill="#00a383" stroke="#fff" />
            <Bar dataKey="INV" name="Soruşturma" stackId="a" fill="#f47230" stroke="#fff" radius={[3, 3, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </Card>

      <div className="grid-2">
        <Card title="Politika ve model ilişkisi" subtitle="Araştırmanın bulguları">
          <ul className="bullets">
            <li>Soruşturma numunelerinin uygunsuzluk oranı (%43,2) rutin numunelerin (%6,4) yaklaşık 7 katıdır.</li>
            <li>Örnekleme davranışı bilgileri (numune sayısı, sıklığı, son numuneden geçen süre) numunenin soruşturma olduğunu ROC-AUC 0,99 ile ele verir; model bu bilgiyi kısmen bir kestirme olarak kullanabilir.</li>
            <li>2024'te 42 soruşturma numunesinin yalnızca 2'si uygunsuz çıkmıştır (geniş tarama). Önceki yıllarla eğitilen modeller bu yıl rastgeleden kötü sıralama yapmış, yalnız klor kuralı etkilenmemiştir.</li>
            <li>Bu nedenle numune alma politikası değiştiğinde model ve kalibrasyon yeniden değerlendirilmelidir.</li>
          </ul>
        </Card>
        <Card title="Kurum kuralları" subtitle="Planlama ve öneriler bu değerlerle çalışır. Tarayıcıda saklanır."
          actions={<button className="btn-link" onClick={resetSettings}>Varsayılana dön</button>}>
          <div className="form">
            <div className="form-row">
              <Field label="Rutin numune aralığı (gün)" hint={`Gözlenen medyan ${fmtNum(p.routineGap.median, 0)} gün`}>
                <input type="number" min={7} max={365} value={settings.routineIntervalDays} onChange={num("routineIntervalDays")} />
              </Field>
              <Field label="Uygunsuz sonuç sonrası takip (gün)" hint={`Varsayılan ${DEFAULT_SETTINGS.followUpDays}; gözlenen medyan ${fmtNum(p.afterPositiveGap.median, 0)} gün`}>
                <input type="number" min={1} max={120} value={settings.followUpDays} onChange={num("followUpDays")} />
              </Field>
            </div>
            <div className="form-row">
              <Field label="Serbest klor alt sınırı (mg/L)">
                <input type="number" step={0.05} min={0} max={2} value={settings.chlorineMin} onChange={num("chlorineMin")} />
              </Field>
              <Field label="Yaklaşan iş penceresi (gün)">
                <input type="number" min={1} max={90} value={settings.dueSoonDays} onChange={num("dueSoonDays")} />
              </Field>
            </div>
            <div className="form-row">
              <Field label="Alarm bütçesi" hint="Laboratuvarın öncelikli inceleyebileceği numune oranı">
                <select value={settings.alarmBudget} onChange={(e) => setSettings({ alarmBudget: Number(e.target.value) })}>
                  {[5, 10, 15, 20, 30].map((b) => <option key={b} value={b}>%{b}</option>)}
                </select>
              </Field>
              <Field label="Olasılık gösterimi">
                <select value={settings.calibration} onChange={(e) => setSettings({ calibration: e.target.value as typeof settings.calibration })}>
                  <option value="platt">Platt kalibrasyonu</option><option value="iso">İzotonik kalibrasyon</option><option value="raw">Ham model çıktısı</option>
                </select>
              </Field>
            </div>
            <Notice>Takip süresi ve klor alt sınırı kurum tarafından belirlenecek değerlerdir; varsayılanlar örnek olarak verilmiştir.</Notice>
          </div>
        </Card>
      </div>
    </div>
  );
}
