import React, { useState } from "react";
import { api } from "../api";

export default function DiscoveryTab({ banks, events, onRefresh }) {
  const [rawDomains, setRawDomains] = useState("meridianglobalbank-verify.example");
  const [selectedBank, setSelectedBank] = useState("");
  const [runEnrichment, setRunEnrichment] = useState(false);
  const [result, setResult] = useState(null);

  async function handleIngest(e) {
    e.preventDefault();
    const list = rawDomains.split(/[\n,]+/).map((s) => s.trim()).filter(Boolean);
    const res = await api.triggerDiscovery({
      mode: "ingest",
      domains: list,
      source: "manual_analyst_submission",
      run_enrichment: runEnrichment,
      is_demo_data: true,
    });
    setResult(res);
    onRefresh();
  }

  async function handlePermutations() {
    if (!selectedBank) return;
    const res = await api.triggerDiscovery({
      mode: "permutations",
      bank_id: selectedBank,
      source: "permutation_engine",
      run_enrichment: runEnrichment,
      is_demo_data: true,
    });
    setResult(res);
    onRefresh();
  }

  return (
    <div>
      <div className="panel">
        <h3 style={{ marginTop: 0 }}>Ingest Candidate Domains</h3>
        <form onSubmit={handleIngest} style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          <textarea rows={3} value={rawDomains} onChange={(e) => setRawDomains(e.target.value)} placeholder="Enter domains separated by commas or newlines" />
          <div className="form-row">
            <label style={{ fontSize: "0.85rem", color: "var(--muted)" }}>
              <input type="checkbox" checked={runEnrichment} onChange={(e) => setRunEnrichment(e.target.checked)} /> Run live RDAP / DNS / CT lookups
            </label>
            <button className="btn" type="submit">Run Discovery &amp; Score</button>
          </div>
        </form>

        <hr style={{ borderColor: "var(--border)", margin: "16px 0" }} />
        <div className="form-row">
          <select value={selectedBank} onChange={(e) => setSelectedBank(e.target.value)}>
            <option value="">Select bank for permutation scan...</option>
            {banks.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
          </select>
          <button className="btn btn-secondary" type="button" onClick={handlePermutations} disabled={!selectedBank}>
            Generate &amp; Score Permutations
          </button>
        </div>
        {result && (
          <p className="mono" style={{ fontSize: "0.82rem", color: "var(--accent)", marginTop: 10 }}>
            Job {result.job_id}: ingested={result.ingested_count}, allowlist_skipped={result.skipped_allowlisted}
          </p>
        )}
      </div>

      <div className="panel">
        <h3 style={{ marginTop: 0 }}>Live Processing Stream (SSE)</h3>
        {events.length === 0 && <p style={{ color: "var(--muted)" }}>Listening for live processing events...</p>}
        {events.slice(0, 12).map((ev, idx) => (
          <div key={idx} className="mono" style={{ fontSize: "0.8rem", padding: "6px 0", borderBottom: "1px solid var(--border)" }}>
            [{ev.timestamp}] <strong>{ev.event_type}</strong> {JSON.stringify(ev.payload || {})}
          </div>
        ))}
      </div>
    </div>
  );
}
