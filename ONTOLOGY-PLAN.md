# Knowledge Ontology Management System — Ontology Plan

Status: working draft from `conversation-summary.md`

## Source material

- Primary source: `conversation-summary.md`
- External reference requested: `/Users/anseonghun/Downloads/command-center-main`
  - Direct filesystem access currently fails with `Operation not permitted`.
  - This plan uses the Command Center analysis already captured in `conversation-summary.md`.

## Product thesis

Build an ontology management system that verifies and reasons over a user's knowledge space, then returns the smallest evidence-backed context needed for an AI task.

This should not stop at a loose personal knowledge graph. The system should separate schema from facts, validate allowed relationships, infer relevance, and return source-backed context packs.

The system also needs a Command Center-like browser experience for easily configuring ontology files and visually inspecting the resulting knowledge structure.

## Differentiation

Unlike a plain note search or personal knowledge graph, this system emphasizes:

- T-Box / A-Box separation
- domain/range validation
- reasoner-based inference
- query-specific context pack generation
- evidence paths for every returned item
- token-saving minimal context retrieval
- coverage across development projects, study notes, meeting records, spreadsheets, slide decks, documents, decisions, and codebases
- a reusable product model that many users can adopt, not a workflow hard-coded to one person's files
- browser-based configuration and inspection, similar in spirit to Command Center

## Reference model from Command Center

Command Center is treated as a useful reference, but its ontology is closer to a code-oriented navigation map than a full personal ontology reasoner.

Observed useful structure from the summary:

- `ontology/index.yaml`: entry point listing domains, A-Box files, repositories, infrastructure, and summaries
- `ontology/tbox.yaml`: entity types, relation types, required fields, and constraints
- `ontology/abox/*.yaml`: actual domain instances
- `ontology/abox/infra.yaml`: shared infrastructure entities
- `ontology/abox/cross-domain.yaml`: cross-domain relationships
- `wiki/ontology-design.md`: design background
- `.claude/rules/ontology-rules.md`: operational rules for AI ontology usage and updates

Command Center entity types included examples like `process`, `data`, `table`, `infra`, `external`, and `service`.
For this project, those are too implementation/code-centric to be the main ontology vocabulary.

## Browser workbench requirement

Decision: the MVP includes a browser-based **Ontology Workbench**, not only CLI/YAML files.

Decision: YAML **Ontology Files** remain the source of truth for MVP. The workbench reads and writes YAML; generated graph/search indexes are rebuildable caches for validation, traversal, search, and visualization. The ontology should not be modeled as an RDB-first system.

Decision: the runtime must be infrastructure-neutral. The MVP should run locally without requiring a specific cloud provider, managed graph database, hosted vector database, or proprietary backend. Any generated index implementation must be replaceable.

Decision: start with simple local generated files for indexes. Use a generated JSON graph index for ontology traversal and evidence paths. Add local full-text search only when needed. Put vector indexes behind an interface and keep them optional.

Candidate responsibilities:

- configure T-Box entity types, relation types, required fields, and domain/range rules
- create and edit A-Box entities and relationships
- visualize concepts, projects, documents, decisions, and evidence paths
- run validation and show invalid relations, missing references, orphan entities, and duplicate concepts
- run a query and preview the generated context pack before sending it to an AI agent
- inspect ontology creation/update history through the Ontology Change Log

MVP T-Box editing is intentionally limited to entity types, relation types, domain/range, and required fields. Arbitrary inference rule editing, custom rule languages, complex cardinality constraints, and ontology migration/versioning UI are postponed.

Open risk: the browser UI can easily become a generic graph editor. The product should stay centered on producing trustworthy context packs for AI work.

## Product scope clarification

This is not only a development-project ontology and not only a private system for one person. The ontology should manage a broad **User Knowledge Space**: development projects, study materials, meeting notes, spreadsheets, slide decks, documents, decisions, concepts, and their evidence sources.

Decision: the MVP uses a **Single-User Workspace**. One user owns and edits one User Knowledge Space. Team collaboration, shared editing, permissions, and organization-level administration are postponed.

The domain model should still avoid assumptions that only fit one person's local folder structure or one development workflow, so the product can later support many users.

