import React, { useEffect, useState } from "react";
import { api } from "../api";
import { TierBadge } from "./OverviewTab";
import RelationshipGraph from "./RelationshipGraph";

const TIER_COLORS = {
  critical: "var(--critical)",
  high: "var(--high)",
  elevated: "var(--elevated)",
  low: "var(--low)",
  informational: "var(--info)",
};

const EVENT_COLORS = {
  observation: "var(--accent)",
  evidence: "#a855f7",
  risk_assessment: "var(--high)",
  analyst_action: "var(--low)",
};

function ScoreEvolutionChart({ timeline }) {
  const points = timeline
    .filter((t) => t.event_type === "risk_assessment" && typeof t.details?.score === "number")
    .map((t) => ({
      score: t.details.score,
      tier: t.details.tier,
      label: new Date(t.timestamp).toLocaleString(),
    }));

  if (points.length === 0) return null;

  const w = 520;
  const h = 110;
  const padX = 28;
  const padY = 18;
  const plotW = w - padX * 2;
  const plotH = h - padY * 2;

  const coords = points.map((p, i) => ({
    ...p,
    x: points.length === 1 ? padX + plotW / 2 : padX + (i / (points.length - 1)) * plotW,
    y: padY + plotH - (p.score / 100) * plotH,
  }));

  const polyline = coords.map((c) => `${c.x},${c.y}`).join(" ");

  return (
    <div style={{ marginBottom: 14 }}>
      <div style={{ fontSize: "0.78rem", color: "var(--muted)", marginBottom: 6 }}>
        Risk Score Progression ({points.length} assessment{points.length > 1 ? "s" : ""})
      </div>
      <svg
        viewBox={`0 0 ${w} ${h}`}
        style={{ width: "100%", height: 110, background: "var(--bg)", border: "1px solid var(--border)", borderRadius: 6 }}
      >
        {[25, 50, 75].map((lvl) => {
          const y = padY + plotH - (lvl / 100) * plotH;
          return (
            <g key={lvl}>
              <line x1={padX} y1={y} x2={w - padX} y2={y} stroke="#24324a" strokeDasharray="3 3" />
              <text x={4} y={y + 3} fill="#64748b" fontSize="9" fontFamily="monospace">{lvl}</text>
            </g>
          );
        })}
        {coords.length > 1 && (
          <polyline fill="none" stroke="var(--high)" strokeWidth="2.2" points={polyline} />
        )}
        {coords.map((c, idx) => (
          <g key={idx}>
            <circle cx={c.x} cy={c.y} r="4.5" fill={TIER_COLORS[c.tier] || "var(--accent)"} stroke="#0b111b" strokeWidth="1.5" />
            <text x={c.x} y={c.y - 8} textAnchor="middle" fill="#e6edf7" fontSize="9.5" fontFamily="monospace">
              {c.score}
            </text>
          </g>
        ))}
      </svg>
    </div>
  );
}

