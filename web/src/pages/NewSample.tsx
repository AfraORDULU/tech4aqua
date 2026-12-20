import { useMemo, useState } from "react";
import { useStore } from "../lib/store";
import type { ControlType, Prediction, Sample } from "../lib/types";
import { fmtDate } from "../lib/dates";
import { Card, CONTROL_LABEL, Field, MUNI_LABEL, Notice, shortZone } from "../components/ui";
import { RiskPanel } from "../components/RiskPanel";
import type { Page } from "../App";

const NEW_ZONE = "__yeni__";

export function NewSample({ go }: { go: (p: Page, arg?: string) => void }) {
  const { zones, allSamples, settings, predict, addSample, userSamples } = useStore();
  const labs = useMemo(
    () => [...new Set(allSamples.map((s) => s.lab).filter((v): v is string => !!v))].sort((a, b) => a.localeCompare(b, "tr")),
    [allSamples],
  );
  const samplers = useMemo(() => [...new Set(userSamples.map((s) => s.sampler).filter(Boolean))] as string[], [userSamples]);

  const [municipality, setMunicipality] = useState("CHAVES");
  const [zape, setZape] = useState("");
  const [newZone, setNewZone] = useState("");
  const [date, setDate] = useState(settings.workDate);
  const [control, setControl] = useState<ControlType>("CR1");
  const [lab, setLab] = useState(labs[0] ?? "");
  const [sampler, setSampler] = useState("");
  const [chlorine, setChlorine] = useState("");
  const [notes, setNotes] = useState("");
  const [result, setResult] = useState<{ p: Prediction; input: Omit<Sample, "id"> } | null>(null);
  const [saved, setSaved] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const zoneList = zones.filter((z) => z.municipality === municipality);
  const zoneName = zape === NEW_ZONE ? `${municipality}/${newZone.trim().toUpperCase()}` : zape;

  function evaluate() {
    setSaved(null);
    const cl = chlorine.trim() === "" ? null : Number(chlorine.replace(",", "."));
    if (!zape || (zape === NEW_ZONE && !newZone.trim())) return setErr("Bölge (ZAPE) seçin ya da yeni bölge adını yazın.");
    if (!sampler.trim()) return setErr("Numuneyi alan personelin adını girin.");
    if (cl != null && (Number.isNaN(cl) || cl < 0 || cl > 5)) return setErr("Serbest klor 0–5 mg/L aralığında olmalıdır.");
    if (date > settings.workDate) return setErr("Numune tarihi çalışma tarihinden sonra olamaz.");
    setErr(null);
    const input = {
      date, zape: zoneName, municipality, lab: lab || null, control, investigation: control === "INV",
      chlorine: cl, coliform: null, y: null, source: "user" as const, sampler: sampler.trim(), notes: notes.trim() || undefined,
    };
    const p = predict({ date, zape: zoneName, municipality, chlorine: cl });
    setResult({ p, input });
  }

  function save() {
    if (!result) return;
    const seq = String(userSamples.length + 1).padStart(3, "0");
    const id = `T4A-${result.input.date.replaceAll("-", "")}-K${seq}`;
    addSample({ ...result.input, id, createdAt: new Date().toISOString(), prediction: result.p });
    setSaved(id);
  }

  return (
    <div className="page">
      <div className="grid-form">
        <Card title="Numune kaydı" subtitle="Numune alındığı anda bilinen bilgiler. Laboratuvar sonucu daha sonra girilir.">
          <div className="form">
            <div className="form-row">
              <Field label="Numune tarihi">
                <input type="date" value={date} max={settings.workDate} onChange={(e) => setDate(e.target.value)} />
              </Field>
              <Field label="Belediye">
                <select value={municipality} onChange={(e) => { setMunicipality(e.target.value); setZape(""); }}>
                  {Object.entries(MUNI_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
                </select>
              </Field>
            </div>
            <Field label="Dağıtım bölgesi (ZAPE)" hint={zape === NEW_ZONE ? "Yeni bölge: geçmişi olmadığı için soğuk başlangıçla değerlendirilir." : undefined}>
              <select value={zape} onChange={(e) => setZape(e.target.value)}>
                <option value="">Seçin…</option>
                {zoneList.map((z) => <option key={z.zape} value={z.zape}>{shortZone(z.zape)}</option>)}
                <option value={NEW_ZONE}>+ Kayıtlı olmayan yeni bölge</option>
              </select>
            </Field>
            {zape === NEW_ZONE && (
              <Field label="Yeni bölge adı"><input value={newZone} onChange={(e) => setNewZone(e.target.value)} placeholder="ör. R12 – Vilarelho" /></Field>
            )}
            <div className="form-row">
              <Field label="Kontrol türü">
                <select value={control} onChange={(e) => setControl(e.target.value as ControlType)}>
                  {Object.entries(CONTROL_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
                </select>
              </Field>
              <Field label="Serbest klor (mg/L)" hint="Sahada ölçülen değer; ölçülmediyse boş bırakın.">
                <input inputMode="decimal" value={chlorine} onChange={(e) => setChlorine(e.target.value)} placeholder="ör. 0,35" />
              </Field>
            </div>
            <Field label="Laboratuvar">
              <select value={lab} onChange={(e) => setLab(e.target.value)}>
                {labs.map((l) => <option key={l} value={l}>{l}</option>)}
              </select>
            </Field>
            <Field label="Numuneyi alan personel">
              <input list="samplers" value={sampler} onChange={(e) => setSampler(e.target.value)} placeholder="Ad Soyad" />
              <datalist id="samplers">{samplers.map((s) => <option key={s} value={s} />)}</datalist>
            </Field>
            <Field label="Not"><textarea rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Numune noktası, gözlem vb." /></Field>
            {err && <Notice tone="bad">{err}</Notice>}
            <div className="form-actions">
              <button className="btn" onClick={evaluate}>Riski değerlendir</button>
              {result && !saved && <button className="btn btn-secondary" onClick={save}>Kaydı oluştur</button>}
            </div>
            {saved && (
              <Notice title="Kayıt oluşturuldu">
                {saved} numaralı numune “Laboratuvarda” durumuyla arşive eklendi. Sonuç geldiğinde arşivden girin.{" "}
                <button className="btn-link" onClick={() => go("archive", saved)}>Kayda git</button>
              </Notice>
            )}
          </div>
        </Card>

        <Card title="Risk değerlendirmesi" subtitle={result ? `${shortZone(result.input.zape)} · ${fmtDate(result.input.date)}` : "Formu doldurup “Riski değerlendir”e basın."}>
          {result
            ? <RiskPanel p={result.p} investigation={result.input.investigation} chlorine={result.input.chlorine} />
            : <div className="placeholder">
                <p>Değerlendirme yalnızca numune anında bilinen bilgileri kullanır:</p>
                <ul>
                  <li>sahada ölçülen serbest klor ve numune ayı,</li>
                  <li>belediye için numuneden önceki günlerin yağış ve sıcaklığı (Open-Meteo),</li>
                  <li>aynı bölgenin en az {2} gün önce alınmış ve sonucu bilinen numuneleri (bölge belleği).</li>
                </ul>
                <p>Kontrol türü (rutin/soruşturma) modele girdi olarak verilmez; yalnızca yorum ve planlama için kullanılır.</p>
              </div>}
        </Card>
      </div>
    </div>
  );
}
