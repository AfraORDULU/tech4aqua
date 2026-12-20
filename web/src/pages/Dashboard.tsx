import { useMemo } from "react";
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useStore } from "../lib/store";
import { addDays, fmtDate, yearOf } from "../lib/dates";
import { buildTasks, STATUS_LABEL, TASK_LABEL, zoneStatuses } from "../lib/schedule";
import { riskLevel } from "../lib/model";
import { Card, fmtNum, fmtPct, Kpi, MUNI_LABEL, ResultBadge, RiskBadge, shortZone, TypeTag } from "../components/ui";
import type { Page } from "../App";

const C = { rut: "#257de0", inv: "#f47230", ink: "#1b2733", grid: "#e6eaee", muted: "#6b7682" };

export function Dashboard({ go }: { go: (p: Page, arg?: string) => void }) {
  const { samplesAsOf, settings, model, metrics } = useStore();
  const today = settings.workDate;
  const last365 = samplesAsOf.filter((s) => s.date > addDays(today, -365));
  const known365 = last365.filter((s) => s.y !== null);
  const pos365 = known365.filter((s) => s.y === 1).length;
  const zs = useMemo(() => zoneStatuses(samplesAsOf, settings.workDate), [samplesAsOf, settings.workDate]);
  const tasks = useMemo(() => buildTasks(samplesAsOf, settings), [samplesAsOf, settings]);
  const pending = samplesAsOf.filter((s) => s.y === null).length;
  const cl = last365.map((s) => s.chlorine).filter((v): v is number => v != null);
  const clMean = cl.length ? cl.reduce((a, b) => a + b, 0) / cl.length : null;

  const yearly = useMemo(() => {
    const m = new Map<number, { year: number; rutin: number; sorusturma: number; n: number; pos: number }>();
    for (const s of samplesAsOf) {
      const y = yearOf(s.date);
      if (!m.has(y)) m.set(y, { year: y, rutin: 0, sorusturma: 0, n: 0, pos: 0 });
      const r = m.get(y)!;
      if (s.investigation) r.sorusturma++; else r.rutin++;
      if (s.y !== null) { r.n++; r.pos += s.y; }
    }
    return [...m.values()].sort((a, b) => a.year - b.year).map((r) => ({ ...r, oran: r.n ? (r.pos / r.n) * 100 : null }));
  }, [samplesAsOf]);

  const muni = useMemo(() => {
    return ["CHAVES", "MONTALEGRE", "BOTICAS"].map((m) => {
      const list = samplesAsOf.filter((s) => s.municipality === m);
      const known = list.filter((s) => s.y !== null);
      const cls = list.map((s) => s.chlorine).filter((v): v is number => v != null).sort((a, b) => a - b);
      const static_ = metrics.municipalities.find((x) => x.municipality === m);
      return {
        m, n: list.length, inv: list.filter((s) => s.investigation).length,
        zones: new Set(list.map((s) => s.zape)).size,
        rate: known.length ? known.filter((s) => s.y === 1).length / known.length : null,
        clMed: cls.length ? cls[Math.floor(cls.length / 2)] : null,
        labs: new Set(list.map((s) => s.lab).filter(Boolean)).size,
        last: list.length ? list[list.length - 1].date : null,
        roc: static_?.rocAuc ?? null,
      };
    });
  }, [samplesAsOf, metrics]);

  const recent = [...samplesAsOf].reverse().slice(0, 8);
  const overdue = tasks.filter((t) => t.status === "gecikmis");
  const soon = tasks.filter((t) => t.status === "yaklasan");

  return (
    <div className="page">
      <div className="kpis">
        <Kpi label="Son 365 gün numune" value={last365.length} note={`${last365.filter((s) => s.investigation).length} soruşturma`} />
        <Kpi label="Uygunsuz sonuç (365 gün)" value={pos365} tone={pos365 ? "bad" : "ok"}
          note={known365.length ? `${fmtPct(pos365 / known365.length)} oran` : "sonuç yok"} />
        <Kpi label="Açık takip gerektiren bölge" value={zs.filter((z) => z.openFollowUp).length} tone={zs.some((z) => z.openFollowUp) ? "warn" : "ok"}
          note="son sonucu uygunsuz olan bölgeler" />
        <Kpi label="Laboratuvarda bekleyen" value={pending} note="sonucu girilmemiş kayıt" />
        <Kpi label="Ortalama serbest klor" value={clMean == null ? "—" : `${fmtNum(clMean)} mg/L`} note="son 365 gün" />
      </div>

      <div className="grid-2">
        <Card title="Yıllara göre numune türü" subtitle={`${fmtDate(today)} itibarıyla, kayıtlı tüm numuneler`}>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={yearly} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
              <CartesianGrid vertical={false} stroke={C.grid} />
              <XAxis dataKey="year" tick={{ fontSize: 11, fill: C.muted }} tickLine={false} axisLine={{ stroke: C.grid }} />
              <YAxis tick={{ fontSize: 11, fill: C.muted }} tickLine={false} axisLine={false} />
              <Tooltip cursor={{ fill: "#f1f4f7" }} />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              <Bar dataKey="rutin" name="Rutin" stackId="a" fill={C.rut} stroke="#fff" strokeWidth={1} />
              <Bar dataKey="sorusturma" name="Soruşturma" stackId="a" fill={C.inv} stroke="#fff" strokeWidth={1} radius={[3, 3, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </Card>
        <Card title="Yıllık uygunsuzluk oranı" subtitle="Sonucu bilinen numuneler; soruşturma payı arttıkça oran yükselir">
          <ResponsiveContainer width="100%" height={240}>
            <LineChart data={yearly} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
              <CartesianGrid vertical={false} stroke={C.grid} />
              <XAxis dataKey="year" tick={{ fontSize: 11, fill: C.muted }} tickLine={false} axisLine={{ stroke: C.grid }} />
              <YAxis unit="%" tick={{ fontSize: 11, fill: C.muted }} tickLine={false} axisLine={false} />
              <Tooltip formatter={(v) => `%${Number(v).toFixed(1)}`} />
              <Line dataKey="oran" name="Uygunsuzluk" stroke={C.ink} strokeWidth={2} dot={{ r: 3 }} connectNulls />
            </LineChart>
          </ResponsiveContainer>
        </Card>
      </div>

      <Card title="Belediye karşılaştırması" subtitle="Çalışma tarihine kadar kayıtlı numuneler. Model başarısı: ZAPE-gruplu test-dışı ROC-AUC.">
        <table className="tbl">
          <thead>
            <tr><th>Belediye</th><th className="num">Numune</th><th className="num">Soruşturma</th><th className="num">Bölge</th>
              <th className="num">Uygunsuzluk</th><th className="num">Klor medyanı</th><th className="num">Laboratuvar</th>
              <th>Son numune</th><th className="num">Model ROC-AUC</th></tr>
          </thead>
          <tbody>
            {muni.map((r) => (
              <tr key={r.m}>
                <td><strong>{MUNI_LABEL[r.m]}</strong></td>
                <td className="num">{r.n}</td><td className="num">{r.inv}</td><td className="num">{r.zones}</td>
                <td className="num">{fmtPct(r.rate)}</td><td className="num">{r.clMed == null ? "—" : `${fmtNum(r.clMed)} mg/L`}</td>
                <td className="num">{r.labs || "—"}</td><td>{fmtDate(r.last)}</td>
                <td className="num">{r.roc == null ? <span className="muted">hesaplanamaz¹</span> : fmtNum(r.roc)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="fine">¹ Boticas'ta veri setinde uygunsuz sonuç bulunmadığı için ayırt etme başarısı hesaplanamaz. Soruşturma numunelerinin tamamı Chaves'tedir.</p>
      </Card>

      <div className="grid-2">
        <Card title="Son numuneler" actions={<button className="btn-link" onClick={() => go("archive")}>Tümü</button>}>
          <table className="tbl compact">
            <thead><tr><th>Tarih</th><th>Bölge</th><th>Tür</th><th className="num">Klor</th><th>Sonuç</th><th>Risk</th></tr></thead>
            <tbody>
              {recent.map((s) => {
                const raw = s.source === "dataset" ? s.risk?.raw : s.prediction?.raw;
                return (
                  <tr key={s.id} className="clickable" onClick={() => go("archive", s.id)}>
                    <td>{fmtDate(s.date)}</td>
                    <td title={s.zape}>{shortZone(s.zape)}</td>
                    <td><TypeTag investigation={s.investigation} control={s.control} /></td>
                    <td className="num">{fmtNum(s.chlorine)}</td>
                    <td><ResultBadge y={s.y} /></td>
                    <td>{raw == null ? "—" : <RiskBadge level={riskLevel(model, raw)} />}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </Card>
        <Card title="Planlama özeti" subtitle={`${overdue.length} gecikmiş, ${soon.length} yaklaşan iş`}
          actions={<button className="btn-link" onClick={() => go("schedule")}>Planlama</button>}>
          <table className="tbl compact">
            <thead><tr><th>Durum</th><th>İş</th><th>Bölge</th><th>Termin</th></tr></thead>
            <tbody>
              {[...overdue, ...soon].slice(0, 8).map((t, i) => (
                <tr key={i}>
                  <td><span className={`badge st-${t.status}`}><i />{STATUS_LABEL[t.status]}</span></td>
                  <td>{TASK_LABEL[t.kind]}</td>
                  <td title={t.zape}>{shortZone(t.zape)}</td>
                  <td>{fmtDate(t.due)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      </div>
    </div>
  );
}