Decision: content is modeled as **Knowledge Artifacts** independent of file extension. YAML, Markdown, TXT, XLS/XLSX, PPT/PPTX, and similar work/study file types are **Artifact Formats** used by ingestion, not separate ontology entity types.

Decision: ingestion is catalog-first and extraction-progressive. Any supported file can enter the **Artifact Catalog** with metadata first. Full text extraction is best-effort and can improve over time by adding format-specific parsers.

Decision: first-slice full-text extraction is limited to text-native formats: Markdown, plain text, YAML/YML, JSON, and optionally CSV. Spreadsheet, presentation, word-processing, PDF, and image formats start as metadata-only artifacts until dedicated parsers are added.

Decision: ingestion automatically creates and updates ontology facts. The system does not stop at proposing candidates for confirmation. To preserve trust, every creation, update, deletion, extraction, and inference-driven change must be recorded in an **Ontology Change Log** that is visible in the browser workbench.

Decision: the Ontology Change Log lives in both version-controlled files and a generated index. `ontology/logs/*.jsonl` is the authoritative audit trail. The generated local index powers browser timeline, filtering, and search and can be rebuilt from JSONL logs.

Decision: `Decision` means an explicit choice made by the user, project, study, or team. General extracted statements are modeled as `Claim`, not `Decision`.

Decision: `Task` is not part of the MVP ontology. Tasks are workflow/action-management concepts and can later be derived from projects, meetings, decisions, claims, or context packs.

Decision: every item returned by the reasoner must have at least one evidence path. Direct evidence is enough, and inferred evidence is allowed only when the full path is shown. Items without evidence paths must not be included in a ContextPack.

Decision: `ContextPack` is generated transiently per query. It is a view over ontology facts and evidence paths, not a core persisted ontology fact. Saved ContextPack snapshots can be added later as an optional feature.

Decision: `ContextPack` is the primary product output. Graph views, validation reports, ontology change logs, and artifact catalogs are supporting surfaces that help users trust and manage ContextPack generation.

Decision: the first implementation handoff artifact is an implementation-ready task breakdown, not a compact PRD.

Decision: existing `ontology/tbox.yaml`, `ontology/abox.yaml`, `ontology/tbox.json`, and `ontology/abox.json` are treated as seed data. The target source-of-truth layout is `ontology/tbox.yaml`, split YAML files under `ontology/abox/`, `ontology/catalog/`, JSONL logs under `ontology/logs/`, and rebuildable generated indexes under `ontology/generated/`. YAML is authoritative; JSON should be generated/exported or removed later.

## Proposed ontology layers

### 1. T-Box

Defines the concept system for a reusable user knowledge space.

Candidate entity types:

- `Workspace`
- `Project`
- `StudyContext`
- `Meeting`
- `KnowledgeArtifact`
- `Decision`
- `Concept`
- `Claim`
- `Person`
- `Codebase`
- `ArtifactSource`
- `ArtifactFormat`
- `ArtifactCatalogEntry`
- `EvidencePath`
- `OntologyChangeEvent`

Candidate relation types:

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

Each relation should define domain, range, cardinality where useful, and whether it can be inferred.

### 2. A-Box

Stores actual facts.

Example facts:

- `anseonghun-main` is a `Workspace`
- `resume-apply` is a `Project`
- `2026-05-16-auth-study` is a `Meeting`
- `oauth-note.md` is a `KnowledgeArtifact` with `purpose: study`
- `oauth-note.md` has an `ArtifactFormat` of `markdown`
- `oauth-note.md` has an `ArtifactSource` pointing to a local file path
- `oauth-note.md` has an `ArtifactCatalogEntry` with metadata and extraction status
- `oauth-note.md` produces an `OntologyChangeEvent` when ingestion creates or updates facts
- `oauth` is a `Concept`
- `claim-oauth-access-token` is a `Claim`
- `decision-123` is a `Decision`
- `evidence-path-123` is an `EvidencePath` explaining why a returned item is relevant

### 3. Rules / Axioms

Defines constraints and inference rules.

Candidate rules:

