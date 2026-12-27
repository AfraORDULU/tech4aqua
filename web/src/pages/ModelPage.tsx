import { Bar, CartesianGrid, ComposedChart, Legend, Line, ReferenceLine, ResponsiveContainer, Scatter, Tooltip, XAxis, YAxis } from "recharts";
import { useData, num } from "../lib/data";
import { Card } from "../ui";

const C = { app: "#14324a", lr: "#2b8a9a", klor: "#e2654a", grid: "#e3e9ee", ink: "#4a5866" };

export default function ModelPage() {
  const { metrics, model } = useData();
  const cal = metrics.calibration;
  const rawPts = cal.raw.curve.map((r) => ({ x: r.pred, y: r.obs }));
  const plPts = cal.platt.curve.map((r) => ({ x: r.pred, y: r.obs }));
  const yearly = metrics.yearly.filter((y) => y.year >= 2015);

  return (
    <div className="page">
      <div className="page-head">
        <div>
          <h1>Model</h1>
          <p className="lead">Uygulamada kalibre edilmiş LightGBM çalışıyor. İkinci görüş olarak kalibre edilmiş lojistik regresyon, karşılaştırma için yalnız klor kuralı gösteriliyor.</p>
        </div>
      </div>

      <div className="model-grid">
        <Card title="Model karşılaştırması" sub="Eğitimde görülmemiş bölgelerde test (bölge-gruplu 5 kat, 3 tohum, tam bellek)" className="span2">
          <div className="table-wrap">
            <table className="tbl">
              <thead>
                <tr>
                  <th scope="col">Model</th>
                  <th scope="col" className="r">PR-AUC, tüm numuneler</th>
                  <th scope="col" className="r">PR-AUC, rutin</th>
                  <th scope="col" className="r">PR-AUC, soruşturma</th>
                  <th scope="col" className="r">ROC-AUC</th>
                  <th scope="col" className="r">PR-AUC, gelecek yıllar</th>
                  <th scope="col" className="r">ECE</th>
                </tr>
              </thead>
              <tbody>
                {metrics.comparison.map((r) => (
                  <tr key={r.label} className={r.label.startsWith("LightGBM") ? "hl" : ""}>
                    <th scope="row">{r.label}{r.label.startsWith("LightGBM") && <span className="tag tag-app">uygulamada</span>}{r.label.startsWith("Lojistik") && <span className="tag">ikinci görüş</span>}</th>
                    <td className="r mono">{num(r.tum.pr)} <span className="ci">({num(r.tum.prLo)}–{num(r.tum.prHi)})</span></td>
                    <td className="r mono">{num(r.rutin.pr)}</td>
                    <td className="r mono">{num(r.sorusturma.pr)}</td>
                    <td className="r mono">{num(r.tum.roc)}</td>
                    <td className="r mono">{r.forwardPr == null ? "-" : num(r.forwardPr)}</td>
                    <td className="r mono">{r.ece == null ? "-" : num(r.ece, 3)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="foot-note">
            Rastgele tahminin PR-AUC değeri tüm numunelerde 0,16, rutinde 0,06, soruşturmada 0,43. Parantez içinde %95 güven aralığı (bölge düzeyinde bootstrap).
            "Gelecek yıllar": önceki yıllarla eğitilip sonraki yılda test. ECE: verilen olasılık ile gerçek oran arasındaki ortalama fark, küçük olması iyi.
          </p>
        </Card>

        <Card title="Model ne kadar dürüst?" sub="Verilen risk ile gerçekleşen oran (güvenilirlik eğrisi)">
          <div className="chart">
            <ResponsiveContainer width="100%" height={260}>
              <ComposedChart margin={{ top: 8, right: 12, bottom: 22, left: 0 }}>
                <CartesianGrid stroke={C.grid} />
                <XAxis type="number" dataKey="x" domain={[0, 1]} tickFormatter={(v) => `%${Math.round(v * 100)}`} label={{ value: "Modelin verdiği risk", position: "insideBottom", offset: -12, fill: C.ink, fontSize: 12 }} tick={{ fontSize: 11 }} />
                <YAxis type="number" domain={[0, 1]} tickFormatter={(v) => `%${Math.round(v * 100)}`} tick={{ fontSize: 11 }} width={44} />
                <ReferenceLine segment={[{ x: 0, y: 0 }, { x: 1, y: 1 }]} stroke="#9aa7b3" strokeDasharray="4 4" />
                <Scatter name="Kalibrasyonsuz" data={rawPts} dataKey="y" fill={C.klor} line={{ stroke: C.klor, strokeWidth: 2 }} />
                <Scatter name="Platt ile kalibre" data={plPts} dataKey="y" fill={C.app} line={{ stroke: C.app, strokeWidth: 2 }} />
                <Tooltip formatter={(v) => `%${Math.round(Number(v) * 100)}`} labelFormatter={(v) => `Verilen risk %${Math.round(Number(v) * 100)}`} />
                <Legend verticalAlign="top" height={24} wrapperStyle={{ fontSize: 12 }} />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
          <p className="foot-note">Kesikli çizgiye yakın olmak iyi. Kalibrasyon hatası (ECE) {num(metrics.appEce.raw, 2)} değerinden {num(metrics.appEce.platt, 2)} değerine indi: model "%30" dediğinde gerçekte de yaklaşık %30'u uygunsuz çıkıyor.</p>
        </Card>

        <Card title="Politika değişince ne oluyor?" sub="Yıllara göre soruşturma payı ve ROC-AUC (gelecek yıl testi)">
          <div className="chart">
            <ResponsiveContainer width="100%" height={260}>
              <ComposedChart data={yearly} margin={{ top: 8, right: 12, bottom: 4, left: 0 }}>
                <CartesianGrid stroke={C.grid} vertical={false} />
                <XAxis dataKey="year" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 1]} tickFormatter={(v) => num(v, 1)} tick={{ fontSize: 11 }} width={36} />
                <ReferenceLine y={0.5} stroke="#9aa7b3" strokeDasharray="4 4" />
                <Bar dataKey="investigationShare" name="Soruşturma payı" fill="#c3dbe4" />
                <Line dataKey="rocLgbm" name="LightGBM" stroke={C.app} strokeWidth={2} dot={{ r: 3 }} connectNulls />
                <Line dataKey="rocKlor" name="Yalnız klor" stroke={C.klor} strokeWidth={2} dot={{ r: 3 }} connectNulls />
                <Tooltip formatter={(v, n) => (n === "Soruşturma payı" ? `%${Math.round(Number(v) * 100)}` : num(Number(v)))} />
                <Legend verticalAlign="top" height={24} wrapperStyle={{ fontSize: 12 }} />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
          <p className="foot-note">2024'te soruşturma payı %64'e çıktı ama soruşturmaların yalnızca 2'si uygunsuzdu. O yıl LightGBM rastgele tahminin altına düştü (ROC-AUC 0,44), klor kuralı 0,75'te kaldı. Kesikli çizgi rastgele tahmin düzeyi.</p>
        </Card>

        <Card title="Model nerede güvenilmez?" className="span2 warn-card">
          <ul className="plain">
            <li>Rutin izleme numunelerinde hiçbir model yalnız klor kuralını anlamlı biçimde geçemedi. Rutin izlemede klor değeri hâlâ en önemli göstergedir.</li>
            <li>Başarının büyük kısmı soruşturma numunelerinden geliyor. Model, az örneklenen bölgeleri riskli görmeyi öğreniyor; bu su kalitesiyle birlikte numune alma politikasını da yansıtıyor.</li>
            <li>Numune alma politikası değişirse (2024'teki gibi) modelin yeniden değerlendirilmesi gerekir.</li>
            <li>Geçmişi hiç bilinmeyen yeni bir bölgede bölge belleğinin katkısı kaybolur.</li>
            <li>Veri 3 belediyeden 522 numunedir ve rutin izleme yalnızca 7 bölgede yapılmıştır.</li>
          </ul>
        </Card>

        <Card title="Uygulamadaki model hakkında" className="span2">
          <div className="facts">
            <div><span className="muted">Model</span><br />LightGBM, {model.trees.length} ağaç, Platt kalibrasyonu</div>
            <div><span className="muted">Özellikler</span><br />{model.features.length} özellik: anlık ölçüm ve önceki günlerin havası, su kalitesi geçmişi, örnekleme davranışı</div>
            <div><span className="muted">Eğitim verisi</span><br />{model.trainedOn.n} numune, {model.trainedOn.positives} uygunsuz ({model.trainedOn.from.slice(0, 4)}–{model.trainedOn.to.slice(0, 4)})</div>
            <div><span className="muted">Bu sürümün testi</span><br />PR-AUC {num(metrics.performance.tum.app.PR_AUC)}, ROC-AUC {num(metrics.performance.tum.app.ROC_AUC)}</div>
          </div>
          <p className="foot-note">Uygulamadaki model, numune anında kesin bilinmeyen aynı günün hava verisini kullanmaz. Bölge belleğinde yalnızca en az 2 gün önce alınmış, sonucu bilinen numuneler sayılır. Model tarayıcıda çalışır ve Python ile aynı olasılığı verdiği otomatik bir testle doğrulanmıştır.</p>
        </Card>
      </div>
    </div>
  );
}
