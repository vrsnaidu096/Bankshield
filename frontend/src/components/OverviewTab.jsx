import React from "react";
import { ArrowRight } from "lucide-react";
import OverviewCharts from "./OverviewCharts";
import WorldThreatMap from "./WorldThreatMap";

export function TierBadge({ tier }) {
  const t = (tier || "informational").toLowerCase();
  return <span className={`badge badge-${t}`}>{t}</span>;
}

export default function OverviewTab({ banks, domains, alerts, onSelectDomain, onNavigate }) {
  const openAlerts = alerts.filter((a) => ["open", "acknowledged", "under_review"].includes(a.status));
  const highCritical = domains.filter((d) => ["high", "critical"].includes(d.latest_assessment?.tier));
  const topScore = domains.reduce((max, d) => Math.max(max, d.latest_assessment?.score ?? 0), 0);

  return (
    <div>
      <section className="hero-grid">
        <div>
          <div className="eyebrow">
            <span>//</span> Threat Intelligence <span>//</span>
          </div>
          <h1 className="hero-title">
            Our mission:<br />
            Protecting global<br />
            <span className="hero-accent">digital banking</span>
          </h1>
          <p className="hero-sub">
            Early-warning detection, infrastructure correlation, and explainable risk prioritization for
            impersonation domains before phishing campaigns reach customers.
          </p>
          <div className="form-row">
            <button className="btn" onClick={() => onNavigate?.("discovery")}>
              Run Discovery
            </button>
            <button className="btn btn-ghost" onClick={() => onNavigate?.("alerts")}>
              Alert Center <ArrowRight size={14} />
            </button>
          </div>
        </div>

        <WorldThreatMap banks={banks} domains={domains} onSelectDomain={onSelectDomain} compact />
      </section>

      <div className="cards">
        <div className="card">
          <div className="card-value">
            {banks.length}<span className="card-suffix">+</span>
          </div>
          <div className="card-label">Monitored Banks</div>
        </div>
        <div className="card">
          <div className="card-value">
            {domains.length}<span className="card-suffix">+</span>
          </div>
          <div className="card-label">Candidate Domains</div>
        </div>
        <div className="card">
          <div className="card-value">
            {highCritical.length}<span className="card-suffix" style={{ color: "var(--high)" }}>!</span>
          </div>
          <div className="card-label">High / Critical Threats</div>
        </div>
        <div className="card">
          <div className="card-value">
            {topScore}<span className="card-suffix">/100</span>
          </div>
          <div className="card-label">Peak Risk Score · {openAlerts.length} Open Alerts</div>
        </div>
      </div>

      <OverviewCharts domains={domains} onSelectDomain={onSelectDomain} />

      <div className="panel">
        <div className="eyebrow" style={{ marginBottom: 6 }}>
          <span>//</span> Live Queue <span>//</span>
        </div>
        <h3 style={{ marginTop: 0, marginBottom: 14 }}>Prioritized Candidate Domains</h3>
        <table>
          <thead>
            <tr>
              <th>Candidate Domain</th>
              <th>Matched Bank</th>
              <th>Score</th>
              <th>Tier</th>
              <th>Lifecycle</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {domains.map((d) => (
              <tr key={d.id}>
                <td className="mono">
                  {d.normalized_domain}
                  {d.is_demo_data && <span className="badge badge-demo">DEMO DATA</span>}
                </td>
                <td>{d.matched_bank_name || "Unmatched"}</td>
                <td className="mono">{d.latest_assessment ? `${d.latest_assessment.score}/100` : "—"}</td>
                <td><TierBadge tier={d.latest_assessment?.tier} /></td>
                <td><span className="badge badge-status">{d.lifecycle_status}</span></td>
                <td>
                  <button className="btn btn-secondary" onClick={() => onSelectDomain(d.id)}>
                    Investigate
                  </button>
                </td>
              </tr>
            ))}
            {domains.length === 0 && (
              <tr><td colSpan={6} style={{ color: "var(--muted)" }}>No candidate domains ingested yet.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
