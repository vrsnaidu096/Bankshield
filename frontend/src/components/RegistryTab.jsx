import React, { useState } from "react";
import { api } from "../api";

export default function RegistryTab({ banks, onRefresh }) {
  const [name, setName] = useState("");
  const [country, setCountry] = useState("GB");
  const [domain, setDomain] = useState("");
  const [aliases, setAliases] = useState("");
  const [isDemo, setIsDemo] = useState(false);
  const [error, setError] = useState("");

  async function handleCreate(e) {
    e.preventDefault();
    setError("");
    try {
      await api.createBank({
        name,
        country_code: country.toUpperCase(),
        official_domains: domain ? [domain] : [],
        aliases: aliases ? aliases.split(",").map((s) => s.trim()).filter(Boolean) : [],
        is_demo_data: isDemo,
      });
      setName("");
      setDomain("");
      setAliases("");
      onRefresh();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div>
      <div className="panel">
        <h3 style={{ marginTop: 0, marginBottom: 14 }}>Register Verified Bank Identity</h3>
        <form className="form-row" onSubmit={handleCreate}>
          <input placeholder="Bank Name" value={name} onChange={(e) => setName(e.target.value)} required style={{ minWidth: 200 }} />
          <input placeholder="Country (e.g. GB)" value={country} onChange={(e) => setCountry(e.target.value)} maxLength={2} style={{ width: 95 }} required />
          <input placeholder="Official Domain (e.g. bank.com)" value={domain} onChange={(e) => setDomain(e.target.value)} required style={{ minWidth: 210 }} />
          <input placeholder="Aliases (comma-separated)" value={aliases} onChange={(e) => setAliases(e.target.value)} style={{ minWidth: 200 }} />
          <label style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: "0.82rem", color: "var(--muted)" }}>
            <input type="checkbox" checked={isDemo} onChange={(e) => setIsDemo(e.target.checked)} /> Demo Data
          </label>
          <button className="btn" type="submit">Add Bank</button>
        </form>
        {error && <p style={{ color: "var(--critical)", marginBottom: 0 }}>{error}</p>}
      </div>

      <div className="panel">
        <h3 style={{ marginTop: 0, marginBottom: 14 }}>Global Bank Registry</h3>
        <table>
          <thead>
            <tr>
              <th>Institution</th>
              <th>Country</th>
              <th>Official Domains (Allowlisted)</th>
              <th>Aliases</th>
            </tr>
          </thead>
          <tbody>
            {banks.map((b) => (
              <tr key={b.id}>
                <td>
                  {b.name}
                  {b.is_demo_data && <span className="badge badge-demo">DEMO DATA</span>}
                </td>
                <td className="mono">{b.country_code}</td>
                <td className="mono">{(b.official_domains || []).map((d) => d.domain).join(", ")}</td>
                <td>{(b.aliases || []).join(", ") || "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
