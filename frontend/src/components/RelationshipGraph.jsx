import React, { useEffect, useMemo, useRef, useState } from "react";

const NODE_COLORS = {
  CandidateDomain: "#38bdf8",
  OfficialDomain: "#22c55e",
  IPAddress: "#f97316",
  Nameserver: "#a855f7",
  Certificate: "#eab308",
  VisualHash: "#ec4899",
};

const NODE_SHORT = {
  CandidateDomain: "DOM",
  OfficialDomain: "OFF",
  IPAddress: "IP",
  Nameserver: "NS",
  Certificate: "CRT",
  VisualHash: "VIS",
};

function computeLayout(nodes, edges, rootId) {
  const width = 640;
  const height = 370;
  const cx = width / 2;
  const cy = height / 2;

  const firstHopIds = new Set();
  for (const e of edges) {
    if (e.source === rootId) firstHopIds.add(e.target);
    if (e.target === rootId) firstHopIds.add(e.source);
  }

  const hop1 = nodes.filter((n) => n.id !== rootId && firstHopIds.has(n.id));
  const hop2 = nodes.filter((n) => n.id !== rootId && !firstHopIds.has(n.id));

  const positions = {};
  if (rootId) {
    positions[rootId] = { x: cx, y: cy };
  }

  hop1.forEach((n, idx) => {
    const angle = (2 * Math.PI * idx) / Math.max(hop1.length, 1) - Math.PI / 2;
    positions[n.id] = {
      x: cx + 115 * Math.cos(angle),
      y: cy + 95 * Math.sin(angle),
    };
  });

  hop2.forEach((n, idx) => {
    const angle = (2 * Math.PI * idx) / Math.max(hop2.length, 1) - Math.PI / 4;
    positions[n.id] = {
      x: cx + 225 * Math.cos(angle),
      y: cy + 145 * Math.sin(angle),
    };
  });

  return positions;
}

