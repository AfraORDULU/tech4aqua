/** Numune alma kuralları ve planlama (çalışma tarihine göre). */
import type { Sample, Settings } from "./types";
import { addDays, diffDays } from "./dates";

export type TaskKind = "rutin" | "takip" | "sonuc" | "klor";
export type TaskStatus = "gecikmis" | "yaklasan" | "planli";

export interface Task {
  kind: TaskKind;
  zape: string;
  municipality: string;
  due: string;
  status: TaskStatus;
  reason: string;
  ref?: string; // ilgili numune
}

export interface ZoneStatus {
  zape: string;
  municipality: string;
  n: number;
  pos: number;
  routine: number;
  investigation: number;
  lastDate: string | null;
  lastY: 0 | 1 | null;
  lastChlorine: number | null;
  isRoutineZone: boolean;
  openFollowUp: boolean;
}

export function zoneStatuses(samples: Sample[], today?: string): ZoneStatus[] {
  const by = new Map<string, Sample[]>();
  for (const s of samples) {
    if (!by.has(s.zape)) by.set(s.zape, []);
    by.get(s.zape)!.push(s);
  }
  const out: ZoneStatus[] = [];
  for (const [zape, list] of by) {
    list.sort((a, b) => (a.date < b.date ? -1 : 1));
    const last = list[list.length - 1];
    const known = list.filter((s) => s.y !== null);
    const lastKnown = known[known.length - 1];
    const lastPosIdx = list.map((s) => s.y).lastIndexOf(1);
    out.push({
      zape,
      municipality: last.municipality,
      n: list.length,
      pos: list.filter((s) => s.y === 1).length,
      routine: list.filter((s) => !s.investigation).length,
      investigation: list.filter((s) => s.investigation).length,
      lastDate: last.date,
      lastY: lastKnown ? lastKnown.y : null,
      lastChlorine: last.chlorine,
      isRoutineZone: list.some((s) => !s.investigation),
      // Son uygunsuz sonuçtan sonra yeni numune alınmadıysa takip açıktır
      // (bir yıldan eski kayıtlar açık iş sayılmaz)
      openFollowUp: lastPosIdx >= 0 && lastPosIdx === list.length - 1 &&
        (!today || diffDays(today, last.date) <= 365),
    });
  }
  return out.sort((a, b) => a.zape.localeCompare(b.zape, "tr"));
}

function status(due: string, today: string, soon: number): TaskStatus {
  const d = diffDays(due, today);
  if (d < 0) return "gecikmis";
  if (d <= soon) return "yaklasan";
  return "planli";
}

export function buildTasks(samples: Sample[], settings: Settings): Task[] {
  const today = settings.workDate;
  const tasks: Task[] = [];
  const zs = zoneStatuses(samples, today);
  for (const z of zs) {
    const list = samples.filter((s) => s.zape === z.zape);
    // 1) Rutin izleme: son rutin numuneden itibaren kurum aralığı
    const lastRoutine = [...list].reverse().find((s) => !s.investigation);
    // Son rutin numunesi iki yıldan eski bölgelerde rutin izleme sona ermiş kabul edilir
    if (lastRoutine && diffDays(today, lastRoutine.date) <= 730) {
      const due = addDays(lastRoutine.date, settings.routineIntervalDays);
      tasks.push({
        kind: "rutin", zape: z.zape, municipality: z.municipality, due,
        status: status(due, today, settings.dueSoonDays),
        reason: `Son rutin numune ${lastRoutine.date}; aralık ${settings.routineIntervalDays} gün`,
        ref: lastRoutine.id,
      });
    }
    // 2) Uygunsuz sonuç sonrası takip numunesi
    if (z.openFollowUp) {
      const lastPos = list[list.length - 1];
      const due = addDays(lastPos.date, settings.followUpDays);
      tasks.push({
        kind: "takip", zape: z.zape, municipality: z.municipality, due,
        status: status(due, today, settings.dueSoonDays),
        reason: `${lastPos.date} numunesi uygunsuz; sonrasında numune alınmamış`,
        ref: lastPos.id,
      });
    }
    // 3) Düşük klor: son numunede klor alt sınırın altındaysa kontrol
    const last = list[list.length - 1];
    if (last.chlorine != null && last.chlorine < settings.chlorineMin && diffDays(today, last.date) <= 30) {
      const due = addDays(last.date, 7);
      tasks.push({
        kind: "klor", zape: z.zape, municipality: z.municipality, due,
        status: status(due, today, settings.dueSoonDays),
        reason: `Son serbest klor ${last.chlorine.toFixed(2)} mg/L (alt sınır ${settings.chlorineMin})`,
        ref: last.id,
      });
    }
  }
  // 4) Laboratuvar sonucu beklenen kullanıcı kayıtları
  for (const s of samples.filter((x) => x.y === null)) {
    const due = addDays(s.date, 2);
    tasks.push({
      kind: "sonuc", zape: s.zape, municipality: s.municipality, due,
      status: status(due, today, settings.dueSoonDays),
      reason: `${s.lab ?? "Laboratuvar"} — numune ${s.id}`,
      ref: s.id,
    });
  }
  const order: Record<TaskStatus, number> = { gecikmis: 0, yaklasan: 1, planli: 2 };
  return tasks.sort((a, b) => order[a.status] - order[b.status] || (a.due < b.due ? -1 : 1));
}

export const TASK_LABEL: Record<TaskKind, string> = {
  rutin: "Rutin numune",
  takip: "Takip numunesi",
  sonuc: "Laboratuvar sonucu",
  klor: "Klor kontrolü",
};

export const STATUS_LABEL: Record<TaskStatus, string> = {
  gecikmis: "Gecikmiş",
  yaklasan: "Yaklaşan",
  planli: "Planlı",
};
