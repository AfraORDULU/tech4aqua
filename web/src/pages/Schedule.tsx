import { useMemo, useState } from "react";
import { useStore } from "../lib/store";
import { buildTasks, STATUS_LABEL, TASK_LABEL, type TaskKind, type TaskStatus } from "../lib/schedule";
import { diffDays, fmtDate } from "../lib/dates";
import { Card, Empty, Kpi, MUNI_LABEL, Notice, shortZone } from "../components/ui";
import type { Page } from "../App";

export function Schedule({ go }: { go: (p: Page, arg?: string) => void }) {
  const { samplesAsOf, settings } = useStore();
  const tasks = useMemo(() => buildTasks(samplesAsOf, settings), [samplesAsOf, settings]);
  const [kind, setKind] = useState<"" | TaskKind>("");
  const [status, setStatus] = useState<"" | TaskStatus>("");
  const view = tasks.filter((t) => (!kind || t.kind === kind) && (!status || t.status === status));
  const count = (k: TaskKind, s?: TaskStatus) => tasks.filter((t) => t.kind === k && (!s || t.status === s)).length;
  const longOverdue = tasks.filter((t) => t.kind === "rutin" && diffDays(settings.workDate, t.due) > 120).length;

  return (
    <div className="page">
      <div className="kpis">
        <Kpi label="Gecikmiş rutin numune" value={count("rutin", "gecikmis")} tone={count("rutin", "gecikmis") ? "warn" : "ok"} note={`aralık ${settings.routineIntervalDays} gün`} />
        <Kpi label="Açık takip numunesi" value={count("takip")} tone={count("takip") ? "bad" : "ok"} note={`uygunsuz sonuçtan ${settings.followUpDays} gün içinde`} />
        <Kpi label="Klor kontrolü" value={count("klor")} tone={count("klor") ? "warn" : "ok"} note={`son numune < ${settings.chlorineMin} mg/L`} />
        <Kpi label="Beklenen laboratuvar sonucu" value={count("sonuc")} note="2 günlük laboratuvar süresi" />
      </div>
      {longOverdue > 0 && (
        <Notice tone="warn" title="Rutin izleme kaydı eksik">
          {longOverdue} rutin bölgede planlanan numune 4 aydan uzun süredir alınmamış görünüyor. Tarihsel veri setinde 2025 yılına ait
          rutin numune bulunmadığından planlama son kayıtlı rutin numuneye göre yapılır. Son rutin numunesi iki yıldan eski bölgeler plana alınmaz.
        </Notice>
      )}
      <Card title="İş listesi" subtitle={`Çalışma tarihi ${fmtDate(settings.workDate)} · kurallar “Numune alma politikası” sayfasından değiştirilebilir`}
        actions={
          <div className="filters">
            <select value={kind} onChange={(e) => setKind(e.target.value as TaskKind | "")}>
              <option value="">Tüm işler</option>
              {Object.entries(TASK_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
            <select value={status} onChange={(e) => setStatus(e.target.value as TaskStatus | "")}>
              <option value="">Tüm durumlar</option>
              {Object.entries(STATUS_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </div>}>
        <table className="tbl">
          <thead><tr><th>Durum</th><th>İş</th><th>Bölge</th><th>Belediye</th><th>Termin</th><th className="num">Kalan</th><th>Gerekçe</th><th /></tr></thead>
          <tbody>
            {view.map((t, i) => {
              const d = diffDays(t.due, settings.workDate);
              return (
                <tr key={i}>
                  <td><span className={`badge st-${t.status}`}><i />{STATUS_LABEL[t.status]}</span></td>
                  <td>{TASK_LABEL[t.kind]}</td>
                  <td title={t.zape}>{shortZone(t.zape)}</td>
                  <td>{MUNI_LABEL[t.municipality] ?? t.municipality}</td>
                  <td>{fmtDate(t.due)}</td>
                  <td className={`num ${d < 0 ? "txt-bad" : ""}`}>{d < 0 ? `${-d} gün gecikti` : `${d} gün`}</td>
                  <td className="muted">{t.reason}</td>
                  <td>{t.kind === "sonuc"
                    ? <button className="btn-link" onClick={() => go("archive", t.ref)}>Sonuç gir</button>
                    : <button className="btn-link" onClick={() => go("zones", t.zape)}>Bölge</button>}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        {!view.length && <Empty>Bu filtrelerde iş yok.</Empty>}
      </Card>
    </div>
  );
}
