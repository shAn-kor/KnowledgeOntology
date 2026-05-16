from __future__ import annotations

import html
import json
import math
from dataclasses import dataclass, field, asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ONTOLOGY_DIR = ROOT / "ontology"
TBOX_PATH = ONTOLOGY_DIR / "tbox.json"
ABOX_PATH = ONTOLOGY_DIR / "abox.json"
CHANGELOG_PATH = ONTOLOGY_DIR / "changelog.jsonl"
DEMO_CASES_PATH = ONTOLOGY_DIR / "demo-cases.json"

DEMO_CASES = {
    "oauth": {
        "title": "OAuth Study",
        "q": "OAuth",
        "entities": [
            {"id": "ws-demo", "type": "Workspace", "name": "Demo Workspace", "fields": {"name": "Demo Workspace"}},
            {"id": "proj-auth-101", "type": "Project", "name": "Auth 101", "fields": {"name": "Auth 101"}},
            {"id": "study-oauth", "type": "StudyContext", "name": "OAuth Study", "fields": {"name": "OAuth Study"}},
            {"id": "meet-oauth-1", "type": "Meeting", "name": "OAuth Notes Meeting", "fields": {"name": "OAuth Notes Meeting", "date": "2026-05-16"}},
            {"id": "concept-oauth", "type": "Concept", "name": "OAuth", "fields": {"name": "OAuth"}},
            {"id": "concept-token", "type": "Concept", "name": "Access Token", "fields": {"name": "Access Token"}},
            {"id": "art-oauth-note", "type": "KnowledgeArtifact", "name": "oauth-note.md", "fields": {"name": "oauth-note.md", "source": "file:///demo/oauth-note.md", "format": "markdown"}},
            {"id": "dec-pkce", "type": "Decision", "name": "Use PKCE for OAuth", "fields": {"name": "Use PKCE for OAuth"}},
            {"id": "claim-token-short", "type": "Claim", "name": "Access tokens are short-lived", "fields": {"name": "Access tokens are short-lived"}},
            {"id": "fmt-markdown", "type": "ArtifactFormat", "name": "markdown", "fields": {"name": "markdown"}},
            {"id": "src-oauth", "type": "ArtifactSource", "name": "OAuth Note Source", "fields": {"uri": "file:///demo/oauth-note.md"}},
        ],
        "relations": [
            {"type": "belongs_to", "source": "proj-auth-101", "target": "ws-demo"},
            {"type": "belongs_to", "source": "study-oauth", "target": "ws-demo"},
            {"type": "belongs_to", "source": "meet-oauth-1", "target": "study-oauth"},
            {"type": "depends_on", "source": "proj-auth-101", "target": "concept-oauth"},
            {"type": "explains", "source": "art-oauth-note", "target": "concept-oauth"},
            {"type": "references", "source": "art-oauth-note", "target": "concept-token"},
            {"type": "discusses", "source": "meet-oauth-1", "target": "concept-oauth"},
            {"type": "discusses", "source": "meet-oauth-1", "target": "dec-pkce"},
            {"type": "supports", "source": "art-oauth-note", "target": "dec-pkce"},
            {"type": "references", "source": "claim-token-short", "target": "concept-token"},
            {"type": "derived_from", "source": "claim-token-short", "target": "art-oauth-note"},
        ]
    },
    "study": {
        "title": "Study Notes",
        "q": "graph",
        "entities": [
            {"id": "ws-study", "type": "Workspace", "name": "Study Workspace", "fields": {"name": "Study Workspace"}},
            {"id": "proj-graph", "type": "Project", "name": "Graph Basics", "fields": {"name": "Graph Basics"}},
            {"id": "study-graphs", "type": "StudyContext", "name": "Graph Study", "fields": {"name": "Graph Study"}},
            {"id": "meet-graph", "type": "Meeting", "name": "Graph Study Session", "fields": {"name": "Graph Study Session", "date": "2026-05-15"}},
            {"id": "concept-graph", "type": "Concept", "name": "Graph", "fields": {"name": "Graph"}},
            {"id": "concept-node", "type": "Concept", "name": "Node", "fields": {"name": "Node"}},
            {"id": "art-graph-note", "type": "KnowledgeArtifact", "name": "graph-note.md", "fields": {"name": "graph-note.md", "source": "file:///demo/graph-note.md", "format": "markdown"}},
            {"id": "art-graph-summary", "type": "KnowledgeArtifact", "name": "graph-summary.md", "fields": {"name": "graph-summary.md", "source": "file:///demo/graph-summary.md", "format": "markdown"}},
        ],
        "relations": [
            {"type": "belongs_to", "source": "proj-graph", "target": "ws-study"},
            {"type": "belongs_to", "source": "study-graphs", "target": "ws-study"},
            {"type": "belongs_to", "source": "meet-graph", "target": "study-graphs"},
            {"type": "depends_on", "source": "proj-graph", "target": "concept-graph"},
            {"type": "explains", "source": "art-graph-note", "target": "concept-graph"},
            {"type": "explains", "source": "art-graph-summary", "target": "concept-node"},
            {"type": "discusses", "source": "meet-graph", "target": "concept-graph"},
            {"type": "discusses", "source": "meet-graph", "target": "concept-node"},
        ]
    },
    "planning": {
        "title": "Planning Board",
        "q": "plan",
        "entities": [
            {"id": "ws-plan", "type": "Workspace", "name": "Planning Workspace", "fields": {"name": "Planning Workspace"}},
            {"id": "proj-plan", "type": "Project", "name": "Roadmap Planning", "fields": {"name": "Roadmap Planning"}},
            {"id": "study-plan", "type": "StudyContext", "name": "Planning Notes", "fields": {"name": "Planning Notes"}},
            {"id": "concept-plan", "type": "Concept", "name": "Planning", "fields": {"name": "Planning"}},
            {"id": "concept-scope", "type": "Concept", "name": "Scope", "fields": {"name": "Scope"}},
            {"id": "dec-mvp", "type": "Decision", "name": "Keep MVP small", "fields": {"name": "Keep MVP small"}},
            {"id": "art-plan-note", "type": "KnowledgeArtifact", "name": "plan-note.md", "fields": {"name": "plan-note.md", "source": "file:///demo/plan-note.md", "format": "markdown"}},
        ],
        "relations": [
            {"type": "belongs_to", "source": "proj-plan", "target": "ws-plan"},
            {"type": "belongs_to", "source": "study-plan", "target": "ws-plan"},
            {"type": "depends_on", "source": "proj-plan", "target": "concept-plan"},
            {"type": "depends_on", "source": "proj-plan", "target": "concept-scope"},
            {"type": "explains", "source": "art-plan-note", "target": "concept-plan"},
            {"type": "supports", "source": "art-plan-note", "target": "dec-mvp"},
            {"type": "discusses", "source": "dec-mvp", "target": "concept-scope"},
        ]
    }
}



