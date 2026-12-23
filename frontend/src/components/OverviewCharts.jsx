import React from "react";

const TIER_META = [
  { key: "critical", label: "Critical", color: "var(--critical)" },
  { key: "high", label: "High", color: "var(--high)" },
  { key: "elevated", label: "Elevated", color: "var(--elevated)" },
  { key: "low", label: "Low", color: "var(--low)" },
  { key: "informational", label: "Info", color: "var(--info)" },
];

export default function OverviewCharts({ domains, onSelectDomain }) {
  const tierCounts = TIER_META.map((t) => ({
    ...t,
    count: domains.filter((d) => (d.latest_assessment?.tier || "informational") === t.key).length,
  }));
  const total = Math.max(domains.length, 1);

  const familyTotals = {};
  for (const d of domains) {
    for (const f of d.latest_assessment?.factors || []) {
      const fam = f.family || "other";
      familyTotals[fam] = (familyTotals[fam] || 0) + 1;
    }
  }
  const familyEntries = Object.entries(familyTotals).sort((a, b) => b[1] - a[1]);
  const maxFamilyCount = Math.max(1, ...familyEntries.map(([, c]) => c));

  const sortedDomains = [...domains].sort(
    (a, b) => (b.latest_assessment?.score ?? 0) - (a.latest_assessment?.score ?? 0)
  );

  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: 16, marginBottom: 18 }}>
      <div className="panel" style={{ marginBottom: 0 }}>
        <h3 style={{ marginTop: 0, marginBottom: 12 }}>Risk Tier Distribution</h3>
        <div style={{ display: "flex", height: 14, borderRadius: 7, overflow: "hidden", background: "var(--surface-2)", marginBottom: 14 }}>
          {tierCounts.map((t) =>
            t.count > 0 ? (
              <div
                key={t.key}
                title={`${t.label}: ${t.count}`}
                style={{ width: `${(t.count / total) * 100}%`, background: t.color }}
              />
            ) : null
          )}
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {tierCounts.map((t) => (
            <div key={t.key} style={{ display: "flex", alignItems: "center", gap: 10, fontSize: "0.82rem" }}>
              <span style={{ width: 78, color: "var(--muted)" }}>{t.label}</span>
              <div style={{ flex: 1, height: 8, background: "var(--surface-2)", borderRadius: 4, overflow: "hidden" }}>
                <div style={{ width: `${(t.count / total) * 100}%`, height: "100%", background: t.color }} />
              </div>
              <span className="mono" style={{ width: 24, textAlign: "right" }}>{t.count}</span>
            </div>
          ))}
        </div>

        <h4 style={{ marginTop: 18, marginBottom: 10, fontSize: "0.85rem", color: "var(--muted)", textTransform: "uppercase" }}>
          Active Threat Signals
        </h4>
        {familyEntries.length === 0 ? (
          <div style={{ fontSize: "0.82rem", color: "var(--muted)" }}>No contributing signals yet.</div>
        ) : (
          <div style={{ display: "flex", flexDirection: "column", gap: 7 }}>
            {familyEntries.map(([fam, count]) => (
              <div key={fam} style={{ display: "flex", alignItems: "center", gap: 10, fontSize: "0.82rem" }}>
                <span className="mono" style={{ width: 92, color: "var(--text)" }}>{fam}</span>
                <div style={{ flex: 1, height: 8, background: "var(--surface-2)", borderRadius: 4, overflow: "hidden" }}>
                  <div style={{ width: `${(count / maxFamilyCount) * 100}%`, height: "100%", background: "var(--accent)" }} />
                </div>
                <span className="mono" style={{ width: 24, textAlign: "right" }}>{count}</span>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="panel" style={{ marginBottom: 0 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 12 }}>
          <h3 style={{ margin: 0 }}>Candidate Risk Scores</h3>
          <span style={{ fontSize: "0.75rem", color: "var(--muted)" }}>Click a bar to investigate</span>
        </div>
        <div style={{ position: "relative", display: "flex", flexDirection: "column", gap: 10 }}>
          {sortedDomains.map((d) => {
            const score = d.latest_assessment?.score ?? 0;
            const tier = d.latest_assessment?.tier || "informational";
            const color = TIER_META.find((t) => t.key === tier)?.color || "var(--info)";
            return (
              <div
                key={d.id}
                onClick={() => onSelectDomain(d.id)}
                style={{ cursor: "pointer" }}
                title={`Investigate ${d.normalized_domain} (${score}/100)`}
              >
                <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.8rem", marginBottom: 3 }}>
                  <span className="mono" style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", maxWidth: "78%" }}>
                    {d.normalized_domain}
                  </span>
                  <span className="mono" style={{ color }}>{score}/100</span>
                </div>
                <div style={{ position: "relative", height: 10, background: "var(--surface-2)", borderRadius: 5, overflow: "hidden" }}>
                  <div style={{ width: `${score}%`, height: "100%", background: color, borderRadius: 5, transition: "width 0.25s ease" }} />
                  <div style={{ position: "absolute", left: "50%", top: 0, bottom: 0, width: 1, background: "rgba(255,255,255,0.18)" }} />
                  <div style={{ position: "absolute", left: "75%", top: 0, bottom: 0, width: 1, background: "rgba(255,255,255,0.28)" }} />
                </div>
              </div>
            );
          })}
          {sortedDomains.length === 0 && (
            <div style={{ fontSize: "0.84rem", color: "var(--muted)" }}>No candidates scored yet.</div>
          )}
        </div>
      </div>
    </div>
  );
}
