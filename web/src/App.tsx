import { useEffect, useState } from "react";
import { useStore, DEFAULT_SETTINGS } from "./lib/store";
import { fmtDate } from "./lib/dates";
import { Icon } from "./components/ui";
import { Dashboard } from "./pages/Dashboard";
import { NewSample } from "./pages/NewSample";
import { Archive } from "./pages/Archive";
import { Zones } from "./pages/Zones";
import { Schedule } from "./pages/Schedule";
import { Weather } from "./pages/Weather";
import { Policy } from "./pages/Policy";
import { ModelPage } from "./pages/ModelPage";

export type Page = "dashboard" | "new" | "archive" | "zones" | "schedule" | "weather" | "policy" | "model";

const NAV: { id: Page; label: string; icon: string; section?: string }[] = [
  { id: "dashboard", label: "Genel bakış", icon: "dashboard", section: "İzleme" },
  { id: "new", label: "Yeni numune", icon: "plus" },
  { id: "archive", label: "Numune arşivi", icon: "archive" },
  { id: "zones", label: "Dağıtım bölgeleri", icon: "map" },
  { id: "schedule", label: "Planlama", icon: "calendar" },
  { id: "weather", label: "Hava durumu", icon: "cloud", section: "Bağlam" },
  { id: "policy", label: "Numune alma politikası", icon: "policy" },
  { id: "model", label: "Model ve kalibrasyon", icon: "model" },
];

const TITLES: Record<Page, [string, string]> = {
  dashboard: ["Genel bakış", "Çalışma tarihine göre izleme özeti"],
  new: ["Yeni numune", "Numune kaydı ve laboratuvar öncesi risk değerlendirmesi"],
  archive: ["Numune arşivi", "Tarihsel ve sistemde oluşturulan tüm numuneler"],
  zones: ["Dağıtım bölgeleri", "Bölge profili, bellek durumu ve klor geçmişi"],
  schedule: ["Planlama", "Rutin, takip ve laboratuvar işleri"],
  weather: ["Hava durumu", "Belediyelere göre günlük yağış ve sıcaklık"],
  policy: ["Numune alma politikası", "Gözlenen uygulama ve kurum kuralları"],
  model: ["Model ve kalibrasyon", "Doğrulama sonuçları, kalibrasyon ve alarm bütçeleri"],
};

function readHash(): { page: Page; arg?: string } {
  const [p, ...rest] = decodeURIComponent(window.location.hash.replace(/^#\/?/, "")).split("/");
  const page = (NAV.some((n) => n.id === p) ? p : "dashboard") as Page;
  return { page, arg: rest.join("/") || undefined };
}

export default function App() {
  const { settings, setSettings, userSamples } = useStore();
  const [route, setRoute] = useState(readHash());
  useEffect(() => {
    const on = () => setRoute(readHash());
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);
  const go = (page: Page, arg?: string) => {
    window.location.hash = `/${page}${arg ? `/${encodeURIComponent(arg)}` : ""}`;
    window.scrollTo(0, 0);
  };
  const [title, sub] = TITLES[route.page];

  return (
    <div className="shell">
      <aside className="side">
        <div className="brand">
          <svg width="30" height="30" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="7" fill="#1d4a75" /><path d="M16 6c4 5 7 8.6 7 12.2A7 7 0 0 1 9 18.2C9 14.6 12 11 16 6z" fill="#8fd0ff" /></svg>
          <div>
            <div className="brand-name">Tech4Aqua</div>
            <div className="brand-sub">Su Kalitesi Risk İzleme</div>
          </div>
        </div>
        <nav>
          {NAV.map((n) => (
            <div key={n.id}>
              {n.section && <div className="nav-section">{n.section}</div>}
              <button className={`nav-item ${route.page === n.id ? "active" : ""}`} onClick={() => go(n.id)}>
                <Icon name={n.icon} />{n.label}
              </button>
            </div>
          ))}
        </nav>
        <div className="side-foot">
          <div>Chaves · Montalegre · Boticas</div>
          <div>{userSamples.length} sistem kaydı · v1.0</div>
        </div>
      </aside>
      <main className="main">
        <header className="topbar">
          <div>
            <h1>{title}</h1>
            <p>{sub}</p>
          </div>
          <div className="workdate">
            <label>
              <span>Çalışma tarihi</span>
              <input type="date" value={settings.workDate} min="2008-01-17" onChange={(e) => e.target.value && setSettings({ workDate: e.target.value })} />
            </label>
            {settings.workDate !== DEFAULT_SETTINGS.workDate && (
              <button className="btn-link" onClick={() => setSettings({ workDate: DEFAULT_SETTINGS.workDate })}>Sıfırla</button>
            )}
            <div className="workdate-note">Tüm ekranlar yalnızca {fmtDate(settings.workDate)} tarihine kadar bilinen kayıtları kullanır.</div>
          </div>
        </header>
        {route.page === "dashboard" && <Dashboard go={go} />}
        {route.page === "new" && <NewSample go={go} />}
        {route.page === "archive" && <Archive focus={route.arg} />}
        {route.page === "zones" && <Zones go={go} focus={route.arg} key={route.arg ?? "z"} />}
        {route.page === "schedule" && <Schedule go={go} />}
        {route.page === "weather" && <Weather />}
        {route.page === "policy" && <Policy />}
        {route.page === "model" && <ModelPage />}
        <footer className="foot">
          Veri: Tech4Aqua veri seti (de Castro Paula vd., 2026), Mendeley Data, DOI 10.17632/wsdv84866b, CC BY 4.0 ·
          Hava: Open-Meteo geçmiş hava arşivi (ERA5) · İzmir Bakırçay Üniversitesi Bilgisayar Mühendisliği bitirme projesi
        </footer>
      </main>
    </div>
  );
}
