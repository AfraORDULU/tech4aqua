import { useMemo, useState } from "react";
import { CartesianGrid, ReferenceLine, ResponsiveContainer, Scatter, ScatterChart, Tooltip, XAxis, YAxis, Legend } from "recharts";
import { useStore } from "../lib/store";
import { zoneStatuses } from "../lib/schedule";
import { memoryFeatures } from "../lib/features";
import { addDays, diffDays, fmtDate, toDay, fromDay } from "../lib/dates";
import { Card, Empty, fmtNum, fmtPct, KV, MUNI_LABEL, ResultBadge, shortZone, TypeTag } from "../components/ui";
import type { Page } from "../App";

export function Zones({ go, focus }: { go: (p: Page, arg?: string) => void; focus?: string }) {
  const { samplesAsOf, zones, settings } = useStore();
  const st = useMemo(() => zoneStatuses(samplesAsOf, settings.workDate), [samplesAsOf, settings.workDate]);
  const [q, setQ] = useState("");
  const [muni, setMuni] = useState("");
  const [kind, setKind] = useState("");
  const [sel, setSel] = useState<string>(focus ?? st.find((z) => z.isRoutineZone)?.zape ?? st[0]?.zape ?? "");

  const list = st.filter((z) =>
    (!q || z.zape.toLowerCase().includes(q.toLowerCase())) && (!muni || z.municipality === muni) &&
    (!kind || (kind === "rut" ? z.isRoutineZone : !z.isRoutineZone)));
  const z = st.find((x) => x.zape === sel);
  const info = zones.find((x) => x.zape === sel);
  const samples = samplesAsOf.filter((s) => s.zape === sel);
  const mem = sel ? memoryFeatures(samplesAsOf, sel, settings.workDate) : null;

  const pts = samples.filter((s) => s.chlorine != null).map((s) => ({
    t: toDay(s.date), cl: s.chlorine, y: s.y, inv: s.investigation, date: s.date,
  }));
  const groups = [
    { name: "Uygun · rutin", data: pts.filter((p) => p.y === 0 && !p.inv), fill: "#257de0", shape: "circle" as const },
    { name: "Uygun · soruşturma", data: pts.filter((p) => p.y === 0 && p.inv), fill: "#257de0", shape: "triangle" as const },
    { name: "Uygunsuz", data: pts.filter((p) => p.y === 1), fill: "#c62828", shape: "diamond" as const },
    { name: "Sonuç bekleniyor", data: pts.filter((p) => p.y === null), fill: "#9aa5b1", shape: "square" as const },
  ].filter((g) => g.data.length);

  const lastRoutine = [...samples].reverse().find((s) => !s.investigation);
  const nextRoutine = lastRoutine ? addDays(lastRoutine.date, settings.routineIntervalDays) : null;

  return (
    <div className="page">
      <div className="grid-zones">
        <Card title="Dağıtım bölgeleri" subtitle={`${list.length} bölge`}>
          <div className="filters col">
            <input placeholder="Bölge ara" value={q} onChange={(e) => setQ(e.target.value)} />
            <div className="filters">
              <select value={muni} onChange={(e) => setMuni(e.target.value)}>
                <option value="">Tüm belediyeler</option>
                {Object.entries(MUNI_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
              </select>
              <select value={kind} onChange={(e) => setKind(e.target.value)}>
                <option value="">Tüm bölgeler</option><option value="rut">Rutin izlenen</option><option value="inv">Yalnız soruşturma</option>
              </select>
            </div>
          </div>
          <ul className="zone-list">
            {list.map((x) => (
              <li key={x.zape} className={x.zape === sel ? "active" : ""} onClick={() => setSel(x.zape)}>
                <div className="zl-name">{shortZone(x.zape)}</div>
                <div className="zl-meta">
                  <span>{MUNI_LABEL[x.municipality]}</span><span>{x.n} numune</span>
                  {x.pos > 0 && <span className="zl-pos">{x.pos} uygunsuz</span>}
                  {x.openFollowUp && <span className="zl-open">takip açık</span>}
                </div>
              </li>
            ))}
          </ul>
        </Card>

        {z ? (
          <div className="stack">
            <Card title={shortZone(z.zape)} subtitle={`${MUNI_LABEL[z.municipality]} · ${z.isRoutineZone ? "Rutin izleme bölgesi" : "Yalnız soruşturma numunesi alınmış bölge"}`}
              actions={<button className="btn btn-sm" onClick={() => go("new")}>Bu bölgeye numune gir</button>}>
              <div className="grid-3">
                <KV rows={[
                  ["Toplam numune", `${z.n} (${z.routine} rutin, ${z.investigation} soruşturma)`],
                  ["Uygunsuz sonuç", `${z.pos}`],
                  ["Son numune", fmtDate(z.lastDate)],
                  ["Son sonuç", <ResultBadge y={z.lastY} />],
                ]} />
                <KV rows={[
                  ["Depo hacmi", info?.volume == null ? "—" : `${fmtNum(info.volume, 0)} m³`],
                  ["Hizmet verilen nüfus", info?.population == null ? "—" : fmtNum(info.population, 0)],
                  ["Laboratuvar(lar)", [...new Set(samples.map((s) => s.lab).filter(Boolean))].join(", ") || "kayıtlı değil"],
                ]} />
                <KV rows={[
                  ["Bellek durumu (bugün)", mem && mem.HIST_N > 0 ? `Ilık · ${mem.HIST_N} bilinen sonuç` : "Soğuk · bilinen sonuç yok"],
                  ["Geçmiş uygunsuzluk oranı", mem ? fmtPct(mem.HIST_POS_RATE) : "—"],
                  ["Sonraki rutin numune", nextRoutine
                    ? <span className={diffDays(nextRoutine, settings.workDate) < 0 ? "txt-bad" : ""}>{fmtDate(nextRoutine)}
                      {diffDays(nextRoutine, settings.workDate) < 0 && ` (${-diffDays(nextRoutine, settings.workDate)} gün gecikmiş)`}</span>
                    : "rutin plan yok"],
                  ["Takip numunesi", z.openFollowUp ? <span className="txt-bad">Gerekli — son sonuç uygunsuz</span> : "Gerekmiyor"],
                ]} />
              </div>
            </Card>
            <Card title="Serbest klor ve sonuçlar" subtitle="Her nokta bir numune. Kesikli çizgi: kurum klor alt sınırı.">
              {pts.length ? (
                <ResponsiveContainer width="100%" height={260}>
                  <ScatterChart margin={{ top: 8, right: 16, left: -8, bottom: 0 }}>
                    <CartesianGrid stroke="#e6eaee" />
                    <XAxis type="number" dataKey="t" domain={["dataMin - 30", "dataMax + 30"]} tickFormatter={(v) => fromDay(v).slice(0, 7)}
                      tick={{ fontSize: 11, fill: "#6b7682" }} />
                    <YAxis type="number" dataKey="cl" unit=" mg/L" tick={{ fontSize: 11, fill: "#6b7682" }} width={70} />
                    <ReferenceLine y={settings.chlorineMin} stroke="#9aa5b1" strokeDasharray="4 4" />
                    <Tooltip formatter={(v, n) => (n === "t" ? fromDay(Number(v)) : `${Number(v).toFixed(2)} mg/L`)}
                      labelFormatter={() => ""} />
                    <Legend wrapperStyle={{ fontSize: 12 }} />
                    {groups.map((g) => <Scatter key={g.name} name={g.name} data={g.data} fill={g.fill} shape={g.shape} />)}
                  </ScatterChart>
                </ResponsiveContainer>
              ) : <Empty>Bu bölgede klor ölçümü yok.</Empty>}
            </Card>
            <Card title="Numune geçmişi" subtitle={`${samples.length} numune, en yeniden eskiye`}>
              <div className="scroll-box">
              <table className="tbl compact">
                <thead><tr><th>Tarih</th><th>Tür</th><th>Laboratuvar</th><th className="num">Klor</th><th className="num">Koliform</th><th>Sonuç</th><th className="num">Önceki numuneden</th></tr></thead>
                <tbody>
                  {[...samples].reverse().map((s, i, arr) => (
                    <tr key={s.id} className="clickable" onClick={() => go("archive", s.id)}>
                      <td>{fmtDate(s.date)}</td>
                      <td><TypeTag investigation={s.investigation} control={s.control} /></td>
                      <td className="ellipsis" title={s.lab ?? ""}>{s.lab ?? "—"}</td>
                      <td className="num">{fmtNum(s.chlorine)}</td>
                      <td className="num">{s.coliform == null ? "—" : fmtNum(s.coliform, 0)}</td>
                      <td><ResultBadge y={s.y} /></td>
                      <td className="num">{i < arr.length - 1 ? `${diffDays(s.date, arr[i + 1].date)} gün` : "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              </div>
            </Card>
          </div>
        ) : <Card><Empty>Bölge seçin.</Empty></Card>}
      </div>
    </div>
  );
}