export default function InvestigationDrawer({ domainId, onClose }) {
  const [domain, setDomain] = useState(null);
  const [evidence, setEvidence] = useState([]);
  const [timeline, setTimeline] = useState([]);
  const [graph, setGraph] = useState(null);

  useEffect(() => {
    if (!domainId) return;
    Promise.all([
      api.getDomain(domainId),
      api.getEvidence(domainId),
      api.getTimeline(domainId),
      api.getRelationships(domainId),
    ]).then(([d, e, t, g]) => {
      setDomain(d);
      setEvidence(e);
      setTimeline(t);
      setGraph(g);
    });
  }, [domainId]);

  if (!domainId) return null;

  const factors = domain?.latest_assessment?.factors || [];
  const maxFactorPts = Math.max(1, ...factors.map((f) => f.points || 0));

  return (
    <div className="drawer-backdrop" onClick={onClose}>
      <div className="drawer" onClick={(e) => e.stopPropagation()}>
        <div className="drawer-header">
          <h2 className="mono" style={{ margin: 0, fontSize: "1.15rem", wordBreak: "break-all" }}>
            {domain?.normalized_domain || "Loading..."}
          </h2>
          <button className="btn btn-secondary" onClick={onClose}>Close</button>
        </div>

        {domain && (
          <>
            <div style={{ margin: "12px 0", display: "flex", gap: 10, alignItems: "center", flexWrap: "wrap" }}>
              <TierBadge tier={domain.latest_assessment?.tier} />
              <span className="mono">Score: {domain.latest_assessment?.score ?? "—"}/100</span>
              <span style={{ color: "var(--muted)" }}>Matched: {domain.matched_bank_name || "None"}</span>
              {domain.is_demo_data && <span className="badge badge-demo">DEMO DATA</span>}
            </div>

            <div className="panel">
              <h4 style={{ marginTop: 0 }}>Explainable Risk Factors ({domain.latest_assessment?.ruleset_version})</h4>
              <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                {factors.map((f, i) => (
                  <div key={i} style={{ fontSize: "0.84rem" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 3 }}>
                      <span>[{f.family}] {f.reason}</span>
                      <strong className="mono" style={{ color: "var(--high)" }}>+{f.points}</strong>
                    </div>
                    <div style={{ height: 6, background: "var(--surface-2)", borderRadius: 3, overflow: "hidden" }}>
                      <div
                        style={{
                          width: `${((f.points || 0) / maxFactorPts) * 100}%`,
                          height: "100%",
                          background: TIER_COLORS[domain.latest_assessment?.tier] || "var(--accent)",
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
              {(domain.latest_assessment?.unavailable_checks || []).length > 0 && (
                <div style={{ marginTop: 10, fontSize: "0.82rem", color: "var(--elevated)" }}>
                  Unavailable checks: {domain.latest_assessment.unavailable_checks.map((u) => `${u.signal_family} (${u.status})`).join(", ")}
                </div>
              )}
            </div>

            <div className="panel">
              <h4 style={{ marginTop: 0 }}>Relationship Graph (2-Hop NetworkX)</h4>
              <p style={{ fontSize: "0.78rem", color: "var(--muted)", marginTop: 0 }}>{graph?.disclaimer}</p>
              <RelationshipGraph graph={graph} />
            </div>

            <div className="panel">
              <h4 style={{ marginTop: 0 }}>Temporal Intelligence Timeline</h4>
              <ScoreEvolutionChart timeline={timeline} />
              <div style={{ borderLeft: "2px solid var(--border)", paddingLeft: 14, marginLeft: 6 }}>
                {timeline.map((t, i) => (
                  <div key={i} style={{ position: "relative", paddingBottom: 10, fontSize: "0.82rem" }}>
                    <span
                      style={{
                        position: "absolute",
                        left: -20,
                        top: 5,
                        width: 10,
                        height: 10,
                        borderRadius: "50%",
                        background: EVENT_COLORS[t.event_type] || "var(--muted)",
                        border: "2px solid var(--surface)",
                      }}
                    />
                    <div className="mono" style={{ fontSize: "0.74rem", color: "var(--muted)" }}>
                      {new Date(t.timestamp).toLocaleString()}
                    </div>
                    <div><strong>{t.title}</strong></div>
                  </div>
                ))}
              </div>
            </div>

            <div className="panel">
              <h4 style={{ marginTop: 0 }}>Evidence Explorer ({evidence.length})</h4>
              {evidence.map((ev) => (
                <div key={ev.id} style={{ borderBottom: "1px solid var(--border)", padding: "8px 0", fontSize: "0.84rem" }}>
                  <div>
                    <strong>{ev.signal_family.toUpperCase()}</strong> · <span className="mono">{ev.source}</span> ·{" "}
                    <span style={{ color: ev.availability_status === "available" ? "var(--low)" : "var(--elevated)" }}>
                      {ev.availability_status}
                    </span>
                  </div>
                  <pre className="mono" style={{ fontSize: "0.75rem", whiteSpace: "pre-wrap", color: "var(--muted)", margin: "4px 0 0" }}>
                    {JSON.stringify(ev.value)}
                  </pre>
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
