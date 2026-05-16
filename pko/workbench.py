from __future__ import annotations

import json
from dataclasses import dataclass, asdict, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ONTOLOGY_DIR = ROOT / "ontology"
TBOX_PATH = ONTOLOGY_DIR / "tbox.json"
ABOX_PATH = ONTOLOGY_DIR / "abox.json"
DEMO_CASES_PATH = ONTOLOGY_DIR / "demo-cases.json"

PORT = 8001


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


def build_graph(case_key: str | None = None) -> Graph:
    demo_cases = load_demo_cases()
    tbox = load_json(TBOX_PATH)
    if case_key and case_key in demo_cases:
        case = demo_cases[case_key]
        abox = {"entities": case.get("entities", []), "relations": case.get("relations", [])}
    else:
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
    return issues


def related_for_concept(g: Graph, concept_id: str) -> dict[str, list[dict[str, Any]]]:
    out = {"projects": [], "meetings": [], "artifacts": [], "decisions": [], "claims": []}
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
        }.get(src.get("type"))
        if bucket:
            out[bucket].append(src)
    return out


def context_pack(g: Graph, query: str) -> dict[str, Any]:
    q = query.strip().lower()
    concept = next((e for e in g.entities.values() if e.get("type") == "Concept" and q and q in e.get("name", "").lower()), None)
    if concept:
        related = related_for_concept(g, concept["id"])
        evidence_paths = [[ent["id"], concept["id"]] for bucket in related.values() for ent in bucket]
        return {"name": concept["name"], "query": query, "selected": concept, **related, "evidence_paths": evidence_paths}
    project = next((e for e in g.entities.values() if e.get("type") == "Project" and q and q in e.get("name", "").lower()), None)
    if project:
        concepts = [g.entities[r["target"]] for r in g.out_edges.get(project["id"], []) if r["type"] == "depends_on" and r["target"] in g.entities]
        return {"name": project["name"], "query": query, "selected": project, "projects": [project], "concepts": concepts, "meetings": [], "artifacts": [], "decisions": [], "claims": [], "evidence_paths": [[project["id"], c["id"]] for c in concepts]}
    return {"name": query, "query": query, "selected": None, "projects": [], "concepts": [], "meetings": [], "artifacts": [], "decisions": [], "claims": [], "evidence_paths": []}


def graph_payload(g: Graph, focus: str | None = None) -> dict[str, Any]:
    palette = {"Concept": "#7dd3fc", "Project": "#c4b5fd", "Meeting": "#fca5a5", "KnowledgeArtifact": "#86efac", "Decision": "#fcd34d", "Claim": "#fdba74", "StudyContext": "#a7f3d0", "Workspace": "#94a3b8", "ArtifactSource": "#d8b4fe", "ArtifactFormat": "#cbd5e1", "ContextPack": "#f9a8d4"}
    nodes = [{"id": eid, "label": e.get("name", eid), "type": e.get("type"), "focus": eid == focus, "color": palette.get(e.get("type"), "#e2e8f0")} for eid, e in g.entities.items()]
    edges = [{"source": r["source"], "target": r["target"], "type": r["type"]} for r in g.relations]
    return {"nodes": nodes, "edges": edges}


def tree_view(g: Graph) -> dict[str, list[str]]:
    tree: dict[str, list[str]] = {}
    for e in g.entities.values():
        tree.setdefault(e.get("type", "Other"), []).append(e.get("name", e.get("id")))
    for k in tree:
        tree[k] = sorted(tree[k])
    return tree


def case_list() -> list[dict[str, str]]:
    cases = load_demo_cases()
    return [{"id": "local", "title": "Local Ontology Files"}] + [{"id": k, "title": v.get("title", k)} for k, v in cases.items()]