@dataclass
class ValidationIssue:
    kind: str
    message: str
    entity_id: str | None = None
    relation_type: str | None = None


@dataclass
class Graph:
    entities: dict[str, dict[str, Any]] = field(default_factory=dict)
    relations: list[dict[str, Any]] = field(default_factory=list)
    out_edges: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    in_edges: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    tbox: dict[str, Any] = field(default_factory=dict)


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_demo_cases() -> dict[str, Any]:
    if DEMO_CASES_PATH.exists():
        return load_json(DEMO_CASES_PATH)
    return {}


def load_changelog() -> list[dict[str, Any]]:
    if not CHANGELOG_PATH.exists():
        return []
    events = []
    for line in CHANGELOG_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return events


def build_graph(case_key: str | None = None) -> Graph:
    demo_cases = load_demo_cases()
    if case_key and case_key in demo_cases:
        data = demo_cases[case_key]
        tbox = load_json(TBOX_PATH)
        abox = {"entities": data["entities"], "relations": data["relations"]}
    else:
        tbox = load_json(TBOX_PATH)
        abox = load_json(ABOX_PATH)
    g = Graph(tbox=tbox)
    for e in abox.get("entities", []):
        g.entities[e["id"]] = e
    for r in abox.get("relations", []):
        g.relations.append(r)
        g.out_edges.setdefault(r["source"], []).append(r)
        g.in_edges.setdefault(r["target"], []).append(r)
    return g


