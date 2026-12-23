"""End-to-end API integration test: bank creation -> discovery -> scoring -> alert -> disposition."""


def test_full_e2e_investigation_lifecycle(client):
    # 1. Create synthetic bank
    bank_resp = client.post(
        "/api/v1/banks",
        json={
            "name": "Continental Demo Bank",
            "country_code": "DE",
            "aliases": ["ContinentalBank"],
            "official_domains": ["continentalbank.example"],
            "is_demo_data": True,
        },
        headers={"x-actor-role": "admin"},
    )
    assert bank_resp.status_code == 201
    bank_id = bank_resp.json()["id"]

    # 2. Trigger discovery with both an allowlisted official domain and a suspicious lookalike
    disc_resp = client.post(
        "/api/v1/discovery/jobs",
        json={
            "mode": "ingest",
            "domains": ["continentalbank.example", "cоntinentalbank-login.example"],
            "source": "pytest_e2e",
            "run_enrichment": False,
            "is_demo_data": True,
        },
        headers={"x-actor-role": "analyst"},
    )
    assert disc_resp.status_code == 202
    disc_data = disc_resp.json()
    assert disc_data["skipped_allowlisted"] == 1
    assert disc_data["ingested_count"] == 1
    cand_id = disc_data["candidate_ids"][0]

    # 3. Inspect domain profile, evidence, timeline, relationships
    dom_resp = client.get(f"/api/v1/domains/{cand_id}")
    assert dom_resp.status_code == 200
    dom_data = dom_resp.json()
    assert dom_data["matched_bank_id"] == bank_id
    assert dom_data["latest_assessment"]["score"] >= 50

    ev_resp = client.get(f"/api/v1/domains/{cand_id}/evidence")
    assert ev_resp.status_code == 200
    assert len(ev_resp.json()) >= 1

    tl_resp = client.get(f"/api/v1/domains/{cand_id}/timeline")
    assert tl_resp.status_code == 200
    assert len(tl_resp.json()) >= 3

    rel_resp = client.get(f"/api/v1/domains/{cand_id}/relationships")
    assert rel_resp.status_code == 200
    assert "disclaimer" in rel_resp.json()

    # 4. Verify alert was created and record analyst disposition
    alerts_resp = client.get("/api/v1/alerts")
    assert alerts_resp.status_code == 200
    alerts = [a for a in alerts_resp.json() if a["candidate_id"] == cand_id]
    assert len(alerts) == 1
    alert_id = alerts[0]["id"]

    disp_resp = client.post(
        f"/api/v1/alerts/{alert_id}/disposition",
        json={"disposition": "confirmed_impersonation", "note": "Synthetic E2E homoglyph + login token"},
        headers={"x-actor-id": "soc-lead", "x-actor-role": "analyst"},
    )
    assert disp_resp.status_code == 200
    assert disp_resp.json()["disposition"] == "confirmed_impersonation"

    # 5. Verify candidate lifecycle updated
    dom_after = client.get(f"/api/v1/domains/{cand_id}").json()
    assert dom_after["lifecycle_status"] == "confirmed_impersonation"
