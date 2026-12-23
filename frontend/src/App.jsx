import React, { useEffect, useState } from "react";
import { Shield, RefreshCw } from "lucide-react";
import { api } from "./api";
import OverviewTab from "./components/OverviewTab";
import RegistryTab from "./components/RegistryTab";
import DiscoveryTab from "./components/DiscoveryTab";
import AlertsTab from "./components/AlertsTab";
import InvestigationDrawer from "./components/InvestigationDrawer";

export default function App() {
  const [tab, setTab] = useState("overview");
  const [banks, setBanks] = useState([]);
  const [domains, setDomains] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [events, setEvents] = useState([]);
  const [selectedDomainId, setSelectedDomainId] = useState(null);
  const [sseConnected, setSseConnected] = useState(false);

  async function refreshAll() {
    const [b, d, a] = await Promise.all([api.listBanks(), api.listDomains(), api.listAlerts()]);
    setBanks(b);
    setDomains(d);
    setAlerts(a);
  }

  useEffect(() => {
    refreshAll();
    const es = new EventSource("/api/v1/events");
    es.onopen = () => setSseConnected(true);
    es.onerror = () => setSseConnected(false);
    es.onmessage = (msg) => {
      try {
        const parsed = JSON.parse(msg.data);
        if (parsed.event_type === "connected") {
          setSseConnected(true);
        } else {
          setEvents((prev) => [parsed, ...prev].slice(0, 50));
          refreshAll();
        }
      } catch {
        // ignore keepalive
      }
    };
    return () => es.close();
  }, []);

  const openAlertCount = alerts.filter((a) => a.status === "open").length;

  return (
    <div className="layout">
      <header className="topbar">
        <div className="topbar-inner">
          <div className="brand" style={{ cursor: "pointer" }} onClick={() => setTab("overview")}>
            <div className="brand-icon">
              <Shield size={16} color="#3b82f6" />
            </div>
            <span className="brand-title">BANKSHIELD</span>
          </div>

          <nav className="topnav">
            <button className={`nav-btn ${tab === "overview" ? "active" : ""}`} onClick={() => setTab("overview")}>
              [ Overview ]
            </button>
            <button className={`nav-btn ${tab === "registry" ? "active" : ""}`} onClick={() => setTab("registry")}>
              [ Registry ]
            </button>
            <button className={`nav-btn ${tab === "discovery" ? "active" : ""}`} onClick={() => setTab("discovery")}>
              [ Discovery ]
            </button>
            <button className={`nav-btn ${tab === "alerts" ? "active" : ""}`} onClick={() => setTab("alerts")}>
              [ Alerts ]
              {openAlertCount > 0 && <span className="nav-count mono">{openAlertCount}</span>}
            </button>
          </nav>

          <div className="topbar-actions">
            <span className="stream-pill">
              <span
                className="pulse-dot"
                style={{
                  background: sseConnected ? "var(--low)" : "var(--elevated)",
                  boxShadow: sseConnected ? "0 0 8px var(--low)" : "none",
                }}
              />
              {sseConnected ? "Live" : "Sync"}
            </span>
            <button className="btn" onClick={refreshAll}>
              <RefreshCw size={13} /> Refresh
            </button>
          </div>
        </div>
      </header>

      <main className="main">
        {tab === "overview" && (
          <OverviewTab
            banks={banks}
            domains={domains}
            alerts={alerts}
            onSelectDomain={setSelectedDomainId}
            onNavigate={setTab}
          />
        )}
        {tab === "registry" && <RegistryTab banks={banks} onRefresh={refreshAll} />}
        {tab === "discovery" && <DiscoveryTab banks={banks} events={events} onRefresh={refreshAll} />}
        {tab === "alerts" && <AlertsTab alerts={alerts} onSelectDomain={setSelectedDomainId} onRefresh={refreshAll} />}
      </main>

      <InvestigationDrawer domainId={selectedDomainId} onClose={() => setSelectedDomainId(null)} />
    </div>
  );
}