HTML = r"""<!doctype html>
<html lang='ko'>
<head>
<meta charset='utf-8'>
<meta name='viewport' content='width=device-width, initial-scale=1'>
<title>Ontology Workbench</title>
<style>
  :root{--bg:#0b1020;--panel:#111a31;--panel2:#0c1326;--border:#273455;--text:#e8ecff;--muted:#9ca8cf;--accent:#6f8bff}
  *{box-sizing:border-box} body{margin:0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:var(--bg);color:var(--text)}
  header{padding:18px 20px;border-bottom:1px solid var(--border);background:linear-gradient(180deg,#111a31,#0e1529)}
  header h1{margin:0 0 6px;font-size:22px} header .sub{color:var(--muted);font-size:14px}
  .wrap{display:grid;grid-template-columns:260px 1fr 320px;gap:14px;padding:14px}.bottom{display:grid;grid-template-columns:1fr 1fr;gap:14px;padding:0 14px 14px}
  .card{background:var(--panel);border:1px solid var(--border);border-radius:14px;padding:14px;box-shadow:0 10px 30px rgba(0,0,0,.18)}
  .card h2,.card h3{margin:0 0 10px}.muted{color:var(--muted)} .pill{display:inline-block;padding:2px 8px;border-radius:999px;font-size:12px;background:#1f2a49;color:#dbe3ff;margin-right:6px}
  .row{display:flex;gap:10px;align-items:center}.row > *{flex:1}
  select,input{width:100%;padding:10px 12px;border-radius:10px;border:1px solid #324065;background:var(--panel2);color:var(--text)}
  button{padding:10px 14px;border:0;border-radius:10px;background:var(--accent);color:#fff;cursor:pointer} button:hover{filter:brightness(1.05)}
  ul{margin:8px 0 0 18px;padding:0} li{margin:4px 0}.listbox{max-height:260px;overflow:auto;background:var(--panel2);border:1px solid var(--border);border-radius:12px;padding:10px}
  .detail{background:var(--panel2);border:1px solid var(--border);border-radius:12px;padding:12px;min-height:140px}
  .grid-two{display:grid;grid-template-columns:1fr 1fr;gap:10px}.kpi{background:var(--panel2);border:1px solid var(--border);border-radius:12px;padding:10px 12px}.kpi .num{font-size:22px;font-weight:700}.small{font-size:12px;color:var(--muted)}
  svg{width:100%;height:430px;border-radius:14px;background:radial-gradient(circle at center,#0d1730,#090e1b);border:1px solid var(--border)}
  .legend{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px}.legend span{padding:4px 8px;border-radius:999px;font-size:12px;background:#182341;color:#dbe3ff}
  pre{margin:0;white-space:pre-wrap;word-break:break-word;background:var(--panel2);border:1px solid var(--border);border-radius:12px;padding:12px;max-height:340px;overflow:auto}
  .section-title{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:8px}.badge{font-size:12px;padding:3px 8px;border-radius:999px;background:#1e2a49;color:#dbe3ff}.clickable{cursor:pointer}.clickable:hover{text-decoration:underline}
</style>
</head>
<body>
<header>
  <h1>Ontology Workbench</h1>
  <div class='sub'>Python MVP · tree + graph view · evidence-backed context packs</div>
  <div class='sub' style='margin-top:8px'>
    Demo case:
    <select id='caseSelect' onchange='reloadAll()' style='margin-left:8px;max-width:320px;display:inline-block'>
    </select>
  </div>
</header>

<div class='wrap'>
  <section class='card'>
    <h2>Types</h2>
    <div class='listbox' id='typeTree'>Loading…</div>
  </section>
  <section class='card'>
    <div class='section-title'><div><h2 style='margin:0'>Graph</h2><div class='muted'>Click a node to inspect</div></div><div class='badge' id='nodeCount'>0 nodes</div></div>
    <div class='legend'><span>Concept</span><span>Project</span><span>Meeting</span><span>Artifact</span><span>Decision</span><span>Claim</span></div>
    <svg id='graph' viewBox='0 0 900 430' preserveAspectRatio='none'></svg>
  </section>
  <section class='card'>
    <h2>Inspector</h2>
    <div class='detail' id='inspector'>Select an entity.</div>
  </section>
</div>

<div class='bottom'>
  <section class='card'>
    <div class='section-title'><h2>Query Context Pack</h2><button onclick='runQuery()'>Run</button></div>
    <div class='row'><input id='q' value='OAuth' placeholder='Search concept or project'></div>
    <div class='grid-two' style='margin-top:10px'>
      <div class='kpi'><div class='num' id='kpiConcepts'>0</div><div class='small'>Concepts</div></div>
      <div class='kpi'><div class='num' id='kpiProjects'>0</div><div class='small'>Projects</div></div>
      <div class='kpi'><div class='num' id='kpiArtifacts'>0</div><div class='small'>Artifacts</div></div>
      <div class='kpi'><div class='num' id='kpiEvidence'>0</div><div class='small'>Evidence paths</div></div>
    </div>
    <pre id='contextPack' style='margin-top:10px'>Loading…</pre>
  </section>
  <section class='card'>
    <div class='section-title'><h2>Validation</h2><button onclick='loadValidation()'>Refresh</button></div>
    <div class='row' style='margin-bottom:10px'>
      <div class='kpi'><div class='num' id='validationCount'>0</div><div class='small'>Issues</div></div>
      <div class='kpi'><div class='num' id='caseCount'>0</div><div class='small'>Cases</div></div>
    </div>
    <pre id='validation'>Loading…</pre>
  </section>
</div>

<script>
let CURRENT = { graph:{nodes:[],edges:[]}, pack:null, validation:null, tree:{} };
const CASES = [];

async function j(url){ const r = await fetch(url); return await r.json(); }
function esc(s){ return String(s).replace(/[&<>\"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;'}[c])); }

function populateCases(items){
  const sel = document.getElementById('caseSelect');
  sel.innerHTML = '';
  for(const c of items){ const o = document.createElement('option'); o.value = c.id; o.textContent = c.title; sel.appendChild(o); }
}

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
  const W = 900, H = 430, cx = W/2, cy = H/2;
  const radius = 140 + Math.min(140, nodes.length * 4);
  const types = ['Concept','Project','Meeting','KnowledgeArtifact','Decision','Claim','StudyContext','Workspace','ArtifactSource','ArtifactFormat','ContextPack'];
  const positions = {};
  const ordered = nodes.slice().sort((a,b)=>a.type.localeCompare(b.type));
  ordered.forEach((n, idx) => {
    const angle = (idx / Math.max(1, ordered.length)) * Math.PI * 2;
    const ring = n.focus ? 0 : (types.indexOf(n.type) >= 0 ? 1 + (types.indexOf(n.type) % 3) : 2);
    const rr = n.focus ? 0 : radius + ring * 18;
    positions[n.id] = {x: cx + Math.cos(angle) * rr, y: cy + Math.sin(angle) * rr};
  });
  svg.innerHTML = '';
  const ns = 'http://www.w3.org/2000/svg';
  for(const e of edges){
    const a = positions[e.source], b = positions[e.target]; if(!a || !b) continue;
    const line = document.createElementNS(ns,'line');
    line.setAttribute('x1', a.x); line.setAttribute('y1', a.y); line.setAttribute('x2', b.x); line.setAttribute('y2', b.y); line.setAttribute('stroke', '#4b5b86'); line.setAttribute('stroke-width', '1.5'); line.setAttribute('opacity', '0.65'); svg.appendChild(line);
  }
  for(const n of nodes){
    const p = positions[n.id]; if(!p) continue;
    const g = document.createElementNS(ns,'g'); g.setAttribute('class', 'clickable'); g.addEventListener('click', () => renderInspector(n));
    const c = document.createElementNS(ns,'circle'); c.setAttribute('cx', p.x); c.setAttribute('cy', p.y); c.setAttribute('r', n.focus ? 18 : 11); c.setAttribute('fill', n.color || '#cbd5e1'); c.setAttribute('stroke', n.focus ? '#ffffff' : '#0b1020'); c.setAttribute('stroke-width', n.focus ? '3' : '1'); g.appendChild(c);
    const t = document.createElementNS(ns,'text'); t.setAttribute('x', p.x + 14); t.setAttribute('y', p.y + 4); t.setAttribute('fill', '#e8ecff'); t.setAttribute('font-size', '12'); t.textContent = n.label; g.appendChild(t);
    svg.appendChild(g);
  }
}

function renderPack(pack){
  CURRENT.pack = pack;
  const concepts = pack.concepts || pack.relevant_concepts || [];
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

async function reloadAll(){
  const caseKey = document.getElementById('caseSelect').value;
  const query = document.getElementById('q').value;
  const data = await j(`/api/view?case=${encodeURIComponent(caseKey)}&q=${encodeURIComponent(query)}`);
  CURRENT.graph = data.graph;
  CURRENT.tree = data.tree;
  CURRENT.validation = data.validation;
  document.getElementById('nodeCount').textContent = `${data.graph.nodes.length} nodes`;
  document.getElementById('validationCount').textContent = data.validation.count;
  document.getElementById('caseCount').textContent = data.caseCount;
  renderTree(data.tree);
  renderPack(data.pack);
  renderInspector(data.graph.nodes.find(n => n.focus) || data.graph.nodes[0] || null);
  drawGraph();
  document.getElementById('validation').textContent = data.validation.issues.length ? data.validation.issues.map(i => `• [${i.kind}] ${i.message}`).join('\n') : 'No validation issues.';
}

async function runQuery(){ await reloadAll(); }
async function loadValidation(){ await reloadAll(); }
async function init(){
  const meta = await j('/api/meta');
  populateCases(meta.cases);
  document.getElementById('caseSelect').value = meta.cases[0]?.id || 'local';
  await reloadAll();
  if (new URLSearchParams(location.search).get('demo') === '1') {
    startDemoLoop(meta.cases);
  }
}
async function startDemoLoop(cases){
  const queries = { 'local':'OAuth', 'command-center':'ontology', 'project-command-center':'claude', 'java-concurrency':'concurrency', 'rust-fast-track':'ownership', 'dev-environment':'tmux' };
  while (true) {
    for (const c of cases) {
      document.getElementById('caseSelect').value = c.id;
      document.getElementById('q').value = queries[c.id] || '';
      await reloadAll();
      // emphasise a few nodes for visual interest
      const nodes = (CURRENT.graph.nodes || []);
      for (const targetType of ['Concept','Project','KnowledgeArtifact']) {
        const pick = nodes.find(n => n.type === targetType);
        if (pick) renderInspector(pick);
        await new Promise(r => setTimeout(r, 2500));
      }
    }
  }
}
init();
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
        case_key = parse_qs(parsed.query).get("case", [""])[0] or None
        g = build_graph(case_key)

        if parsed.path == "/":
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if parsed.path == "/api/meta":
            self.send_json(200, {"cases": case_list()})
            return

        if parsed.path == "/api/view":
            q = parse_qs(parsed.query).get("q", [""])[0]
            issues = [asdict(i) for i in validate(g)]
            pack = context_pack(g, q)
            focus = pack["selected"]["id"] if isinstance(pack.get("selected"), dict) else None
            self.send_json(200, {
                "graph": graph_payload(g, focus=focus),
                "tree": tree_view(g),
                "validation": {"issues": issues, "count": len(issues)},
                "caseCount": len(case_list()),
                "pack": pack,
            })
            return

        if parsed.path == "/api/query":
            q = parse_qs(parsed.query).get("q", [""])[0]
            pack = context_pack(g, q)
            focus = pack["selected"]["id"] if isinstance(pack.get("selected"), dict) else None
            self.send_json(200, {**pack, "graph": graph_payload(g, focus=focus)})
            return

        if parsed.path == "/api/validate":
            issues = [asdict(i) for i in validate(g)]
            self.send_json(200, {"issues": issues, "count": len(issues)})
            return

        self.send_json(404, {"error": "not found"})

    def log_message(self, format, *args):
        return


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Ontology Workbench running at http://127.0.0.1:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()