def validate(g: Graph) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    entity_types = g.tbox.get("entity_types", {})
    relation_types = g.tbox.get("relation_types", {})

    concept_names: dict[str, str] = {}
    for eid, entity in g.entities.items():
        etype = entity.get("type")
        if etype not in entity_types:
            issues.append(ValidationIssue("unknown_entity_type", f"Unknown entity type: {etype}", eid))
            continue
        required = entity_types[etype].get("required_fields", [])
        fields = entity.get("fields", {})
        for f in required:
            if f not in fields or fields[f] in (None, ""):
                issues.append(ValidationIssue("missing_field", f"Missing required field '{f}'", eid))
        if etype == "Concept":
            name = (entity.get("name") or "").strip().lower()
            if name in concept_names:
                issues.append(ValidationIssue("duplicate_concept", f"Duplicate concept name: {entity.get('name')}", eid))
            else:
                concept_names[name] = eid

    for rel in g.relations:
        rtype = rel.get("type")
        if rtype not in relation_types:
            issues.append(ValidationIssue("unknown_relation_type", f"Unknown relation type: {rtype}", relation_type=rtype))
            continue
        src = g.entities.get(rel.get("source"))
        tgt = g.entities.get(rel.get("target"))
        if not src:
            issues.append(ValidationIssue("missing_source", f"Missing source entity: {rel.get('source')}", relation_type=rtype))
            continue
        if not tgt:
            issues.append(ValidationIssue("missing_target", f"Missing target entity: {rel.get('target')}", relation_type=rtype))
            continue
        dom = relation_types[rtype].get("domain", [])
        rng = relation_types[rtype].get("range", [])
        if dom and src.get("type") not in dom:
            issues.append(ValidationIssue("domain_violation", f"Relation {rtype} cannot start from {src.get('type')}", src.get("id"), rtype))
        if rng and tgt.get("type") not in rng:
            issues.append(ValidationIssue("range_violation", f"Relation {rtype} cannot point to {tgt.get('type')}", tgt.get("id"), rtype))

    referenced = set()
    for rel in g.relations:
        referenced.add(rel.get("source"))
        referenced.add(rel.get("target"))
    for eid, entity in g.entities.items():
        if entity.get("type") not in {"Workspace", "ContextPack", "ArtifactSource", "ArtifactFormat"} and eid not in referenced:
            issues.append(ValidationIssue("orphan_entity", f"Orphan entity: {eid}", eid))
    return issues


def related_for_concept(g: Graph, concept_id: str) -> dict[str, list[dict[str, Any]]]:
    items = {"projects": [], "meetings": [], "artifacts": [], "decisions": [], "claims": []}
    for rel in g.in_edges.get(concept_id, []):
        src = g.entities.get(rel["source"])
        if not src:
            continue
        bucket = {
            "Project": "projects",
            "Meeting": "meetings",
            "KnowledgeArtifact": "artifacts",
            "Decision": "decisions",
            "Claim": "claims",
        }.get(src["type"])
        if bucket:
            items[bucket].append(src)
    return items


def context_pack(g: Graph, query: str) -> dict[str, Any]:
    q = query.strip().lower()
    concept = next((e for e in g.entities.values() if e.get("type") == "Concept" and q in e.get("name", "").lower()), None)
    if concept:
        related = related_for_concept(g, concept["id"])
        evidence_paths = [[ent["id"], concept["id"]] for bucket in related.values() for ent in bucket]
        return {
            "name": concept["name"],
            "query": query,
            "selected": concept,
            **related,
            "evidence_paths": evidence_paths,
        }

    project = next((e for e in g.entities.values() if e.get("type") == "Project" and q in e.get("name", "").lower()), None)
    if project:
        concepts = [g.entities[r["target"]] for r in g.out_edges.get(project["id"], []) if r["type"] == "depends_on" and r["target"] in g.entities]
        evidence_paths = [[project["id"], c["id"]] for c in concepts]
        related = {"projects": [project], "concepts": concepts, "meetings": [], "artifacts": [], "decisions": [], "claims": []}
        return {"name": project["name"], "query": query, "selected": project, **related, "evidence_paths": evidence_paths}

    return {"name": query, "query": query, "selected": None, "projects": [], "concepts": [], "meetings": [], "artifacts": [], "decisions": [], "claims": [], "evidence_paths": []}


