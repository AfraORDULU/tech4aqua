import { useEffect, useState } from "react";
import Overview from "./pages/Overview";
import RiskPage from "./pages/RiskPage";
import ModelPage from "./pages/ModelPage";

type Page = "genel" | "risk" | "model";
type Route = { page: Page; params: URLSearchParams };

// Sayfa geçişleri yalnızca #genel, #risk, #model ile yapılır; ön doldurma
// bilgisi (bir numuneyi Risk ekranında açmak gibi) bellekte taşınır.
let pending: URLSearchParams | null = null;

function parse(): Route {
  const h = window.location.hash.replace(/^#\/?/, "").split("?")[0];
  const page: Page = h === "risk" || h === "model" ? h : "genel";
  const params = pending ?? new URLSearchParams();
  pending = null;
  return { page, params };
}

export function go(page: Page, params?: Record<string, string>) {
  pending = params ? new URLSearchParams(params) : null;
  if (window.location.hash === `#${page}`) window.dispatchEvent(new HashChangeEvent("hashchange"));
  else window.location.hash = page;
}

const TABS: { id: Page; label: string; hint: string }[] = [
  { id: "genel", label: "Genel bakış", hint: "Ayın numuneleri, risk sırası" },
  { id: "risk", label: "Risk", hint: "Yeni numune için tahmin" },
  { id: "model", label: "Model", hint: "Model ne kadar güvenilir" },
];

export default function App() {
  const [route, setRoute] = useState<Route>(parse);
  useEffect(() => {
    const f = () => { setRoute(parse()); window.scrollTo(0, 0); };
    window.addEventListener("hashchange", f);
    return () => window.removeEventListener("hashchange", f);
  }, []);

  return (
    <div className="app">
      <header className="top">
        <div className="top-inner">
          <div className="brand">
            <svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true">
              <path d="M12 2.5c3.6 4.6 6.5 8.4 6.5 11.9A6.5 6.5 0 0 1 5.5 14.4C5.5 10.9 8.4 7.1 12 2.5z" fill="#e2654a" />
            </svg>
            <div>
              <div className="brand-name">Tech4Aqua</div>
              <div className="brand-sub">Koliform riski izleme ve karar destek</div>
            </div>
          </div>
          <nav className="tabs" aria-label="Ekranlar">
            {TABS.map((t) => (
              <a key={t.id} href={`#${t.id}`} className={route.page === t.id ? "tab active" : "tab"} aria-current={route.page === t.id ? "page" : undefined}>
                <span className="tab-label">{t.label}</span>
                <span className="tab-hint">{t.hint}</span>
              </a>
            ))}
          </nav>
        </div>
      </header>
      <main className="main">
        {route.page === "genel" && <Overview params={route.params} />}
        {route.page === "risk" && <RiskPage key={route.params.toString() || "bos"} params={route.params} />}
        {route.page === "model" && <ModelPage />}
      </main>
      <footer className="foot">
        <span>Veri: Tech4Aqua (de Castro Paula vd., 2026), Mendeley Data, CC BY 4.0. Hava: Open-Meteo arşivi.</span>
        <span>Afra Ordulu, Nilüfer Öden · İzmir Bakırçay Üniversitesi Bilgisayar Mühendisliği · Danışman: Doç. Dr. Muhammet Emin Şahin</span>
      </footer>
    </div>
  );
}
