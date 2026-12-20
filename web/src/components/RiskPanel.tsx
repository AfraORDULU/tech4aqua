import type { CSSProperties } from "react";
import type { Prediction } from "../lib/types";
import { useStore } from "../lib/store";
import { riskLevel } from "../lib/model";
import { fmtNum, fmtPct, KV, Notice, RiskBadge } from "./ui";

const METHOD_LABEL = { raw: "Ham model çıktısı", platt: "Platt kalibrasyonu", iso: "İzotonik kalibrasyon" };

export function RiskPanel({ p, investigation, chlorine }: { p: Prediction; investigation: boolean; chlorine: number | null }) {
  const { model, settings, metrics } = useStore();
  const level = riskLevel(model, p.raw);
  const prob = p.calibrated[settings.calibration];
  const top = p.contributions.filter((c) => Math.abs(c.value) > 0.01).slice(0, 7);
  const maxAbs = Math.max(0.0001, ...top.map((c) => Math.abs(c.value)));
  const sub = investigation ? metrics.performance.sorusturma : metrics.performance.rutin;
  const inBudget = p.percentile <= settings.alarmBudget;

  const actions: string[] = [];
  if (inBudget) actions.push(`Numune %${settings.alarmBudget} alarm bütçesinin içinde: laboratuvarda öncelikli analize alın.`);
  if (chlorine != null && chlorine < settings.chlorineMin)
    actions.push(`Serbest klor ${fmtNum(chlorine)} mg/L, kurum alt sınırı (${settings.chlorineMin}) altında: şebeke klorlamasını kontrol edin.`);
  if (p.features.HIST_LAST_POS === 1)
    actions.push(`Bölgenin bilinen son sonucu uygunsuz: takip numunesi döngüsünü sürdürün (${settings.followUpDays} gün).`);
  if (!actions.length) actions.push("Olağan iş akışı: sonuç geldiğinde kaydı güncelleyin.");

  return (
    <div className="risk-panel">
      <div className="risk-head">
        <div>
          <div className="risk-prob">{fmtPct(prob, 0)}</div>
          <div className="risk-prob-label">Tahmini uygunsuzluk olasılığı · {METHOD_LABEL[settings.calibration]}</div>
        </div>
        <div className="risk-head-right">
          <RiskBadge level={level} />
          <div className="risk-rank">Test-dışı dağılımda ilk %{p.percentile < 1 ? "1" : p.percentile.toFixed(0)}</div>
        </div>
      </div>

      <div className="risk-grid">
        <KV rows={[
          ["Başlangıç durumu", p.memoryN > 0
            ? <span>Ilık başlangıç · bölgenin {p.memoryN} geçmiş sonucu kullanıldı</span>
            : <span>Soğuk başlangıç · bölgenin bilinen geçmişi yok</span>],
          ["Yalnız klor kuralı", <span>{fmtPct(p.chlorineRule, 0)} {chlorine == null && <em>(klor girilmedi; eğitim medyanı kullanıldı)</em>}</span>],
          ["Hava verisi", p.weatherAvailable ? "Numuneden önceki 14 gün mevcut" : "Bu tarih için yok — hava özellikleri eksik kabul edildi"],
          ["Model", p.modelVersion],
        ]} />
      </div>

      <h4 className="sub-h">Tahmini etkileyen başlıca faktörler</h4>
      <div className="contrib">
        {top.map((c) => {
          const v = p.features[c.feature];
          const w = (Math.abs(c.value) / maxAbs) * 100;
          return (
            <div className="contrib-row" key={c.feature}>
              <div className="contrib-name">
                {model.featureLabels[c.feature] ?? c.feature}
                <span className="contrib-val">{v == null ? "eksik" : fmtNum(v, Number.isInteger(v) ? 0 : 2)}</span>
              </div>
              <div className="contrib-bar">
                <div className="contrib-axis" />
                <div className={`contrib-fill ${c.value > 0 ? "up" : "down"}`}
                  style={{ width: `${w / 2}%`, [c.value > 0 ? "left" : "right"]: "50%" } as CSSProperties} />
              </div>
              <div className={`contrib-dir ${c.value > 0 ? "up" : "down"}`}>{c.value > 0 ? "riski artırıyor" : "riski azaltıyor"}</div>
            </div>
          );
        })}
      </div>
      <p className="fine">Açıklama, ağaçlardaki karar yolları üzerinden hesaplanan katkılardır (log-odds ölçeği, Saabas yöntemi). Nedensellik göstermez.</p>

      <h4 className="sub-h">Önerilen işlem</h4>
      <ul className="actions">{actions.map((a) => <li key={a}>{a}</li>)}</ul>

      <Notice tone={investigation ? "info" : "warn"} title={investigation ? "Soruşturma numunesi" : "Rutin numune"}>
        {investigation
          ? <>Bu modelin soruşturma numunelerindeki test başarısı PR-AUC {fmtNum(sub.app.PR_AUC)} (rastgele {fmtNum(sub.app.pozitif_orani)}).
            Bölge geçmişi bu numunelerde güçlü bir sinyaldir.</>
          : <>Rutin numunelerde modelin test başarısı (PR-AUC {fmtNum(sub.app.PR_AUC)}) yalnız klor kuralından
            ({fmtNum(sub.klor.PR_AUC)}) anlamlı biçimde farklı değildir. Skoru karar desteği olarak, klor ölçümüyle birlikte yorumlayın.</>}
      </Notice>
    </div>
  );
}
