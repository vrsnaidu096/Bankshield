import React, { useMemo, useState } from "react";

// Approximate capital/financial-center coordinates [lon, lat] for ISO-2 country codes
const COUNTRY_COORDS = {
  US: [-98.5, 39.8], CA: [-106.3, 56.1], MX: [-102.5, 23.6], BR: [-51.9, -14.2],
  AR: [-63.6, -38.4], CL: [-71.5, -35.7], CO: [-74.3, 4.6], GB: [-1.5, 52.8],
  IE: [-8.2, 53.4], FR: [2.2, 46.2], DE: [10.4, 51.2], CH: [8.2, 46.8],
  NL: [5.3, 52.1], BE: [4.5, 50.5], ES: [-3.7, 40.4], PT: [-8.2, 39.4],
  IT: [12.6, 41.9], AT: [14.5, 47.5], SE: [18.6, 60.1], NO: [8.5, 60.5],
  DK: [9.5, 56.3], FI: [25.7, 61.9], PL: [19.1, 51.9], TR: [35.2, 38.9],
  AE: [54.4, 24.4], SA: [45.1, 23.9], IL: [34.8, 31.0], ZA: [22.9, -30.6],
  NG: [8.7, 9.1], KE: [37.9, -0.02], EG: [30.8, 26.8], IN: [78.9, 20.6],
  SG: [103.8, 1.35], MY: [101.9, 4.2], ID: [113.9, -0.8], TH: [100.9, 15.9],
  VN: [108.3, 14.1], PH: [121.8, 12.9], CN: [104.2, 35.9], HK: [114.2, 22.3],
  TW: [120.9, 23.7], JP: [138.3, 36.2], KR: [127.8, 35.9], AU: [133.8, -25.3],
  NZ: [174.9, -40.9],
};

// Simplified continent polygons in [lon, lat] for a crisp equirectangular backdrop (800x380)
const CONTINENTS = [
  // North America
  [[-168, 65], [-140, 70], [-95, 72], [-78, 62], [-55, 52], [-66, 44], [-80, 26], [-88, 21], [-83, 9], [-92, 14], [-105, 20], [-117, 32], [-125, 48], [-152, 60]],
  // Greenland
  [[-52, 60], [-42, 60], [-20, 72], [-35, 82], [-62, 78]],
  // South America
  [[-78, 10], [-62, 10], [-35, -6], [-40, -22], [-55, -35], [-68, -54], [-75, -46], [-72, -18], [-81, -5]],
  // Europe
  [[-9, 36], [3, 36], [15, 38], [26, 40], [32, 46], [42, 56], [30, 70], [16, 69], [5, 61], [8, 54], [-5, 48], [-9, 43]],
  // UK / Ireland
  [[-6, 50], [2, 51], [-1, 58], [-6, 57]],
  // Africa
  [[-17, 15], [-6, 36], [11, 37], [32, 31], [43, 12], [51, 12], [40, -10], [28, -33], [18, -34], [12, -16], [9, 4], [-8, 5]],
  // Asia
  [[27, 41], [42, 42], [52, 24], [60, 22], [72, 20], [78, 8], [88, 22], [103, 2], [109, 12], [121, 24], [122, 38], [132, 43], [142, 54], [165, 62], [175, 66], [130, 72], [80, 73], [58, 68], [45, 56], [32, 47]],
  // Japan / Maritime SE Asia hints
  [[130, 32], [141, 38], [145, 44], [138, 40]],
  [[96, 5], [105, -6], [116, -8], [118, 4]],
  // Australia
  [[114, -22], [129, -14], [142, -11], [153, -26], [149, -37], [136, -35], [116, -34]],
];

const TIER_RANK = { critical: 4, high: 3, elevated: 2, low: 1, informational: 0 };
const TIER_COLOR = {
  critical: "#ef4444",
  high: "#f97316",
  elevated: "#eab308",
  low: "#22c55e",
  informational: "#3b82f6",
};

function project(lon, lat, width = 800, height = 380) {
  const x = ((lon + 180) / 360) * width;
  const y = ((90 - lat) / 180) * height;
  return [x, y];
}

