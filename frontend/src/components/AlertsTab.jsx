import React, { useState } from "react";
import { api } from "../api";
import { TierBadge } from "./OverviewTab";

export default function AlertsTab({ alerts, onSelectDomain, onRefresh }) {
  const [notes, setNotes] = useState({});

  async function handleDisposition(alertId, disposition) {
    await api.submitDisposition(alertId, disposition, notes[alertId] || "");
    onRefresh();
  }

  return (
    <div className="panel">
      <h3 style={{ marginTop: 0 }}>Alert Center &amp; Analyst Disposition</h3>
      <table>
        <thead>
          <tr>
            <th>Candidate</th>
            <th>Target Bank</th>
            <th>Severity</th>
            <th>Score</th>
            <th>Status</th>
            <th>Analyst Disposition</th>
          </tr>
        </thead>
        <tbody>
          {alerts.map((a) => (
            <tr key={a.id}>
              <td className="mono">
                <a href="#investigate" onClick={(e) => { e.preventDefault(); onSelectDomain(a.candidate_id); }} style={{ color: "var(--accent)" }}>
                  {a.candidate_domain}
                </a>
                {a.is_demo_data && <span className="badge badge-demo">DEMO DATA</span>}
              </td>
              <td>{a.bank_name}</td>
              <td><TierBadge tier={a.severity} /></td>
              <td className="mono">{a.score ?? "—"}/100</td>
              <td>{a.status}</td>
              <td>
                <div className="form-row">
                  <input
                    placeholder="Investigation note..."
                    value={notes[a.id] || ""}
                    onChange={(e) => setNotes({ ...notes, [a.id]: e.target.value })}
                    style={{ width: 170 }}
                  />
                  <button className="btn btn-secondary" onClick={() => handleDisposition(a.id, "under_review")}>Review</button>
                  <button className="btn btn-secondary" onClick={() => handleDisposition(a.id, "likely_benign")}>Benign</button>
                  <button className="btn" onClick={() => handleDisposition(a.id, "confirmed_impersonation")}>Confirm</button>
                </div>
              </td>
            </tr>
          ))}
          {alerts.length === 0 && (
            <tr><td colSpan={6} style={{ color: "var(--muted)" }}>No alerts generated yet.</td></tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