- A `Meeting` may `discusses` a `Project` or `Concept`.
- A `Decision` must belong to exactly one `Project` or `StudyContext`.
- If a `KnowledgeArtifact` explains a `Concept`, and a `Project` depends on that `Concept`, the `KnowledgeArtifact` is relevant context for the `Project`.
- If a `Meeting` produced a `Decision`, the `Meeting` supports that `Decision` as evidence.
- If a `Decision` is deprecated, it must name a replacement decision.
- A `Claim` may reference a `Concept` and be supported by a `KnowledgeArtifact`.

### 4. Reasoner

Performs consistency checks and inference.

Required capabilities:

- invalid relation detection
- domain/range validation
- orphan entity detection
- duplicate concept detection
- context relevance inference
- evidence path inference
- evidence-gated context pack inclusion
- deprecated/superseded fact detection
- minimal context pack generation for a query

## MVP scope

For a short MVP, build the smallest vertical slice:

1. Write `ontology/tbox.yaml` with reusable user knowledge entity types, relation types, and domain/range rules.
2. Write `ontology/abox/*.yaml` with sample projects, meetings, knowledge artifacts, concepts, decisions, artifact sources, and artifact formats.
3. Implement a validator for domain/range violations, missing references, orphan entities, and required fields.
4. Implement simple inference for concept-centered and project-centered context relevance.
5. Implement a query demo that returns a transient ContextPack with relevant entities, relation paths, and source documents.
6. Add a minimal browser workbench for editing the YAML-backed ontology, visualizing relation paths, running validation, and previewing context packs.
7. Generate graph/search indexes from the YAML ontology files instead of making any database authoritative.
8. Implement catalog-first ingestion: register broad file formats with metadata even if full content extraction is unavailable.
   8a. Implement full-text extraction first for Markdown, plain text, YAML/YML, JSON, and optionally CSV; keep XLS/XLSX, PPT/PPTX, DOC/DOCX, PDF, and images metadata-only initially.
9. Automatically create and update ontology facts from ingestion and extraction results.
10. Record all ontology fact creation, update, deletion, extraction, and inference changes in a browser-visible Ontology Change Log.
11. Use a graph-oriented generated JSON index for relationship traversal and evidence paths; use local search indexes for artifact text retrieval only when needed. Avoid making an RDB the primary ontology model.
12. Keep runtime dependencies infrastructure-neutral and local-first; avoid mandatory cloud services, managed graph databases, or hosted vector databases.

## First end-to-end demo scenario

Decision: the first demo scenario is OAuth learning/project context retrieval.

Demo flow:

1. User adds a folder containing Markdown, YAML, and TXT notes.
2. The system catalogs files as Knowledge Artifacts.
3. The system extracts concepts and claims from text-native files.
4. The system automatically creates ontology facts and Ontology Change Log entries.
5. The user opens the Ontology Workbench and sees artifact catalog, generated facts, change log, and evidence graph.
6. The user asks: "OAuth 관련해서 내가 전에 정리한 자료와 관련 프로젝트를 찾아줘."
7. The system returns a minimal evidence-backed ContextPack.

## ContextPack shape

Decision: a ContextPack contains these sections:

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

`Excluded Candidates` is included to make the system trustworthy by showing which candidates were considered but rejected.

## Target demo query

Example query:

> OAuth 관련해서 내가 전에 정리한 자료와 관련 프로젝트를 찾아줘.

Expected style of output:

```text
ContextPack: OAuth

Query:
OAuth 관련해서 내가 전에 정리한 자료와 관련 프로젝트를 찾아줘.

Summary:
OAuth 관련 학습 노트, 프로젝트 의존성, 회의 기록이 확인되었고 각 항목은 evidence path를 가진다.

Relevant Concepts:
- OAuth
- Access Token
- Refresh Token

Relevant Knowledge Artifacts:
- oauth-note.md (`purpose: study`)

Relevant Claims:
- claim-oauth-access-token

Relevant Decisions:
- decision-123

Relevant Projects / Study Contexts:
- command-center
- resume-apply

Relevant Meetings:
- 2026-05-16-auth-study.md

Evidence Paths:
- Project(command-center) depends_on Concept(OAuth)
- KnowledgeArtifact(oauth-note.md) explains Concept(OAuth)

Excluded Candidates:
- unrelated-auth-note.md — mentions authentication but has no evidence path to OAuth
```

## Open design questions

1. Should migration happen before feature work, or in parallel with the first validator/reasoner slice?