function polyToPath(points) {
  return (
    points
      .map(([lon, lat], idx) => {
        const [x, y] = project(lon, lat);
        return `${idx === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
      })
      .join(" ") + " Z"
  );
}

export default function WorldThreatMap({ banks, domains, onSelectDomain }) {
  const [selectedCountry, setSelectedCountry] = useState(null);

  const countryStats = useMemo(() => {
    const map = {};
    for (const b of banks) {
      const cc = (b.country_code || "").toUpperCase();
      if (!cc) continue;
      if (!map[cc]) {
        map[cc] = {
          countryCode: cc,
          banks: [],
          domains: [],
          maxScore: 0,
          maxTier: "informational",
          topDomainId: null,
        };
      }
      map[cc].banks.push(b);
    }

    const bankById = Object.fromEntries(banks.map((b) => [b.id, b]));
    for (const d of domains) {
      const bank = d.matched_bank_id ? bankById[d.matched_bank_id] : null;
      const cc = bank?.country_code?.toUpperCase();
      if (!cc || !map[cc]) continue;
      map[cc].domains.push(d);
      const score = d.latest_assessment?.score ?? 0;
      const tier = (d.latest_assessment?.tier || "informational").toLowerCase();
      if (score >= map[cc].maxScore) {
        map[cc].maxScore = score;
        map[cc].topDomainId = d.id;
      }
      if ((TIER_RANK[tier] ?? 0) > (TIER_RANK[map[cc].maxTier] ?? 0)) {
        map[cc].maxTier = tier;
      }
    }

    return Object.values(map).filter((entry) => COUNTRY_COORDS[entry.countryCode]);
  }, [banks, domains]);

  const activeEntry =
    countryStats.find((c) => c.countryCode === selectedCountry) || countryStats[0] || null;

  return (
    <div className="panel">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10, marginBottom: 12 }}>
        <div>
          <h3 style={{ margin: 0 }}>Global Bank Coverage &amp; Threat Map</h3>
          <span style={{ fontSize: "0.78rem", color: "var(--muted)" }}>
            Monitoring {banks.length} institution(s) across {countryStats.length} region(s) · Click any marker to inspect
          </span>
        </div>
        <div style={{ display: "flex", gap: 12, fontSize: "0.74rem", color: "var(--muted)" }}>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
            <span style={{ width: 8, height: 8, borderRadius: "50%", background: TIER_COLOR.critical }} /> Critical
          </span>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
            <span style={{ width: 8, height: 8, borderRadius: "50%", background: TIER_COLOR.high }} /> High
          </span>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
            <span style={{ width: 8, height: 8, borderRadius: "50%", background: TIER_COLOR.elevated }} /> Elevated
          </span>
          <span style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
            <span style={{ width: 8, height: 8, borderRadius: "50%", background: TIER_COLOR.informational }} /> Monitored
          </span>
        </div>
      </div>

      <svg
        viewBox="0 0 800 380"
        style={{
          width: "100%",
          height: "auto",
          maxHeight: 310,
          background: "#030305",
          border: "1px solid var(--border)",
          borderRadius: 8,
          display: "block",
        }}
      >
        {/* Subtle dashed wireframe graticule */}
        {[-60, -30, 0, 30, 60].map((lat) => {
          const [, y] = project(0, lat);
          return <line key={`lat-${lat}`} x1={0} y1={y} x2={800} y2={y} stroke="rgba(255,255,255,0.06)" strokeDasharray="3 4" strokeWidth="1" />;
        })}
        {[-120, -60, 0, 60, 120].map((lon) => {
          const [x] = project(lon, 0);
          return <line key={`lon-${lon}`} x1={x} y1={0} x2={x} y2={380} stroke="rgba(255,255,255,0.06)" strokeDasharray="3 4" strokeWidth="1" />;
        })}

        {/* Wireframe continent outlines */}
        {CONTINENTS.map((poly, idx) => (
          <path
            key={idx}
            d={polyToPath(poly)}
            fill="rgba(255, 255, 255, 0.02)"
            stroke="rgba(255, 255, 255, 0.28)"
            strokeWidth="1"
          />
        ))}

        {/* Country threat markers */}
        {countryStats.map((c) => {
          const [lon, lat] = COUNTRY_COORDS[c.countryCode];
          const [cx, cy] = project(lon, lat);
          const color = TIER_COLOR[c.maxTier] || TIER_COLOR.informational;
          const isSelected = activeEntry?.countryCode === c.countryCode;
          const isHot = c.maxTier === "critical" || c.maxTier === "high";
          const radius = 5 + Math.min(c.domains.length * 1.5, 6);

          return (
            <g
              key={c.countryCode}
              transform={`translate(${cx}, ${cy})`}
              style={{ cursor: "pointer" }}
              onClick={() => setSelectedCountry(c.countryCode)}
            >
              {isHot && (
                <circle r={radius + 7} fill="none" stroke={color} strokeOpacity="0.45" strokeWidth="1.5">
                  <animate attributeName="r" values={`${radius + 2};${radius + 12};${radius + 2}`} dur="2.6s" repeatCount="indefinite" />
                  <animate attributeName="opacity" values="0.7;0.1;0.7" dur="2.6s" repeatCount="indefinite" />
                </circle>
              )}
              {isSelected && <circle r={radius + 4} fill="none" stroke="#ffffff" strokeWidth="1.5" />}
              <circle r={radius} fill={color} fillOpacity="0.88" stroke="#070c14" strokeWidth="1.5" />
              <text
                y={-radius - 5}
                textAnchor="middle"
                fill="#e2e8f0"
                fontSize="10"
                fontWeight="700"
                fontFamily="JetBrains Mono, monospace"
              >
                {c.countryCode}
              </text>
            </g>
          );
        })}
      </svg>

      {activeEntry && (
        <div
          style={{
            marginTop: 12,
            padding: "10px 14px",
            background: "var(--surface-2)",
            border: "1px solid var(--border)",
            borderRadius: 8,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            flexWrap: "wrap",
            gap: 10,
            fontSize: "0.83rem",
          }}
        >
          <div>
            <strong className="mono" style={{ color: "var(--accent)" }}>{activeEntry.countryCode}</strong>
            {" · "}
            <span>{activeEntry.banks.map((b) => b.name).join(", ")}</span>
            {" · "}
            <span style={{ color: "var(--muted)" }}>
              {activeEntry.domains.length} targeted candidate(s), max risk{" "}
              <strong className="mono" style={{ color: TIER_COLOR[activeEntry.maxTier] }}>
                {activeEntry.maxScore}/100
              </strong>
            </span>
          </div>
          {activeEntry.topDomainId && (
            <button className="btn btn-secondary" onClick={() => onSelectDomain(activeEntry.topDomainId)}>
              Investigate Top Threat
            </button>
          )}
        </div>
      )}
    </div>
  );
}
