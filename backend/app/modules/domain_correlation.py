"""Domain correlation module using NetworkX and persisted Relationship edges."""
from datetime import datetime, timezone
from uuid import UUID

import networkx as nx
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import CandidateDomain, Evidence, Relationship
from app.schemas import RelationshipEdgeOut, RelationshipGraphOut, RelationshipNodeOut


def _upsert_edge(
    db: Session,
    src_type: str,
    src_id: str,
    tgt_type: str,
    tgt_id: str,
    rel_type: str,
    source: str,
) -> None:
    existing = db.scalar(
        select(Relationship).where(
            Relationship.source_entity_id == src_id,
            Relationship.target_entity_id == tgt_id,
            Relationship.relation_type == rel_type,
        )
    )
    if existing is None:
        db.add(
            Relationship(
                source_entity_type=src_type,
                source_entity_id=src_id,
                target_entity_type=tgt_type,
                target_entity_id=tgt_id,
                relation_type=rel_type,
                provenance_source=source,
                observed_at=datetime.now(timezone.utc),
            )
        )


def sync_candidate_relationships(db: Session, candidate: CandidateDomain, evidence_items: list[Evidence]) -> None:
    """Extract observable infrastructure relationships from evidence into PostgreSQL."""
    dom_node = f"domain:{candidate.normalized_domain}"
    for ev in evidence_items:
        if ev.availability_status != "available":
            continue
        val = ev.value or {}
        if ev.signal_family == "dns":
            recs = val.get("records") or {}
            for ip in (recs.get("A") or []) + (recs.get("AAAA") or []):
                _upsert_edge(db, "CandidateDomain", dom_node, "IPAddress", f"ip:{ip}", "RESOLVES_TO", ev.source)
            for ns in recs.get("NS") or []:
                _upsert_edge(db, "CandidateDomain", dom_node, "Nameserver", f"ns:{ns}", "USES_NS", ev.source)
        elif ev.signal_family == "certificate" and val.get("serial_number"):
            _upsert_edge(
                db,
                "CandidateDomain",
                dom_node,
                "Certificate",
                f"cert:{val['serial_number']}",
                "SHARES_CERT",
                ev.source,
            )
        elif ev.signal_family == "visual" and val.get("perceptual_dhash"):
            _upsert_edge(
                db,
                "CandidateDomain",
                dom_node,
                "VisualHash",
                f"dhash:{val['perceptual_dhash']}",
                "VISUALLY_SIMILAR_TO",
                ev.source,
            )
    db.commit()


def build_relationship_graph(db: Session, candidate_id: UUID) -> RelationshipGraphOut:
    """Build a 2-hop NetworkX neighborhood graph around a candidate domain."""
    candidate = db.get(CandidateDomain, candidate_id)
    if not candidate:
        raise ValueError("Candidate domain not found")

    root_id = f"domain:{candidate.normalized_domain}"
    first_hop = db.scalars(
        select(Relationship).where(
            or_(Relationship.source_entity_id == root_id, Relationship.target_entity_id == root_id)
        )
    ).all()

    neighbor_ids = {r.target_entity_id for r in first_hop} | {r.source_entity_id for r in first_hop}
    second_hop = []
    if neighbor_ids:
        second_hop = db.scalars(
            select(Relationship).where(
                or_(Relationship.source_entity_id.in_(neighbor_ids), Relationship.target_entity_id.in_(neighbor_ids))
            )
        ).all()

    graph = nx.DiGraph()
    graph.add_node(root_id, entity_type="CandidateDomain", label=candidate.normalized_domain)

    edges_out: list[RelationshipEdgeOut] = []
    seen_edges: set[tuple[str, str, str]] = set()
    for rel in list(first_hop) + list(second_hop):
        graph.add_node(rel.source_entity_id, entity_type=rel.source_entity_type, label=rel.source_entity_id.split(":", 1)[-1])
        graph.add_node(rel.target_entity_id, entity_type=rel.target_entity_type, label=rel.target_entity_id.split(":", 1)[-1])
        key = (rel.source_entity_id, rel.target_entity_id, rel.relation_type)
        if key not in seen_edges:
            seen_edges.add(key)
            graph.add_edge(rel.source_entity_id, rel.target_entity_id, relation_type=rel.relation_type)
            edges_out.append(
                RelationshipEdgeOut(
                    source=rel.source_entity_id,
                    target=rel.target_entity_id,
                    relation_type=rel.relation_type,
                    provenance_source=rel.provenance_source,
                    observed_at=rel.observed_at,
                )
            )

    nodes_out = [
        RelationshipNodeOut(id=nid, entity_type=attrs.get("entity_type", "Entity"), label=attrs.get("label", nid))
        for nid, attrs in graph.nodes(data=True)
    ]
    return RelationshipGraphOut(candidate_domain=candidate.normalized_domain, nodes=nodes_out, edges=edges_out)
