# Knowledge Ontology Management System — MVP Task Breakdown

Status: implementation handoff draft

## MVP goal

Build a local-first ontology management MVP whose primary output is a transient, evidence-backed ContextPack.

The MVP must prove this vertical slice:

1. Catalog user knowledge artifacts from a local folder.
2. Extract text from text-native formats.
3. Automatically create/update ontology facts.
4. Record all generated changes in an auditable change log.
5. Validate ontology consistency.
6. Generate a graph index for evidence traversal.
7. Answer a query by returning a minimal ContextPack with evidence paths.
8. Show enough browser workbench UI to inspect and trust the result.

## Non-goals for MVP

- Team collaboration
- Permissions and organizations
- Cloud-only deployment
- Managed graph database dependency
- Hosted vector database dependency
- Full parsing for PDF, DOCX, PPTX, XLSX, or images
- Freeform graph editor
- Arbitrary rule-language editor
- Persisting ContextPack as a core ontology fact

## Source-of-truth files

Current seed files already exist:

```text
ontology/
  tbox.yaml
  abox.yaml
  tbox.json
  abox.json
```

Treat these as seed data, not the final layout. Migrate toward these file-backed artifacts:

```text
ontology/
  tbox.yaml
  abox/
    workspace.yaml
    artifacts.yaml
    concepts.yaml
    claims.yaml
    decisions.yaml
    relations.yaml
  catalog/
    artifacts.yaml
  logs/
    ontology-changes.jsonl
  generated/
    graph-index.json
    search-index.json
```

Authoritative:

- `ontology/tbox.yaml`
- `ontology/abox/*.yaml`
- `ontology/catalog/artifacts.yaml`
- `ontology/logs/*.jsonl`

Generated/rebuildable:

- `ontology/generated/*.json`
- JSON exports such as `ontology/tbox.json` and `ontology/abox.json`, if still needed

Migration notes:

- YAML is authoritative.
- Existing `ContextPack` seed entities should be removed from persisted A-Box data.
- Add missing T-Box types: `ArtifactCatalogEntry`, `EvidencePath`, `OntologyChangeEvent`.
- Fix relation rules so references to artifact sources/formats are valid or modeled with clearer relation types.
- Validate/fix `abox.json` if it remains as a generated export; current seed JSON may contain trailing-comma drift.

## Slice 1 — T-Box and seed A-Box

Deliver:

- Define MVP entity types:
  - `Workspace`
  - `Project`
  - `StudyContext`
  - `Meeting`
  - `KnowledgeArtifact`
  - `Concept`
  - `Claim`
  - `Decision`
  - `Person`
  - `Codebase`
  - `ArtifactSource`
  - `ArtifactFormat`
  - `ArtifactCatalogEntry`
  - `EvidencePath`
  - `OntologyChangeEvent`
- Define MVP relation types:
  - `belongs_to`
  - `discusses`
  - `explains`
  - `references`
  - `depends_on`
  - `produced`
  - `derived_from`
  - `supports`
  - `contradicts`
  - `updates`
  - `supersedes`
  - `requires_context`
  - `is_relevant_to`
- Add domain/range rules for each relation.
- Add required fields per entity type.
- Add OAuth demo seed facts.

Acceptance criteria:

- T-Box can be loaded without errors.
- A-Box can be loaded without errors.
- Invalid relation domain/range can be detected by a test fixture.

## Slice 2 — Artifact catalog ingestion

Deliver:

- User points the system at a local folder.
- System catalogs files as `KnowledgeArtifact` records.
- System records metadata:
  - id
  - title/name
  - source path
  - extension
  - artifact format
  - size
  - modified time
  - extraction status
  - optional manual summary
- All common work/study files are cataloged even if full text extraction is unavailable.

Full-text extraction in first slice:

- `.md`
- `.txt`
- `.yaml`
- `.yml`
- `.json`
- optional `.csv`

Metadata-only first:

- `.xls`, `.xlsx`
- `.ppt`, `.pptx`
- `.doc`, `.docx`
- `.pdf`
- images

Acceptance criteria:

- A folder with mixed file types produces catalog entries for all files.
- Text-native files produce extracted text.
- Unsupported formats still produce metadata-only artifacts.

## Slice 3 — Automatic fact generation and change log

