import { useEffect, useMemo, useState } from "react";
import { useStore } from "../lib/store";
import type { Sample } from "../lib/types";
import { fmtDate, yearOf } from "../lib/dates";
import { memoryFeatures, weatherFeatures } from "../lib/features";
import { riskLevel } from "../lib/model";
import { Card, CONTROL_LABEL, Empty, fmtNum, fmtPct, KV, MUNI_LABEL, Notice, ResultBadge, RiskBadge, shortZone, TypeTag } from "../components/ui";
import { RiskPanel } from "../components/RiskPanel";

const PAGE = 25;

export function Archive({ focus }: { focus?: string }) {
  const { samplesAsOf, model, settings } = useStore();
  const [q, setQ] = useState("");
  const [muni, setMuni] = useState("");
  const [type, setType] = useState("");
  const [res, setRes] = useState("");
  const [year, setYear] = useState("");
  const [src, setSrc] = useState("");
  const [page, setPage] = useState(0);
  const [sel, setSel] = useState<string | null>(focus ?? null);
  useEffect(() => { if (focus) setSel(focus); }, [focus]);

  const years = useMemo(() => [...new Set(samplesAsOf.map((s) => yearOf(s.date)))].sort((a, b) => b - a), [samplesAsOf]);
  const rows = useMemo(() => {
    const qq = q.trim().toLowerCase();
    return [...samplesAsOf].reverse().filter((s) =>
      (!qq || s.zape.toLowerCase().includes(qq) || s.id.toLowerCase().includes(qq) || (s.sampler ?? "").toLowerCase().includes(qq)) &&
      (!muni || s.municipality === muni) &&
      (!type || (type === "INV" ? s.investigation : !s.investigation)) &&
      (!res || (res === "1" ? s.y === 1 : res === "0" ? s.y === 0 : s.y === null)) &&
      (!year || yearOf(s.date) === Number(year)) &&
      (!src || s.source === src));
  }, [samplesAsOf, q, muni, type, res, year, src]);
  useEffect(() => setPage(0), [q, muni, type, res, year, src]);

  const selected = samplesAsOf.find((s) => s.id === sel) ?? null;
  const pages = Math.max(1, Math.ceil(rows.length / PAGE));
  const view = rows.slice(page * PAGE, page * PAGE + PAGE);
  const pos = rows.filter((s) => s.y === 1).length;

  return (
    <div className="page">
      <Card title="Numune arşivi" subtitle={`${rows.length} kayıt · ${pos} uygunsuz · ${fmtDate(settings.workDate)} itibarıyla`}>
        <div className="filters">
          <input placeholder="Bölge, numune no veya personel ara" value={q} onChange={(e) => setQ(e.target.value)} />
          <select value={muni} onChange={(e) => setMuni(e.target.value)}>
            <option value="">Tüm belediyeler</option>
            {Object.entries(MUNI_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
          <select value={type} onChange={(e) => setType(e.target.value)}>
            <option value="">Tüm türler</option><option value="RUT">Rutin</option><option value="INV">Soruşturma</option>
          </select>
          <select value={res} onChange={(e) => setRes(e.target.value)}>
            <option value="">Tüm sonuçlar</option><option value="1">Uygunsuz</option><option value="0">Uygun</option><option value="p">Bekleyen</option>
          </select>
          <select value={year} onChange={(e) => setYear(e.target.value)}>
            <option value="">Tüm yıllar</option>{years.map((y) => <option key={y}>{y}</option>)}
          </select>
          <select value={src} onChange={(e) => setSrc(e.target.value)}>
            <option value="">Tüm kaynaklar</option><option value="dataset">Tarihsel veri</option><option value="user">Sistem kaydı</option>
          </select>
        </div>
        <table className="tbl">
          <thead>
            <tr><th>Numune no</th><th>Tarih</th><th>Bölge</th><th>Belediye</th><th>Kontrol</th><th>Laboratuvar</th>
              <th>Numuneyi alan</th><th className="num">Klor (mg/L)</th><th className="num">Koliform</th><th>Sonuç</th><th>Risk</th></tr>
          </thead>
          <tbody>
            {view.map((s) => {
              const raw = s.source === "dataset" ? s.risk?.raw : s.prediction?.raw;
              return (
                <tr key={s.id} className={`clickable ${sel === s.id ? "active" : ""}`} onClick={() => setSel(s.id)}>
                  <td className="mono">{s.id}</td>
                  <td>{fmtDate(s.date)}</td>
                  <td title={s.zape}>{shortZone(s.zape)}</td>
                  <td>{MUNI_LABEL[s.municipality] ?? s.municipality}</td>
                  <td><TypeTag investigation={s.investigation} control={s.control} /></td>
                  <td className="ellipsis" title={s.lab ?? ""}>{s.lab ?? <span className="muted">kayıtlı değil</span>}</td>
                  <td>{s.sampler ?? <span className="muted">kayıtlı değil</span>}</td>
                  <td className="num">{fmtNum(s.chlorine)}</td>
                  <td className="num">{s.coliform == null ? "—" : fmtNum(s.coliform, 0)}</td>
                  <td><ResultBadge y={s.y} /></td>
                  <td>{raw == null ? "—" : <RiskBadge level={riskLevel(model, raw)} />}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        {!view.length && <Empty>Filtrelere uyan kayıt yok.</Empty>}
        <div className="pager">
          <button className="btn-ghost" disabled={page === 0} onClick={() => setPage(page - 1)}>Önceki</button>
          <span>Sayfa {page + 1} / {pages}</span>
          <button className="btn-ghost" disabled={page >= pages - 1} onClick={() => setPage(page + 1)}>Sonraki</button>
        </div>
        <p className="fine">Tarihsel kayıtlarda risk, ZAPE-gruplu çapraz doğrulamanın test-dışı tahminidir (model o bölgeyi eğitimde görmeden). Tarihsel veri setinde numuneyi alan personel bilgisi bulunmaz.</p>
      </Card>
      {selected && <Detail s={selected} onClose={() => setSel(null)} />}
    </div>
  );
}

function Detail({ s, onClose }: { s: Sample; onClose: () => void }) {
  const { samplesAsOf, weatherIdx, model, settings, updateSample, deleteSample } = useStore();
  const [col, setCol] = useState("");
  const [rdate, setRdate] = useState(settings.workDate);
  const w = weatherFeatures(weatherIdx, s.municipality, s.date);
  const mem = memoryFeatures(samplesAsOf.filter((x) => x.id !== s.id), s.zape, s.date);
  const prob = s.source === "dataset" ? s.risk?.[settings.calibration] : s.prediction?.calibrated[settings.calibration];

  function saveResult() {
    const v = Number(col.replace(",", "."));
    if (Number.isNaN(v) || v < 0) return;
    updateSample(s.id, { coliform: v, y: v > 0 ? 1 : 0, resultDate: rdate });
  }

  return (
    <div className="drawer-backdrop" onClick={onClose}>
      <aside className="drawer" onClick={(e) => e.stopPropagation()}>
        <header className="drawer-head">
          <div>
            <div className="mono muted">{s.id}</div>
            <h2>{shortZone(s.zape)}</h2>
            <div className="muted">{MUNI_LABEL[s.municipality]} · {fmtDate(s.date)}</div>
          </div>
          <button className="btn-ghost" onClick={onClose}>Kapat</button>
        </header>
        <div className="drawer-body">
          <KV rows={[
            ["Kontrol türü", CONTROL_LABEL[s.control]],
            ["Laboratuvar", s.lab ?? "kayıtlı değil"],
            ["Numuneyi alan", s.sampler ?? "kayıtlı değil"],
            ["Serbest klor", s.chlorine == null ? "ölçülmemiş" : `${fmtNum(s.chlorine)} mg/L`],
            ["Koliform sonucu", s.coliform == null ? "bekleniyor" : `${fmtNum(s.coliform, 0)} / 100 mL${s.coliformRaw && s.coliformRaw.startsWith("<") ? ` (laboratuvar: ${s.coliformRaw})` : ""}`],
            ["Sonuç", <ResultBadge y={s.y} />],
            ["Kayıt kaynağı", s.source === "dataset" ? "Tarihsel veri seti" : `Sistem kaydı · ${s.createdAt ? fmtDate(s.createdAt.slice(0, 10)) : ""}`],
            ...(s.notes ? [["Not", s.notes] as [string, string]] : []),
          ]} />

          {s.source === "user" && s.y === null && (
            <div className="result-entry">
              <h4 className="sub-h">Laboratuvar sonucunu gir</h4>
              <div className="form-row">
                <label className="field"><span className="field-label">Koliform (sayı / 100 mL)</span>
                  <input inputMode="decimal" value={col} onChange={(e) => setCol(e.target.value)} placeholder="0 = tespit edilmedi" /></label>
                <label className="field"><span className="field-label">Sonuç tarihi</span>
                  <input type="date" value={rdate} onChange={(e) => setRdate(e.target.value)} /></label>
              </div>
              <button className="btn" onClick={saveResult} disabled={col.trim() === ""}>Sonucu kaydet</button>
              <p className="fine">Sonuç girildiğinde bu numune, 2 günlük laboratuvar gecikmesi sonrasında bölge belleğine katılır.</p>
            </div>
          )}

          {s.source === "user" && s.prediction
            ? <><h4 className="sub-h">Kayıt anındaki risk değerlendirmesi</h4><RiskPanel p={s.prediction} investigation={s.investigation} chlorine={s.chlorine} /></>
            : (
              <>
                <h4 className="sub-h">Test-dışı risk tahmini</h4>
                <div className="risk-inline">
                  <span className="risk-prob sm">{fmtPct(prob ?? null, 0)}</span>
                  {s.risk && <RiskBadge level={riskLevel(model, s.risk.raw)} />}
                  <span className="muted">ZAPE-gruplu doğrulama; model bu bölgeyi eğitimde görmedi.</span>
                </div>
              </>
            )}

          <div className="grid-2 tight">
            <div>
              <h4 className="sub-h">Numuneden önceki hava ({MUNI_LABEL[s.municipality]})</h4>
              <KV rows={[
                ["Son 3 / 7 / 14 gün yağış", `${fmtNum(w.RAIN_3D, 1)} / ${fmtNum(w.RAIN_7D, 1)} / ${fmtNum(w.RAIN_14D, 1)} mm`],
                ["Son 7 günde yağışlı gün", fmtNum(w.WET_DAYS_7D, 0)],
                ["Son yağıştan bu yana", `${fmtNum(w.DAYS_SINCE_RAIN, 0)} gün`],
                ["Son 7 gün ortalama sıcaklık", `${fmtNum(w.TMEAN_7D, 1)} °C`],
              ]} />
            </div>
            <div>
              <h4 className="sub-h">Bölge belleği (numune anında)</h4>
              <KV rows={[
                ["Bilinen geçmiş sonuç", fmtNum(mem.HIST_N, 0)],
                ["Geçmiş uygunsuzluk oranı", fmtPct(mem.HIST_POS_RATE)],
                ["Son bilinen sonuç", Number.isNaN(mem.HIST_LAST_POS) ? "—" : mem.HIST_LAST_POS ? "Uygunsuz" : "Uygun"],
                ["Son numuneden bu yana", Number.isNaN(mem.HIST_DAYS_LAST) ? "—" : `${mem.HIST_DAYS_LAST} gün`],
                ["Son 90 / 365 günde numune", `${mem.SAMP_90D} / ${mem.SAMP_365D}`],
              ]} />
            </div>
          </div>
          {s.source === "user" && (
            <Notice tone="warn">
              Bu kayıt yalnızca bu tarayıcıda saklanır.{" "}
              <button className="btn-link danger" onClick={() => { if (confirm("Kayıt silinsin mi?")) { deleteSample(s.id); onClose(); } }}>Kaydı sil</button>
            </Notice>
          )}
        </div>
      </aside>
    </div>
  );
}
