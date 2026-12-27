import { useMemo, useState } from "react";
import { useData, num, pct } from "../lib/data";
import { fmtDate } from "../lib/dates";
import { level, LEVEL_LABEL } from "../lib/model";
import { Card, LevelChip, RiskBar } from "../ui";

const GROUP_ORDER = ["Anlık ölçüm ve hava", "Su kalitesi geçmişi", "Örnekleme davranışı"];

export default function RiskPage({ params }: { params: URLSearchParams }) {
  const { zones, samples, predict, weatherRange, model } = useData();
  const munis = useMemo(() => [...new Set(zones.map((z) => z.municipality))].sort(), [zones]);
  const countByZone = useMemo(() => {
    const m = new Map<string, number>();
    samples.forEach((s) => m.set(s.zape, (m.get(s.zape) ?? 0) + 1));
    return m;
  }, [samples]);

  const z0 = zones.find((z) => z.zape === params.get("bolge")) ?? zones.find((z) => z.zape === "Sistema de Seara Velha") ?? zones[0];
  const [muni, setMuni] = useState(z0.municipality);
  const [zape, setZape] = useState(z0.zape);
  const [date, setDate] = useState(params.get("tarih") ?? "2025-12-15");
  const [cl, setCl] = useState(params.get("klor") ?? "0.25");
  const [inv, setInv] = useState(params.get("tur") === "s");

  const fromDataset = params.get("tarih") !== null;
  const zoneList = zones.filter((z) => z.municipality === muni).sort((a, b) => (countByZone.get(b.zape) ?? 0) - (countByZone.get(a.zape) ?? 0));
  const clNum = cl.trim() === "" ? null : Number(cl.replace(",", "."));
  const dateOk = date >= weatherRange.from && date <= weatherRange.to;
  const valid = dateOk && (clNum === null || (Number.isFinite(clNum) && clNum >= 0 && clNum <= 5));

  const input = { date, zape, municipality: muni, chlorine: clNum };
  const pr = valid ? predict(input) : null;
  const asRoutine = valid ? predict(input, model.rhythm.rutin) : null;
  const asInv = valid ? predict(input, model.rhythm.sorusturma) : null;

  const agree = pr ? Math.abs(pr.risk - pr.lr) < 0.1 : true;
  const maxAbs = pr ? Math.max(0.5, ...pr.groups.map((g) => Math.abs(g.value))) : 1;

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1>Risk</h1>
          <p className="lead">Numune alındığı anda bilinen bilgileri girin. Model, laboratuvar sonucu gelmeden uygunsuzluk riskini tahmin eder.</p>
        </div>
      </div>

      <div className="risk-grid">
        <Card title="Numune bilgileri" className="form-card">
          <form className="form" onSubmit={(e) => e.preventDefault()}>
            <label className="field">
              <span>Belediye</span>
              <select value={muni} onChange={(e) => {
                setMuni(e.target.value);
                const first = zones.filter((z) => z.municipality === e.target.value).sort((a, b) => (countByZone.get(b.zape) ?? 0) - (countByZone.get(a.zape) ?? 0))[0];
                setZape(first.zape);
              }}>
                {munis.map((m) => <option key={m} value={m}>{m}</option>)}
              </select>
            </label>
            <label className="field">
              <span>Dağıtım bölgesi</span>
              <select value={zape} onChange={(e) => setZape(e.target.value)}>
                {zoneList.map((z) => <option key={z.zape} value={z.zape}>{z.zape} ({countByZone.get(z.zape) ?? 0} numune)</option>)}
              </select>
            </label>
            <label className="field">
              <span>Numune tarihi</span>
              <input type="date" value={date} min={weatherRange.from} max={weatherRange.to} onChange={(e) => setDate(e.target.value)} />
              {!dateOk && <em className="err">Hava verisi {fmtDate(weatherRange.from)} ile {fmtDate(weatherRange.to)} arasında var.</em>}
            </label>
            <label className="field">
              <span>Serbest klor (mg/L)</span>
              <input type="number" inputMode="decimal" step="0.01" min="0" max="5" value={cl} onChange={(e) => setCl(e.target.value)} placeholder="Ölçülmediyse boş bırakın" />
            </label>
            <fieldset className="field">
              <legend>Numune türü</legend>
              <div className="seg">
                <label className={!inv ? "seg-opt on" : "seg-opt"}><input type="radio" name="tur" checked={!inv} onChange={() => setInv(false)} />Rutin izleme</label>
                <label className={inv ? "seg-opt on" : "seg-opt"}><input type="radio" name="tur" checked={inv} onChange={() => setInv(true)} />Soruşturma</label>
              </div>
            </fieldset>
            {pr && (
              <div className="auto-info">
                <div className="auto-title">Kendiliğinden eklenen bilgiler</div>
                <div>Son 7 gün yağış: {pr.weatherOk ? `${num(pr.named.RAIN_7D, 1)} mm` : "yok"}</div>
                <div>Son 7 gün ort. sıcaklık: {Number.isNaN(pr.named.TMEAN_7D) ? "yok" : `${num(pr.named.TMEAN_7D, 1)} °C`}</div>
                <div>Bölgede sonucu bilinen geçmiş numune: {pr.memoryN}</div>
              </div>
            )}
            {fromDataset && <p className="muted small">Bu numune veri setinden açıldı. Uygulamadaki model bu numuneyi eğitimde görmüş olduğu için risk, Genel bakıştaki test-dışı tahminden biraz farklı olabilir.</p>}
          </form>
        </Card>

        <div className="result-col">
          {!pr ? (
            <Card><p>Tarihi ve klor değerini kontrol edin.</p></Card>
          ) : (
            <>
              <Card className="result-card">
                <div className="result-top">
                  <div>
                    <div className="result-label">Uygunsuzluk riski</div>
                    <div className={`result-num lvl-${level(pr.risk)}`}>{pct(pr.risk)}</div>
                    <div className="result-meta"><LevelChip p={pr.risk} /> <span className="muted">{zape}, {fmtDate(date)}</span></div>
                  </div>
                  <p className="result-text">
                    Model bu numune için {pct(pr.risk)} risk veriyor. Benzer risk verilen numunelerin yaklaşık {pct(pr.risk)}'i laboratuvarda uygunsuz çıkıyor.
                    {level(pr.risk) === "yuksek" ? " Numuneyi öncelikli olarak laboratuvara gönderin." : level(pr.risk) === "orta" ? " Numuneyi aynı gün laboratuvara gönderin." : " Numune olağan sırayla incelenebilir."}
                  </p>
                </div>
                <div className="compare">
                  <div className="compare-row"><span>LightGBM (uygulamanın modeli)</span><RiskBar p={pr.risk} /></div>
                  <div className="compare-row"><span>Lojistik regresyon (ikinci görüş)</span><RiskBar p={pr.lr} /></div>
                  <div className="compare-row"><span>Yalnız klor kuralı (sıralama puanı)</span><RiskBar p={pr.klor} muted /></div>
                </div>
                <p className={agree ? "agree ok" : "agree warn"}>
                  {agree ? "İki model aynı fikirde (fark 10 puandan az)." : "İki model ayrışıyor. Bu numuneye ayrıca dikkat edin."}
                </p>
              </Card>

              <Card title="Neden bu risk?" sub="Riski en çok etkileyen bilgiler">
                <div className="reasons">
                  <div>
                    <div className="reasons-title up">Riski artıranlar</div>
                    {pr.up.length ? <ul>{pr.up.map((r) => <li key={r.feature}>{r.text}.</li>)}</ul> : <p className="muted">Belirgin bir etken yok.</p>}
                  </div>
                  <div>
                    <div className="reasons-title down">Riski azaltanlar</div>
                    {pr.down.length ? <ul>{pr.down.map((r) => <li key={r.feature}>{r.text}.</li>)}</ul> : <p className="muted">Belirgin bir etken yok.</p>}
                  </div>
                </div>
                <div className="groups">
                  {GROUP_ORDER.map((g) => {
                    const v = pr.groups.find((x) => x.group === g)?.value ?? 0;
                    const w = (Math.abs(v) / maxAbs) * 50;
                    return (
                      <div className="group-row" key={g}>
                        <span className="group-name">{g}</span>
                        <span className="group-track" aria-label={`${g}: ${v >= 0 ? "riski artırıyor" : "riski azaltıyor"}`}>
                          <span className="group-mid" />
                          <span className={v >= 0 ? "group-bar up" : "group-bar down"} style={v >= 0 ? { left: "50%", width: `${w}%` } : { right: "50%", width: `${w}%` }} />
                        </span>
                        <span className="group-val">{v >= 0 ? "artırıyor" : "azaltıyor"}</span>
                      </div>
                    );
                  })}
                </div>
              </Card>

              {asRoutine && asInv && (
                <Card title="Örnekleme davranışının etkisi" sub="Projenin ana bulgusu" className="finding">
                  <p>
                    Model numune türünü doğrudan kullanmıyor. Ama bölgenin ne sıklıkla örneklendiği, numunenin rutin mi soruşturma mı olduğunu neredeyse kesin ele veriyor (ROC-AUC 0,995).
                    Aşağıda yalnızca örnekleme bilgileri değiştirildiğinde riskin nasıl değiştiği görülüyor. Klor, hava ve su kalitesi geçmişi aynı kalıyor.
                  </p>
                  <div className="whatif">
                    <div className="whatif-box">
                      <div className="whatif-label">Bölge rutin izleme ritminde örneklenseydi</div>
                      <div className="whatif-num">{pct(asRoutine.risk)}</div>
                      <div className="muted small">{model.rhythm.rutin.HIST_N} geçmiş numune, son 1 yılda {model.rhythm.rutin.SAMP_365D} numune</div>
                    </div>
                    <div className="whatif-box">
                      <div className="whatif-label">Bölge soruşturma bölgesi gibi örneklenseydi</div>
                      <div className="whatif-num">{pct(asInv.risk)}</div>
                      <div className="muted small">{model.rhythm.sorusturma.HIST_N} geçmiş numune, son 1 yılda {model.rhythm.sorusturma.SAMP_365D} numune</div>
                    </div>
                  </div>
                  <p className="muted small">
                    Seçilen tür: {inv ? "soruşturma" : "rutin izleme"}. Veri setinde uygunsuzluk oranı rutin numunelerde %6,4, soruşturma numunelerinde %43,2. Bu yüzden model, az örneklenen bölgeleri riskli görmeyi öğreniyor. Rutin izlemede hiçbir model yalnız klor kuralını anlamlı biçimde geçemedi.
                  </p>
                </Card>
              )}
              <p className="muted small">Seviyeler: {LEVEL_LABEL.dusuk} %10'un altı, {LEVEL_LABEL.orta} %10–30, {LEVEL_LABEL.yuksek} %30 ve üstü. Veri setindeki ortalama uygunsuzluk oranı %16.</p>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