export default function RelationshipGraph({ graph }) {
  const nodes = graph?.nodes || [];
  const edges = graph?.edges || [];
  const rootId = graph?.root_id;

  const [positions, setPositions] = useState({});
  const [selectedId, setSelectedId] = useState(null);
  const draggingRef = useRef(null);
  const svgRef = useRef(null);

  useEffect(() => {
    setPositions(computeLayout(nodes, edges, rootId));
    setSelectedId(rootId || null);
  }, [graph]);

  const selectedNode = useMemo(
    () => nodes.find((n) => n.id === selectedId) || null,
    [nodes, selectedId]
  );

  const selectedEdges = useMemo(
    () => edges.filter((e) => e.source === selectedId || e.target === selectedId),
    [edges, selectedId]
  );

  if (edges.length === 0) {
    return (
      <p style={{ fontSize: "0.84rem", color: "var(--muted)" }}>
        No shared infrastructure edges observed yet.
      </p>
    );
  }

  const getSvgCoords = (evt) => {
    const rect = svgRef.current?.getBoundingClientRect();
    if (!rect) return { x: 320, y: 185 };
    return {
      x: ((evt.clientX - rect.left) / rect.width) * 640,
      y: ((evt.clientY - rect.top) / rect.height) * 370,
    };
  };

  const handlePointerMove = (evt) => {
    if (!draggingRef.current) return;
    const { x, y } = getSvgCoords(evt);
    const id = draggingRef.current;
    setPositions((prev) => ({
      ...prev,
      [id]: { x: Math.max(28, Math.min(612, x)), y: Math.max(24, Math.min(346, y)) },
    }));
  };

  const handlePointerUp = () => {
    draggingRef.current = null;
  };

  return (
    <div>
      <div style={{ display: "flex", flexWrap: "wrap", gap: 10, marginBottom: 10, fontSize: "0.75rem" }}>
        {Object.entries(NODE_COLORS).map(([type, color]) => (
          <span key={type} style={{ display: "inline-flex", alignItems: "center", gap: 5, color: "var(--muted)" }}>
            <span style={{ width: 9, height: 9, borderRadius: "50%", background: color, display: "inline-block" }} />
            {type}
          </span>
        ))}
        <span style={{ marginLeft: "auto", color: "var(--muted)" }}>Drag nodes to rearrange</span>
      </div>

      <svg
        ref={svgRef}
        viewBox="0 0 640 370"
        onPointerMove={handlePointerMove}
        onPointerUp={handlePointerUp}
        onPointerLeave={handlePointerUp}
        style={{
          width: "100%",
          height: 320,
          background: "var(--bg)",
          border: "1px solid var(--border)",
          borderRadius: 6,
          userSelect: "none",
          touchAction: "none",
        }}
      >
        <defs>
          <marker id="arrow" viewBox="0 0 10 10" refX="22" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#4b6284" />
          </marker>
          <marker id="arrow-active" viewBox="0 0 10 10" refX="22" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#38bdf8" />
          </marker>
        </defs>

        {edges.map((ed, idx) => {
          const p1 = positions[ed.source];
          const p2 = positions[ed.target];
          if (!p1 || !p2) return null;
          const isHighlighted = ed.source === selectedId || ed.target === selectedId;
          const mx = (p1.x + p2.x) / 2;
          const my = (p1.y + p2.y) / 2;
          return (
            <g key={idx}>
              <line
                x1={p1.x}
                y1={p1.y}
                x2={p2.x}
                y2={p2.y}
                stroke={isHighlighted ? "#38bdf8" : "#334766"}
                strokeWidth={isHighlighted ? 2 : 1.2}
                strokeOpacity={selectedId && !isHighlighted ? 0.35 : 0.9}
                markerEnd={isHighlighted ? "url(#arrow-active)" : "url(#arrow)"}
              />
              <text
                x={mx}
                y={my - 4}
                textAnchor="middle"
                fill={isHighlighted ? "#bae6fd" : "#6b82a3"}
                fontSize="8.5"
                fontFamily="monospace"
              >
                {ed.relation_type}
              </text>
            </g>
          );
        })}

        {nodes.map((n) => {
          const pos = positions[n.id];
          if (!pos) return null;
          const isRoot = n.id === rootId;
          const isSelected = n.id === selectedId;
          const fill = NODE_COLORS[n.entity_type] || "#64748b";
          const radius = isRoot ? 20 : 15;
          const shortLabel = n.label.length > 26 ? `${n.label.slice(0, 24)}…` : n.label;
          return (
            <g
              key={n.id}
              transform={`translate(${pos.x}, ${pos.y})`}
              style={{ cursor: "grab" }}
              onPointerDown={(e) => {
                e.stopPropagation();
                draggingRef.current = n.id;
                setSelectedId(n.id);
              }}
            >
              {isRoot && <circle r={radius + 5} fill="none" stroke="#ef4444" strokeWidth="1.8" strokeDasharray="3 2" />}
              {isSelected && <circle r={radius + 3} fill="none" stroke="#ffffff" strokeWidth="1.5" />}
              <circle r={radius} fill={fill} fillOpacity="0.22" stroke={fill} strokeWidth="2" />
              <text textAnchor="middle" dy="3" fill="#e6edf7" fontSize="8.5" fontWeight="700" fontFamily="monospace">
                {NODE_SHORT[n.entity_type] || "NOD"}
              </text>
              <text textAnchor="middle" y={radius + 12} fill="#cbd5e1" fontSize="9.5" fontFamily="monospace">
                {shortLabel}
              </text>
            </g>
          );
        })}
      </svg>

      {selectedNode && (
        <div
          style={{
            marginTop: 8,
            padding: "8px 10px",
            background: "var(--surface-2)",
            border: "1px solid var(--border)",
            borderRadius: 6,
            fontSize: "0.78rem",
          }}
        >
          <div>
            <strong>{selectedNode.entity_type}:</strong>{" "}
            <span className="mono">{selectedNode.label}</span>
          </div>
          <div style={{ color: "var(--muted)", marginTop: 3 }}>
            {selectedEdges.length} connected edge(s) · Sources:{" "}
            {[...new Set(selectedEdges.map((e) => e.provenance_source))].join(", ") || "—"}
          </div>
        </div>
      )}
    </div>
  );
}
