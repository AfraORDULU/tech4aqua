import { useMemo, useState } from "react";
import { useData, num, pct } from "../lib/data";
import { fmtDate } from "../lib/dates";
import { chlorineRule } from "../lib/model";
import { Card, LevelChip, RiskBar, typeLabel } from "../ui";
import { go } from "../App";

const MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];
const monthName = (ym: string) => `${MONTHS[Number(ym.slice(5, 7)) - 1]} ${ym.slice(0, 4)}`;

const EXAMPLES = [
  { ym: "2024-10", label: "Ekim 2024", note: "Model uygunsuz numuneyi ilk sıraya koyuyor." },
  { ym: "2017-07", label: "Temmuz 2017", note: "Soruşturma dönemi, uygunsuz numuneler üst sıralarda." },
  { ym: "2024-01", label: "Ocak 2024", note: "Politika değişti: 21 numunenin 20'si soruşturma, model zorlanıyor." },
];

export default function Overview({ params }: { params: URLSearchParams }) {
  const { samples, model } = useData();
  const months = useMemo(() => [...new Set(samples.map((s) => s.date.slice(0, 7)))].sort(), [samples]);
  const [ym, setYm] = useState(params.get("ay") && months.includes(params.get("ay")!) ? params.get("ay")! : "2024-10");
  const [reveal, setReveal] = useState(false);
  const [guide, setGuide] = useState(true);

  const rows = useMemo(
    () => samples
      .filter((s) => s.date.startsWith(ym))
      .map((s) => ({ s, p: s.risk!.platt, k: chlorineRule(model, s.chlorine) }))
      .sort((a, b) => b.p - a.p),
    [samples, ym, model],
  );
  const i = months.indexOf(ym);
  const inv = rows.filter((r) => r.s.investigation).length;
  const top = rows.slice(0, Math.min(3, rows.length));
  const pos = rows.filter((r) => r.s.y === 1).length;

  const change = (v: string) => { setYm(v); setReveal(false); };

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1>Genel bakış</h1>
          <p className="lead">Seçilen ayda alınan numuneler, modelin tahmin ettiği riske göre sıralanır. Laboratuvara önce en üstteki numuneler gönderilir.</p>
        </div>
        <div className="month-picker">
          <button type="button" className="btn-icon" onClick={() => i > 0 && change(months[i - 1])} disabled={i <= 0} aria-label="Önceki ay">‹</button>
          <label className="sr-only" htmlFor="ay">Ay</label>
          <select id="ay" value={ym} onChange={(e) => change(e.target.value)}>
            {months.map((m) => <option key={m} value={m}>{monthName(m)}</option>)}
          </select>
          <button type="button" className="btn-icon" onClick={() => i < months.length - 1 && change(months[i + 1])} disabled={i >= months.length - 1} aria-label="Sonraki ay">›</button>
        </div>
      </div>

      {guide && (
        <div className="guide">
          <div className="guide-body">
            <strong>Bu ekran nasıl okunur?</strong>
            <ol>
              <li>Liste, veri setindeki gerçek bir ayın numunelerini gösterir. Riskler, model o numuneleri eğitimde hiç görmeden hesaplanmıştır.</li>
              <li>Önce sıralamaya bakın, sonra "Laboratuvar sonucunu göster" düğmesiyle gerçek sonucu açın.</li>
              <li>Bir satıra tıklarsanız numune Risk ekranında açılır ve riskin nedenleri görünür.</li>
            </ol>
            <div className="examples">
              <span>Örnek aylar:</span>
              {EXAMPLES.map((e) => (
                <button key={e.ym} type="button" className={ym === e.ym ? "pill active" : "pill"} onClick={() => change(e.ym)} title={e.note}>{e.label}</button>
              ))}
            </div>
            {reveal && EXAMPLES.find((e) => e.ym === ym) && <p className="example-note">{EXAMPLES.find((e) => e.ym === ym)!.note}</p>}
          </div>
          <button type="button" className="btn-text" onClick={() => setGuide(false)}>Gizle</button>
        </div>
      )}

      <div className="stats">
        <div className="stat"><div className="stat-num">{rows.length}</div><div className="stat-label">numune</div></div>
        <div className="stat"><div className="stat-num">{rows.length - inv}</div><div className="stat-label">rutin izleme</div></div>
        <div className="stat"><div className="stat-num">{inv}</div><div className="stat-label">soruşturma</div></div>
        <div className="stat"><div className="stat-num">{rows.filter((r) => r.p >= 0.3).length}</div><div className="stat-label">yüksek riskli</div></div>
      </div>

      {top.length > 0 && (
        <div className="advice">
          <div className="advice-title">Öneri</div>
          <p>
            Önce şu {top.length === 1 ? "numuneyi" : `${top.length} numuneyi`} laboratuvara gönderin:{" "}
            {top.map((r, k) => (
              <span key={r.s.id}>{k > 0 && (k === top.length - 1 ? " ve " : ", ")}<strong>{r.s.zape}</strong> ({pct(r.p)})</span>
            ))}.
          </p>
        </div>
      )}

      <Card title={`${monthName(ym)} numuneleri`} sub="En riskliden en az riskliye">
        <div className="table-actions">
          <button type="button" className={reveal ? "btn" : "btn primary"} onClick={() => setReveal(!reveal)}>
            {reveal ? "Laboratuvar sonucunu gizle" : "Laboratuvar sonucunu göster"}
          </button>
          {reveal && (
            <span className="reveal-note">
              Bu ayda {pos} uygunsuz numune var.{" "}
              {pos > 0 && `İlk ${top.length} sırada ${top.filter((r) => r.s.y === 1).length} tanesi yer alıyor.`}
            </span>
          )}
        </div>
        <div className="table-wrap">
          <table className="tbl">
            <thead>
              <tr>
                <th scope="col">Sıra</th>
                <th scope="col">Tarih</th>
                <th scope="col">Bölge</th>
                <th scope="col">Tür</th>
                <th scope="col" className="r">Klor (mg/L)</th>
                <th scope="col">Model riski</th>
                <th scope="col">Seviye</th>
                <th scope="col">Yalnız klor kuralı (puan)</th>
                <th scope="col">Laboratuvar</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((r, k) => (
                <tr key={r.s.id} className="clickable" onClick={() => go("risk", { bolge: r.s.zape, tarih: r.s.date, klor: r.s.chlorine == null ? "" : String(r.s.chlorine), tur: r.s.investigation ? "s" : "r" })}>
                  <td>{k + 1}</td>
                  <td>{fmtDate(r.s.date)}</td>
                  <td><div className="zone">{r.s.zape}</div><div className="muted small">{r.s.municipality}</div></td>
                  <td><span className={r.s.investigation ? "tag tag-inv" : "tag"}>{typeLabel(r.s.investigation)}</span></td>
                  <td className="r mono">{r.s.chlorine == null ? "-" : num(r.s.chlorine)}</td>
                  <td><RiskBar p={r.p} /></td>
                  <td><LevelChip p={r.p} /></td>
                  <td><RiskBar p={r.k} muted /></td>
                  <td>
                    {reveal ? (r.s.y === 1 ? <span className="res res-bad">Uygunsuz</span> : <span className="res res-ok">Uygun</span>) : <span className="muted">Gizli</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="foot-note">Model riski: kalibre edilmiş LightGBM. Yalnız klor kuralı karşılaştırma içindir; olasılık değil, bir sıralama puanıdır. Satıra tıklayınca numune Risk ekranında açılır.</p>
      </Card>
    </div>
  );
}
