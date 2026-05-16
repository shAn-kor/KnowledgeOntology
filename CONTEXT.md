# Knowledge Ontology Management System

An ontology management system for user-owned knowledge across development projects, study notes, meeting records, documents, decisions, and concepts so an AI agent can retrieve small evidence-backed context. The system should be usable by many people, not hard-coded to one person's workflow.

## Language

**Ontology Workbench**:
A browser-based workspace for configuring and inspecting a user's ontology before using it for AI tasks.
_Avoid_: Graph editor, dashboard, admin UI

**User Knowledge Space**:
The bounded body of knowledge one user manages in the system, including projects, study materials, meetings, documents, decisions, and concepts.
_Avoid_: Personal-only vault, developer project, note folder

**Single-User Workspace**:
The MVP ownership model where one user owns and edits one User Knowledge Space without team collaboration features.
_Avoid_: Team workspace, shared workspace, organization

**Ontology**:
An explicit model of a user's knowledge concepts, relationships, constraints, and inference rules.
_Avoid_: Loose knowledge graph, note search index

**T-Box**:
The schema layer that defines allowed entity types, relation types, and constraints.
_Avoid_: Schema file, config file

**A-Box**:
The fact layer that records actual projects, meetings, knowledge artifacts, concepts, decisions, and their relationships.
_Avoid_: Data file, node list

**Knowledge Artifact**:
A user-owned content item produced while working or studying, such as a note, meeting record, spreadsheet, slide deck, project document, text file, or YAML file.
_Avoid_: Document, study material, file node

**Artifact Source**:
The concrete location or origin of a Knowledge Artifact, such as a local file path, URL, repository path, export, or upload.
_Avoid_: Knowledge artifact, document body

**Artifact Format**:
The file or container format used to ingest a Knowledge Artifact, such as Markdown, YAML, plain text, spreadsheet, presentation, PDF, or image.
_Avoid_: Semantic type, entity type, purpose

**Artifact Catalog**:
The inventory of discovered Knowledge Artifacts and their metadata, even when full content extraction is not available yet.
_Avoid_: Full-text index, parsed corpus

**Ontology Files**:
Version-controlled YAML files that are the authoritative source for the T-Box and A-Box.
_Avoid_: Database source, generated index, cache

**Decision**:
An explicit choice made by the user, project, study, or team, usually with alternatives or consequences.
_Avoid_: Claim, extracted fact, general statement

**Claim**:
A statement extracted from or asserted about a Knowledge Artifact that may support reasoning but is not itself a choice.
_Avoid_: Decision, task, concept

**Generated Fact**:
An ontology fact automatically created or updated by ingestion, extraction, or inference.
_Avoid_: Suggested fact, draft fact

**Ontology Change Log**:
The browsable history of ontology fact creation, update, deletion, and generation events.
_Avoid_: Debug log, application log, terminal output

**Generated Index**:
A rebuildable query structure derived from Ontology Files, Artifact Catalog entries, extracted text, and Ontology Change Log events.
_Avoid_: Source of truth, primary ontology store

**Graph Index**:
A generated index optimized for traversing ontology entities, relationships, evidence paths, and inferred relevance.
_Avoid_: Relational primary database, spreadsheet table

**Evidence Path**:
A concrete chain of ontology facts that explains why an item is relevant to a query or context pack.
_Avoid_: Search score, loose similarity, unexplained recommendation

**ContextPack**:
The primary product output: a transient query result that bundles only evidence-backed knowledge needed for an AI task.
_Avoid_: Saved ontology entity, permanent fact, generic search results, secondary UI artifact

**Infrastructure-Neutral Runtime**:
A local-first runtime that can run without depending on a specific cloud provider, managed database, hosted graph service, or proprietary infrastructure.
_Avoid_: Cloud-only deployment, vendor-locked runtime, managed-service requirement

## Relationships

- A **Single-User Workspace** contains one **User Knowledge Space**.
- A **User Knowledge Space** is organized by an **Ontology**.
- The **Ontology Workbench** configures and inspects the **Ontology**.
- The **Ontology** separates the **T-Box** from the **A-Box**.
- The **A-Box** must conform to the **T-Box**.
- The **Ontology Workbench** edits the **Ontology Files**.
- Search, visualization, and validation indexes are **Generated Indexes** built from the **Ontology Files**.
- A **Knowledge Artifact** is located by one or more **Artifact Sources**.
- An **Artifact Format** describes how a **Knowledge Artifact** is ingested, not what it means.
- The **Artifact Catalog** can contain a **Knowledge Artifact** before its full content has been extracted.
- A **Decision** is distinct from a **Claim**.
- Ingestion may create or update a **Generated Fact** automatically.
- Every **Generated Fact** change must be recorded in the **Ontology Change Log**.
- The **Ontology Workbench** shows the **Ontology Change Log**.
- A **Graph Index** supports relationship traversal and evidence-path queries.
- A **ContextPack** is the primary product output.
- A **ContextPack** is generated from the **Ontology** at query time.
- A **ContextPack** may include an item only when at least one **Evidence Path** is available.
- The MVP uses an **Infrastructure-Neutral Runtime**.

## Example dialogue

> **Dev:** "Can the **Ontology Workbench** be a freeform graph editor like a canvas?"
> **Domain expert:** "No — it should make the **T-Box** and **A-Box** easy to configure and inspect through **Ontology Files**, but the product is still about trustworthy ontology-backed AI context."

## Flagged ambiguities

- "브라우저상에서 쉽게 설정과 보는거" was resolved as **Ontology Workbench**, not a generic graph editor or dashboard.
- "DB-first browser editing" was rejected for MVP; **Ontology Files** remain authoritative, while databases or graph indexes are generated caches.
- "personal knowledge" was narrowed too much; resolved scope is a reusable **User Knowledge Space** product for many users, not a system hard-coded only for one person or only for development projects.
- MVP ownership is **Single-User Workspace**: collaboration, teams, permissions, and shared editing are postponed.
- `Document` and `StudyMaterial` were too narrow for broad user work/study outputs; resolved canonical term is **Knowledge Artifact**.
- File extensions such as YAML, Markdown, TXT, XLS, and PPT are **Artifact Formats**, not separate ontology entity types.
- "Cover many extensions" means catalog-first, progressive extraction; it does not require complete parsing for every format in the MVP.
- "Ingestion candidates only" was rejected; ingestion may create and update **Generated Facts** automatically, but every change must leave a browsable **Ontology Change Log** entry.
- "DB" does not mean an RDB-first ontology store; ontology traversal should use generated graph/search indexes, while files remain authoritative.
- The system must not require a specific infrastructure provider or managed backend; local-first, replaceable components are preferred.
- `Decision` was narrowed to explicit choices only; general extracted statements are **Claims**, not decisions.
- Relevance requires evidence: no **Evidence Path**, no inclusion in a **ContextPack**.
- **ContextPack** is a transient generated view, not a core persisted ontology fact; saved snapshots may be added later.
- **ContextPack** was confirmed as the core product output; graph, validation, logs, and artifact catalog are supporting surfaces.