def graph_nodes_and_edges(g: Graph, focus: str | None = None) -> dict[str, Any]:
    nodes = []
    edges = []
    for eid, entity in g.entities.items():
        nodes.append({
            "id": eid,
            "label": entity.get("name", eid),
            "type": entity.get("type"),
            "focus": eid == focus,
            "color": {
                "Concept": "#7dd3fc",
                "Project": "#c4b5fd",
                "Meeting": "#fca5a5",
                "KnowledgeArtifact": "#86efac",
                "Decision": "#fcd34d",
                "Claim": "#fdba74",
                "StudyContext": "#a7f3d0",
                "Workspace": "#94a3b8",
                "ArtifactSource": "#d8b4fe",
                "ArtifactFormat": "#cbd5e1",
                "ContextPack": "#f9a8d4",
            }.get(entity.get("type"), "#e2e8f0"),
        })
    for rel in g.relations:
        edges.append({"source": rel["source"], "target": rel["target"], "type": rel["type"]})
    return {"nodes": nodes, "edges": edges}


def tree_view(g: Graph) -> dict[str, list[str]]:
    tree: dict[str, list[str]] = {"Workspace": [], "Project": [], "StudyContext": [], "Meeting": [], "Concept": [], "KnowledgeArtifact": [], "Decision": [], "Claim": [], "ArtifactSource": [], "ArtifactFormat": [], "ContextPack": []}
    for entity in g.entities.values():
        tree.setdefault(entity.get("type", "Other"), []).append(entity.get("name", entity.get("id")))
    for key in tree:
        tree[key] = sorted(tree[key])
    return tree


