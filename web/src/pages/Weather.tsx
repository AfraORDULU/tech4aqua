import { useMemo, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useStore } from "../lib/store";
import { addDays, fmtDate, fromDay, toDay } from "../lib/dates";
import { weatherFeatures } from "../lib/features";
import { Card, fmtNum, Kpi, MUNI_LABEL, Notice } from "../components/ui";

export function Weather() {
  const { weather, weatherIdx, settings, extendWeather } = useStore();
  const [muni, setMuni] = useState("CHAVES");
  const [span, setSpan] = useState(90);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ tone: "info" | "bad"; text: string } | null>(null);
  const w = weather[muni];
  const end = settings.workDate;
  const startDay = toDay(w.start);
  const lastIdx = (() => { let i = w.rain.length - 1; while (i >= 0 && w.rain[i] == null) i--; return i; })();
  const lastDate = fromDay(startDay + lastIdx);

  const data = useMemo(() => {
    const out = [];
    for (let d = toDay(end) - span + 1; d <= toDay(end); d++) {
      const i = d - startDay;
      out.push({ date: fromDay(d), rain: w.rain[i] ?? null, tmax: w.tmax[i] ?? null, tmean: w.tmean[i] ?? null });
    }
    return out;
  }, [w, end, span, startDay]);
  const f = weatherFeatures(weatherIdx, muni, end);
  const missing = data.filter((d) => d.rain == null).length;

  async function refresh() {
    setBusy(true); setMsg(null);
    try {
      const from = addDays(lastDate, 1);
      const to = settings.workDate;
      if (from > to) { setMsg({ tone: "info", text: "Seçili çalışma tarihine kadar veri zaten mevcut." }); return; }
      const url = `https://archive-api.open-meteo.com/v1/archive?latitude=${w.lat}&longitude=${w.lon}&start_date=${from}&end_date=${to}` +
        `&daily=precipitation_sum,temperature_2m_max,temperature_2m_mean&timezone=Europe%2FLisbon`;
      const r = await fetch(url);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const j = await r.json();
      const ds = j.daily;
      if (!ds?.time?.length) throw new Error("boş yanıt");
      extendWeather(muni, ds.time[0], ds.precipitation_sum, ds.temperature_2m_max, ds.temperature_2m_mean);
      setMsg({ tone: "info", text: `${ds.time.length} günlük veri eklendi (${fmtDate(ds.time[0])} – ${fmtDate(ds.time[ds.time.length - 1])}).` });
    } catch (e) {
      setMsg({ tone: "bad", text: `Open-Meteo arşivine ulaşılamadı (${String(e)}). İnternet bağlantısını kontrol edin.` });
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="page">
      <Card title="Hava durumu" subtitle={`Open-Meteo geçmiş hava arşivi (ERA5 tabanlı) · istasyon noktası ${w.lat.toFixed(3)}, ${w.lon.toFixed(3)} · ${w.elevation} m`}
        actions={
          <div className="filters">
            <select value={muni} onChange={(e) => setMuni(e.target.value)}>
              {Object.entries(MUNI_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
            <select value={span} onChange={(e) => setSpan(Number(e.target.value))}>
              <option value={30}>Son 30 gün</option><option value={90}>Son 90 gün</option><option value={365}>Son 365 gün</option>
            </select>
            <button className="btn btn-sm btn-secondary" onClick={refresh} disabled={busy}>{busy ? "İndiriliyor…" : "Open-Meteo'dan güncelle"}</button>
          </div>}>
        <p className="muted small">Kayıtlı veri {fmtDate(w.start)} – {fmtDate(lastDate)}. Model, numune günü D için yalnızca D−1 ve önceki günleri kullanır.</p>
        {missing > 0 && <Notice tone="warn">Seçili aralıkta {missing} gün için hava verisi yok. Bu günlerdeki numunelerde hava özellikleri eksik kabul edilir; “Open-Meteo'dan güncelle” ile tamamlayabilirsiniz.</Notice>}
        {msg && <Notice tone={msg.tone}>{msg.text}</Notice>}
      </Card>

      <div className="kpis">
        <Kpi label="Son 3 gün yağış" value={`${fmtNum(f.RAIN_3D, 1)} mm`} note={`${fmtDate(end)} için`} />
        <Kpi label="Son 7 gün yağış" value={`${fmtNum(f.RAIN_7D, 1)} mm`} note={`${fmtNum(f.WET_DAYS_7D, 0)} yağışlı gün`} />
        <Kpi label="Son 14 gün yağış" value={`${fmtNum(f.RAIN_14D, 1)} mm`} />
        <Kpi label="Son yağıştan bu yana" value={`${fmtNum(f.DAYS_SINCE_RAIN, 0)} gün`} note="≥ 1 mm" />
        <Kpi label="7 gün ort. sıcaklık" value={`${fmtNum(f.TMEAN_7D, 1)} °C`} />
      </div>

      <Card title="Günlük yağış" subtitle="mm / gün">
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={data} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
            <CartesianGrid vertical={false} stroke="#e6eaee" />
            <XAxis dataKey="date" tick={{ fontSize: 11, fill: "#6b7682" }} minTickGap={40} tickFormatter={(d) => d.slice(5)} />
            <YAxis tick={{ fontSize: 11, fill: "#6b7682" }} />
            <Tooltip labelFormatter={(d) => fmtDate(String(d))} formatter={(v) => `${v} mm`} />
            <Bar dataKey="rain" name="Yağış" fill="#257de0" radius={[2, 2, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </Card>
      <Card title="Sıcaklık" subtitle="°C">
        <ResponsiveContainer width="100%" height={220}>
          <LineChart data={data} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
            <CartesianGrid vertical={false} stroke="#e6eaee" />
            <XAxis dataKey="date" tick={{ fontSize: 11, fill: "#6b7682" }} minTickGap={40} tickFormatter={(d) => d.slice(5)} />
            <YAxis tick={{ fontSize: 11, fill: "#6b7682" }} />
            <Tooltip labelFormatter={(d) => fmtDate(String(d))} formatter={(v) => `${v} °C`} />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Line dataKey="tmax" name="En yüksek" stroke="#f47230" strokeWidth={2} dot={false} connectNulls={false} />
            <Line dataKey="tmean" name="Ortalama" stroke="#00a383" strokeWidth={2} dot={false} connectNulls={false} />
          </LineChart>
        </ResponsiveContainer>
      </Card>
    </div>
  );
}