Deliver:

- Ingestion automatically creates/updates ontology facts.
- Each created/updated/deleted/generated fact writes an `OntologyChangeEvent` to JSONL.
- Each log event includes:
  - event id
  - timestamp
  - actor: system or user
  - operation: create/update/delete/extract/infer
  - target entity/relation id
  - before/after summary when applicable
  - source artifact or source process
  - confidence if generated
  - reason

Acceptance criteria:

- Running ingestion creates facts and appends log entries.
- Re-running ingestion updates changed facts instead of duplicating everything.
- Browser/index layer can rebuild a timeline from JSONL logs.

## Slice 4 — Validator

Deliver:

Validator checks:

- missing required fields
- unknown entity type
- unknown relation type
- missing referenced entity
- domain/range violation
- orphan entity
- duplicate concept candidate
- deprecated decision without replacement
- ContextPack candidate without evidence path

Acceptance criteria:

- Validator returns structured errors/warnings.
- Workbench can show validation results.
- Demo data passes validation except intentional fixtures.

## Slice 5 — Generated graph index

Deliver:

- Build `ontology/generated/graph-index.json` from source files.
- Include adjacency lists for outgoing/incoming relations.
- Include lookup maps by entity id, type, and concept label.
- Include relation provenance and evidence metadata.
- Keep index rebuildable from YAML/JSONL.

Acceptance criteria:

- Deleting generated index and rebuilding produces equivalent output.
- Query layer can traverse concept → artifact/project/meeting/decision paths.
- No RDB or managed graph service is required.

## Slice 6 — Reasoner and ContextPack generation

Deliver:

- Accept a user query.
- Match query to candidate Concepts and Artifacts.
- Traverse graph to find relevant:
  - Concepts
  - Knowledge Artifacts
  - Claims
  - Decisions
  - Projects / Study Contexts
  - Meetings
- Include only items with at least one Evidence Path.
- Return ContextPack sections:
  - Query
  - Summary
  - Relevant Concepts
  - Relevant Knowledge Artifacts
  - Relevant Claims
  - Relevant Decisions
  - Relevant Projects / Study Contexts
  - Relevant Meetings
  - Evidence Paths
  - Excluded Candidates, with reasons

Acceptance criteria:

- OAuth demo query returns a ContextPack.
- Every returned item has an evidence path.
- At least one excluded candidate is shown with a reason.

## Slice 7 — Minimal Ontology Workbench

Deliver browser surfaces:

- Artifact Catalog view
- T-Box/A-Box read view
- Generated Facts view
- Validation Results view
- Ontology Change Log timeline
- Evidence Graph view
- ContextPack preview view

MVP editing scope:

- edit entity type metadata
- edit relation type metadata
- edit domain/range
- edit required fields
- edit A-Box entities and relations

Postpone:

- arbitrary rule-language editor
- complex graph canvas editor
- team collaboration
- permissions
- hosted sync

Acceptance criteria:

- User can inspect cataloged files.
- User can inspect generated facts and logs.
- User can run validation.
- User can run the OAuth query and preview the ContextPack.

## Slice 8 — OAuth demo fixture

Create demo folder:

```text
demo-data/oauth/
  oauth-note.md
  token-summary.txt
  project-context.yaml
  unrelated-auth-note.md
```

Expected demo query:

```text
OAuth 관련해서 내가 전에 정리한 자료와 관련 프로젝트를 찾아줘.
```

Expected result:

- ContextPack includes OAuth-related concepts, artifacts, claims, decisions, projects/study contexts, meetings, and evidence paths.
- `unrelated-auth-note.md` appears under Excluded Candidates if it lacks an evidence path to OAuth.

## Final MVP acceptance checklist

- [ ] Source-of-truth ontology files exist.
- [ ] Artifact cataloging works for mixed file extensions.
- [ ] Text extraction works for text-native formats.
- [ ] Auto-generated facts are written.
- [ ] Ontology Change Log is appended for every generated change.
- [ ] Validator catches invalid ontology data.
- [ ] Generated graph index can be rebuilt locally.
- [ ] Reasoner returns evidence-gated ContextPack.
- [ ] Browser workbench shows catalog, logs, validation, graph, and ContextPack preview.
- [ ] OAuth demo runs end-to-end.