HTML = """<!doctype html>
<html lang='en'>
<head>
  <meta charset='utf-8'>
  <meta name='viewport' content='width=device-width, initial-scale=1'>
  <title>Ontology Workbench</title>
  <style>
    :root {
      --bg: #0b1020;
      --panel: #111a31;
      --panel2: #0c1326;
      --border: #273455;
      --text: #e8ecff;
      --muted: #9ca8cf;
      --accent: #6f8bff;
    }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: var(--bg); color: var(--text); }
    header { padding: 18px 20px; border-bottom: 1px solid var(--border); background: linear-gradient(180deg, #111a31, #0e1529); }
    header h1 { margin: 0 0 6px; font-size: 22px; }
    header .sub { color: var(--muted); font-size: 14px; }
    .wrap { display: grid; grid-template-columns: 260px 1fr 320px; gap: 14px; padding: 14px; }
    .bottom { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; padding: 0 14px 14px; }
    .card { background: var(--panel); border: 1px solid var(--border); border-radius: 14px; padding: 14px; box-shadow: 0 10px 30px rgba(0,0,0,.18); }
    .card h2, .card h3 { margin: 0 0 10px; }
    .muted { color: var(--muted); }
    .pill { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 12px; background: #1f2a49; color: #dbe3ff; margin-right: 6px; }
    .row { display: flex; gap: 10px; align-items: center; }
    input { width: 100%; padding: 10px 12px; border-radius: 10px; border: 1px solid #324065; background: var(--panel2); color: var(--text); }
    button { padding: 10px 14px; border: 0; border-radius: 10px; background: var(--accent); color: white; cursor: pointer; }
    button:hover { filter: brightness(1.05); }
    ul { margin: 8px 0 0 18px; padding: 0; }
    li { margin: 4px 0; }
    .listbox { max-height: 260px; overflow: auto; background: var(--panel2); border: 1px solid var(--border); border-radius: 12px; padding: 10px; }
    .detail { background: var(--panel2); border: 1px solid var(--border); border-radius: 12px; padding: 12px; min-height: 140px; }
    .grid-two { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .kpi { background: var(--panel2); border: 1px solid var(--border); border-radius: 12px; padding: 10px 12px; }
    .kpi .num { font-size: 22px; font-weight: 700; }
    .small { font-size: 12px; color: var(--muted); }
    svg { width: 100%; height: 430px; border-radius: 14px; background: radial-gradient(circle at center, #0d1730, #090e1b); border: 1px solid var(--border); }
    .legend { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
    .legend span { padding: 4px 8px; border-radius: 999px; font-size: 12px; background: #182341; color: #dbe3ff; }
    pre { margin: 0; white-space: pre-wrap; word-break: break-word; background: var(--panel2); border: 1px solid var(--border); border-radius: 12px; padding: 12px; max-height: 340px; overflow: auto; }
    .section-title { display:flex; align-items:center; justify-content:space-between; gap:12px; margin-bottom: 8px; }
    .badge { font-size: 12px; padding: 3px 8px; border-radius: 999px; background: #1e2a49; color: #dbe3ff; }
    .clickable { cursor: pointer; }
    .clickable:hover { text-decoration: underline; }
  </style>
</head>
<body>
<header>
  <h1>Ontology Workbench</h1>
  <div class='sub'>Python MVP · tree + graph view · evidence-backed context packs · file changes can be scanned later</div>
  <div class='sub' style='margin-top:8px'>
    Demo case:
    <select id='caseSelect' onchange='switchCase()' style='margin-left:8px;padding:6px 8px;border-radius:8px;background:#0c1326;color:#e8ecff;border:1px solid #324065'>
      <option value='oauth'>OAuth Study</option>
      <option value='study'>Study Notes</option>
      <option value='planning'>Planning Board</option>
      <option value='local'>Local Ontology Files</option>
    </select>
  </div>
</header>

<div class='wrap'>
  <section class='card'>
    <h2>Types</h2>
    <div class='listbox' id='typeTree'>Loading…</div>
  </section>

  <section class='card'>
    <div class='section-title'>
      <div>
        <h2 style='margin:0'>Graph</h2>
        <div class='muted'>click a node in the summary to inspect; graph is generated from ontology facts</div>
      </div>
      <div class='badge' id='nodeCount'>0 nodes</div>
    </div>
    <div class='legend'>
      <span>Concept</span><span>Project</span><span>Meeting</span><span>Artifact</span><span>Decision</span><span>Claim</span>
    </div>
    <svg id='graph' viewBox='0 0 900 430' preserveAspectRatio='none'></svg>
  </section>

  <section class='card'>
    <h2>Inspector</h2>
    <div class='detail' id='inspector'>Select an entity.</div>
  </section>
</div>

<div class='bottom'>
  <section class='card'>
    <div class='section-title'>
      <h2>Query Context Pack</h2>
      <button onclick='runQuery()'>Run</button>
    </div>
    <div class='row'>
      <input id='q' value='OAuth' placeholder='Search concept or project' />
    </div>
    <div class='grid-two' style='margin-top:10px'>
      <div class='kpi'><div class='num' id='kpiConcepts'>0</div><div class='small'>Concepts</div></div>
      <div class='kpi'><div class='num' id='kpiProjects'>0</div><div class='small'>Projects</div></div>
      <div class='kpi'><div class='num' id='kpiArtifacts'>0</div><div class='small'>Artifacts</div></div>
      <div class='kpi'><div class='num' id='kpiEvidence'>0</div><div class='small'>Evidence paths</div></div>
    </div>
    <pre id='contextPack' style='margin-top:10px'>Loading…</pre>
  </section>

  <section class='card'>
    <div class='section-title'>
      <h2>Validation</h2>
      <button onclick='loadValidation()'>Refresh</button>
    </div>
    <div class='row' style='margin-bottom:10px'>
      <div class='kpi' style='flex:1'><div class='num' id='validationCount'>0</div><div class='small'>Issues</div></div>
      <div class='kpi' style='flex:1'><div class='num' id='changelogCount'>0</div><div class='small'>Change log events</div></div>
    </div>
    <pre id='validation'>Loading…</pre>
  </section>
</div>

<script>
let CURRENT = {graph:{nodes:[],edges:[]}, ontology:{}, pack:null, validation:null, changelog:[]};

async function j(url){ const r = await fetch(url); return await r.json(); }

function esc(s){ return String(s).replace(/[&<>\"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;'}[c])); }

function renderTree(tree){
  const order = ['Workspace','Project','StudyContext','Meeting','Concept','KnowledgeArtifact','Decision','Claim','ArtifactSource','ArtifactFormat','ContextPack'];
  let html = '';
  for(const t of order){
    const items = tree[t] || [];
    html += `<div style='margin-bottom:10px'><span class='pill'>${esc(t)}</span> <span class='muted'>${items.length}</span><ul>`;
    for(const name of items.slice(0,8)) html += `<li>${esc(name)}</li>`;
    if(items.length > 8) html += `<li class='muted'>+ ${items.length - 8} more</li>`;
    html += `</ul></div>`;
  }
  document.getElementById('typeTree').innerHTML = html;
}

function renderInspector(entity){
  if(!entity){ document.getElementById('inspector').innerHTML = 'Select an entity.'; return; }
  const rels = (CURRENT.graph.edges || []).filter(e => e.source === entity.id || e.target === entity.id);
  document.getElementById('inspector').innerHTML = `
    <div><span class='pill'>${esc(entity.type)}</span></div>
    <h3 style='margin:8px 0 6px'>${esc(entity.label || entity.name || entity.id)}</h3>
    <div class='small'>ID: ${esc(entity.id)}</div>
    <div style='margin-top:10px'><b>Relations</b></div>
    <ul>${rels.slice(0,10).map(r => `<li>${esc(r.type)} → ${esc(r.source === entity.id ? r.target : r.source)}</li>`).join('')}</ul>
  `;
}

function drawGraph(){
  const svg = document.getElementById('graph');
  const nodes = CURRENT.graph.nodes || [];
  const edges = CURRENT.graph.edges || [];
  const W = 900, H = 430;
  const cx = W/2, cy = H/2;
  const radius = 140 + Math.min(140, nodes.length * 4);
  const byType = {};
  const types = ['Concept','Project','Meeting','KnowledgeArtifact','Decision','Claim','StudyContext','Workspace','ArtifactSource','ArtifactFormat','ContextPack'];
  for(const n of nodes) (byType[n.type] ||= []).push(n);
  const positions = {};
  let idx = 0;
  const all = nodes.slice().sort((a,b)=>a.type.localeCompare(b.type));
  for(const n of all){
    const i = idx++;
    const angle = (i / Math.max(1, all.length)) * Math.PI * 2;
    const ring = n.focus ? 0 : (types.indexOf(n.type) >= 0 ? 1 + (types.indexOf(n.type) % 3) : 2);
    const rr = n.focus ? 0 : radius + ring * 18;
    positions[n.id] = {x: cx + Math.cos(angle) * rr, y: cy + Math.sin(angle) * rr};
  }
  svg.innerHTML = '';
  const ns = 'http://www.w3.org/2000/svg';
  for(const e of edges){
    const a = positions[e.source], b = positions[e.target];
    if(!a || !b) continue;
    const line = document.createElementNS(ns,'line');
    line.setAttribute('x1', a.x); line.setAttribute('y1', a.y);
    line.setAttribute('x2', b.x); line.setAttribute('y2', b.y);
    line.setAttribute('stroke', '#4b5b86'); line.setAttribute('stroke-width', '1.5');
    line.setAttribute('opacity', '0.65');
    svg.appendChild(line);
  }
  for(const n of nodes){
    const p = positions[n.id];
    if(!p) continue;
    const g = document.createElementNS(ns,'g');
    g.setAttribute('class', 'clickable');
    g.addEventListener('click', () => renderInspector(n));
    const c = document.createElementNS(ns,'circle');
    c.setAttribute('cx', p.x); c.setAttribute('cy', p.y); c.setAttribute('r', n.focus ? 18 : 11);
    c.setAttribute('fill', n.color || '#cbd5e1');
    c.setAttribute('stroke', n.focus ? '#ffffff' : '#0b1020');
    c.setAttribute('stroke-width', n.focus ? '3' : '1');
    g.appendChild(c);
    const t = document.createElementNS(ns,'text');
    t.setAttribute('x', p.x + 14);
    t.setAttribute('y', p.y + 4);
    t.setAttribute('fill', '#e8ecff');
    t.setAttribute('font-size', '12');
    t.textContent = n.label;
    g.appendChild(t);
    svg.appendChild(g);
  }
}


async function switchCase(){
  await loadAll();
}

function renderPack(pack){
  CURRENT.pack = pack;
  const concepts = pack.relevant_concepts || pack.concepts || [];
  const projects = pack.projects || pack.relevant_projects || [];
  const artifacts = pack.artifacts || pack.relevant_artifacts || [];
  const evidence = pack.evidence_paths || [];
  document.getElementById('kpiConcepts').textContent = concepts.length;
  document.getElementById('kpiProjects').textContent = projects.length;
  document.getElementById('kpiArtifacts').textContent = artifacts.length;
  document.getElementById('kpiEvidence').textContent = evidence.length;
  const lines = [];
  lines.push(`Context Pack: ${pack.name || pack.query}`);
  lines.push('');
  if(concepts.length) { lines.push('Relevant Concepts:'); concepts.forEach(x => lines.push(`- ${x.name || x.label || x.id}`)); lines.push(''); }
  if(projects.length) { lines.push('Relevant Projects:'); projects.forEach(x => lines.push(`- ${x.name || x.label || x.id}`)); lines.push(''); }
  if(artifacts.length) { lines.push('Relevant Artifacts:'); artifacts.forEach(x => lines.push(`- ${x.name || x.label || x.id}`)); lines.push(''); }
  if((pack.meetings || []).length) { lines.push('Relevant Meetings:'); pack.meetings.forEach(x => lines.push(`- ${x.name || x.label || x.id}`)); lines.push(''); }
  if((pack.decisions || []).length) { lines.push('Relevant Decisions:'); pack.decisions.forEach(x => lines.push(`- ${x.name || x.label || x.id}`)); lines.push(''); }
  lines.push('Evidence Paths:');
  evidence.forEach(p => lines.push(`- ${p.join(' → ')}`));
  document.getElementById('contextPack').textContent = lines.join('\n');
}

async function loadAll(){
  const caseKey = document.getElementById('caseSelect').value;
  const data = await j('/api/view?case=' + encodeURIComponent(caseKey) + '&q=' + encodeURIComponent(document.getElementById('q').value));
  CURRENT.graph = data.graph;
  CURRENT.ontology = data.ontology;
  CURRENT.validation = data.validation;
  CURRENT.changelog = data.changelog;
  document.getElementById('nodeCount').textContent = `${data.graph.nodes.length} nodes`;
  document.getElementById('validationCount').textContent = data.validation.count;
  document.getElementById('changelogCount').textContent = data.changelog.length;
  renderTree(data.tree);
  renderPack(data.pack);
  renderInspector(data.graph.nodes.find(n => n.focus) || data.graph.nodes[0] || null);
  drawGraph();
  document.getElementById('validation').textContent = data.validation.issues.length ? data.validation.issues.map(i => `• [${i.kind}] ${i.message}`).join('\n') : 'No validation issues.';
}

async function runQuery(){
  const q = document.getElementById('q').value;
  const caseKey = document.getElementById('caseSelect').value;
  const pack = await j('/api/query?q=' + encodeURIComponent(q) + '&case=' + encodeURIComponent(caseKey));
  renderPack(pack);
}

async function loadValidation(){
  const caseKey = document.getElementById('caseSelect').value;
  const v = await j('/api/validate?case=' + encodeURIComponent(caseKey));
  document.getElementById('validationCount').textContent = v.count;
  document.getElementById('validation').textContent = v.issues.length ? v.issues.map(i => `• [${i.kind}] ${i.message}`).join('\n') : 'No validation issues.';
}

loadAll();
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def send_json(self, code: int, payload: Any):
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        case_key = parse_qs(parsed.query).get('case', [''])[0] or None
        g = build_graph(case_key)

        if parsed.path == "/":
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if parsed.path == "/api/view":
            issues = [asdict(i) for i in validate(g)]
            q = parse_qs(parsed.query).get("q", [""])[0]
            pack = context_pack(g, q or next((e.get("name", "") for e in g.entities.values() if e.get("type") == "Concept"), ""))
            self.send_json(200, {
                "graph": graph_nodes_and_edges(g, focus=pack.get("selected", {}).get("id") if isinstance(pack.get("selected"), dict) else None),
                "ontology": {"tbox": g.tbox, "abox": load_json(ABOX_PATH)},
                "validation": {"issues": issues, "count": len(issues)},
                "changelog": load_changelog(),
                "tree": tree_view(g),
                "pack": pack,
            })
            return

        if parsed.path == "/api/ontology":
            self.send_json(200, {"tbox": g.tbox, "abox": load_json(ABOX_PATH)})
            return

        if parsed.path == "/api/validate":
            issues = [asdict(i) for i in validate(g)]
            self.send_json(200, {"issues": issues, "count": len(issues)})
            return

        if parsed.path == "/api/query":
            q = parse_qs(parsed.query).get("q", [""])[0]
            pack = context_pack(g, q)
            focus_id = None
            if isinstance(pack.get("selected"), dict):
                focus_id = pack["selected"].get("id")
            payload = pack | {"graph": graph_nodes_and_edges(g, focus=focus_id)}
            self.send_json(200, payload)
            return

        if parsed.path == "/api/changelog":
            self.send_json(200, {"events": load_changelog(), "count": len(load_changelog())})
            return

        self.send_json(404, {"error": "not found"})

    def log_message(self, format, *args):
        return


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("Ontology Workbench running at http://127.0.0.1:8000")
    server.serve_forever()


if __name__ == "__main__":
    main()
