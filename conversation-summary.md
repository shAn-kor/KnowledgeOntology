# 개인 온톨로지 에이전트 대화 정리

작성일: 2026-05-16

## 1. 출발점

젠스파크 해커톤 가이드 이미지에서 출발해, 단순한 생산성 앱이나 회의록 요약 도구가 아니라 **내 모든 프로젝트, 스터디, 회의, 공부 자료, 문서 전체를 연결하고 관리하는 개인 온톨로지 기반 AI 시스템**으로 아이디어가 확장되었다.

핵심 문제의식은 다음과 같다.

- 여러 프로젝트와 스터디 자료가 흩어져 있다.
- AI에게 매번 필요한 파일이나 맥락을 직접 찾아서 제공해야 한다.
- Finder, 검색, 문서 탐색에 시간이 낭비된다.
- AI가 전체 자료를 무작정 읽으면 토큰이 낭비된다.
- 따라서 AI가 먼저 지식 구조를 탐색하고, 필요한 최소 컨텍스트만 찾아오는 구조가 필요하다.

## 2. 초기 프로젝트 방향

처음에는 다음과 같은 이름으로 방향을 잡았다.

- Personal Knowledge Ontology Agent
- Knowledge Compass
- Project Memory Graph
- Ontology Copilot
- Context Navigator
- Second Brain Agent
- AI Knowledge Cartographer

이후 논의에서 단순 knowledge graph보다 더 엄밀한 온톨로지 구조가 필요하다는 점이 명확해졌고, 이름 후보도 다음처럼 조정되었다.

- Personal Ontology Reasoner
- Context Reasoner

핵심 한 줄 피치는 다음과 같다.

> 스키마와 사실을 분리하고, domain/range 규칙으로 관계를 검증하며, 추론을 통해 프로젝트·회의·스터디 노트·문서에서 필요한 최소 컨텍스트만 찾아주는 개인 온톨로지 시스템.

## 3. 생성한 프로젝트 폴더

프로젝트 폴더를 생성했다.

```text
/Users/anseonghun/Documents/project/personal-knowledge-ontology-agent
```

현재 이 문서도 해당 폴더에 저장된다.

## 4. Command Center 온톨로지 분석

참고한 기존 프로젝트:

```text
/Users/anseonghun/Downloads/command-center-main
```

이 프로젝트의 온톨로지는 완전한 지식 그래프 DB라기보다 **코드 중심 탐색 지도**에 가깝다. AI가 도메인 작업을 시작할 때 어느 도메인, 어느 개념, 어느 wiki 문서, 어느 repo/package를 봐야 하는지 알려주는 구조다.

탐색 흐름은 다음과 같다.

```text
질문
→ ontology/index.yaml
→ ontology/abox/{domain}.yaml
→ wiki_doc으로 비즈니스 맥락 진입
→ repo + package로 코드 맥락 진입
```

주요 파일은 다음과 같다.

- `ontology/index.yaml`: 도메인 목록, A-Box 파일, repo, infra, summary를 정의하는 진입점
- `ontology/tbox.yaml`: entity type, relation type, 필수 필드, 제약 조건을 정의하는 T-Box
- `ontology/abox/`: 실제 도메인 인스턴스가 들어 있는 A-Box
- `ontology/abox/infra.yaml`: 공유 인프라 entity
- `ontology/abox/cross-domain.yaml`: 도메인 간 관계
- `wiki/ontology-design.md`: 온톨로지 설계 배경
- `.claude/rules/ontology-rules.md`: AI가 ontology를 읽고 갱신하는 운영 규칙

현재 Command Center에는 다음이 있다.

- 도메인 3개
  - `commerce-catalog`
  - `commerce-order`
  - `commerce-inventory`
- 공유 인프라 6개
  - `mysql`
  - `redis`
  - `kafka`
  - `s3`
  - `elasticsearch`
  - `cloudfront`
- 도메인 entity 23개
- relation 50개

Command Center의 entity type:

- `process`
- `data`
- `table`
- `infra`
- `external`
- `service`

Command Center의 relation type:

- `part_of`
- `owns`
- `consumes`
- `produces`
- `depends_on`
- `provides`
- `references`
- `triggers`
- `gates`
- `deployed_in`

## 5. Command Center 구조의 장점과 한계

장점:

- T-Box와 A-Box가 분리되어 있다.
- relation마다 domain/range 제약이 있다.
- entity와 relation이 명시적으로 분리되어 있다.
- wiki 문서와 코드 위치가 entity에 연결되어 있다.
- AI가 무작정 wiki 전체를 검색하지 않고 ontology를 진입점으로 삼도록 설계되어 있다.

한계:

- 실제 reasoner가 없다.
- inference 결과를 보여주는 흐름이 없다.
- consistency validator가 앱 흐름 안에서 명확히 드러나지 않는다.
- relation 의미가 아직 탐색용에 가깝다.
- 코드 도메인 중심이라 개인 프로젝트, 스터디, 회의, 자료 전체를 표현하기에는 entity type이 부족하다.

## 6. 온톨로지와 Knowledge Graph의 차이

논의 중 핵심 정리는 다음이었다.

Knowledge Graph는 대체로 다음에 가깝다.

- 노드와 엣지가 있다.
- 탐색과 검색에 유용하다.
- 관계가 많아도 형식적 제약이 약할 수 있다.
- 설명적 구조에 머무를 수 있다.

Ontology는 다음을 포함해야 한다.

- 도메인의 개념 체계를 정의한다.
- T-Box와 A-Box를 분리한다.
- 관계마다 domain과 range를 정의한다.
- 어떤 관계가 가능한지와 불가능한지를 명시한다.
- 어떤 조건에서 새로운 사실을 추론할 수 있는지 정의한다.
- reasoner로 정합성 검사와 inference를 수행한다.

따라서 이번 프로젝트는 단순히 다음처럼 끝나면 부족하다.

```text
Document --mentions--> OAuth
Project --related_to--> OAuth
```

대신 다음처럼 명시해야 한다.

```text
Concept(OAuth)
StudyMaterial(A) explains Concept(OAuth)
Meeting(B) discusses Concept(OAuth)
Project(C) depends_on Concept(OAuth)
Decision(D) references Concept(OAuth)

Rule:
X가 Concept(C)를 explains/discusses/references 하고,
질문이 C를 대상으로 하면,
X는 관련 근거 자료다.
```

## 7. 필요한 온톨로지 구조

프로젝트는 최소한 다음 네 계층을 가져야 한다.

### 7.1 T-Box

세계의 개념 체계를 정의한다.

예시 entity type:

- `Project`
- `StudyContext`
- `Meeting`
- `Document`
- `StudyMaterial`
- `Decision`
- `Concept`
- `Task`
- `Person`
- `Codebase`
- `Source`
- `ContextPack`

예시 relation type:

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

### 7.2 A-Box

실제 사실을 저장한다.

예시:

```text
resume-apply is a Project
2026-05-16-meeting is a Meeting
oauth-note is a StudyMaterial
access-token is a Concept
decision-123 is a Decision
```

### 7.3 Rules / Axioms

제약과 추론 규칙을 정의한다.

예시:

- Meeting은 Project 또는 Concept를 `discusses` 할 수 있다.
- Decision은 정확히 하나의 Project 또는 StudyContext에 속해야 한다.
- Document가 Concept를 설명하고 Project가 그 Concept에 의존하면, Document는 Project의 관련 컨텍스트다.
- Meeting이 Decision을 만들었다면, Meeting은 Decision의 supporting evidence다.
- deprecated된 Decision이 있으면 대체 Decision을 명시해야 한다.

### 7.4 Reasoner

정합성 검사와 inference를 수행한다.

필요 기능:

- invalid relation detection
- domain/range validation
- orphan entity detection
- duplicate concept detection
- context relevance inference
- evidence path inference
- deprecated/superseded fact detection
- query에 필요한 최소 context pack 생성

## 8. 핵심 사용 시나리오

예시 질문:

```text
OAuth 관련해서 내가 예전에 정리한 내용 찾아줘
```

Reasoning path:

```text
OAuth is a Concept
OAuth appears in StudyMaterial A
OAuth was discussed in Meeting B
Project C depends_on OAuth
Decision D references OAuth
Therefore:
A + B + C + D를 압축 컨텍스트로 반환
```

원하는 결과는 단순 검색 결과가 아니라 다음이어야 한다.

- 관련 개념
- 관련 프로젝트
- 관련 회의
- 관련 결정사항
- 관련 공부 자료
- 출처 경로
- AI에게 바로 넣을 수 있는 압축 context pack

## 9. 유사 서비스와 오픈소스

정확히 같은 제품은 찾기 어렵지만, 다음 영역의 도구들이 유사하다.

### 9.1 제품 방향이 가까운 도구

- Graphiti / Zep
  - AI agent용 temporal knowledge graph
  - incremental update, hybrid search, custom entity, MCP 사용 가능
- Textrawl
  - local-first 개인 지식 베이스
  - 문서, semantic search, memory, conversation, knowledge graph 성격
- Atomic
  - AI-native local knowledge graph
  - 노트, semantic search, wiki synthesis, agent chat, auto-tagging, MCP integration
- MindStore
  - semantic search와 connected knowledge graph를 내세우는 개인 지식 시스템
- Engram
  - agent를 위한 MCP 스타일 장기 기억/지식 베이스

이들은 "AI가 내 컨텍스트를 찾아준다"는 방향에는 가깝지만, 엄밀한 온톨로지라기보다 AI memory 또는 personal knowledge graph에 더 가깝다.

### 9.2 온톨로지 / Reasoner 기반 도구

- Protégé
  - 대표적인 오픈소스 OWL 온톨로지 에디터
- Apache Jena
  - RDF, OWL, SPARQL, reasoner를 다루는 Java 프레임워크
- Eclipse RDF4J
  - RDF 저장, 질의, 추론, 검증을 다루는 오픈소스 프레임워크
- SHACL
  - RDF 그래프를 제약 조건으로 검증하는 W3C 표준
- Ontotext GraphDB
  - RDF DB와 reasoning을 제공하는 제품

이 영역이 진짜 온톨로지 구현에 가깝다. T-Box, A-Box, OWL/RDF, validation, inference를 다룬다.

### 9.3 GraphRAG / 검색 프레임워크

- Microsoft GraphRAG
  - 텍스트에서 LLM 기반 knowledge graph를 만들고 retrieval/summarization에 사용
- LlamaIndex Property Graph Index
  - property graph 생성/질의, graph retriever, vector retriever, Text-to-Cypher 지원
- Neo4j GraphRAG
  - 문서에서 entity/relation을 뽑아 graph/vector retrieval에 사용
- LightRAG
  - graph structure와 text indexing/retrieval을 결합한 RAG 프레임워크
- OpenSPG KAG
  - 전문 도메인 지식 베이스용 logical-form-guided reasoning/retrieval 프레임워크

이들은 retrieval 구현에는 도움이 되지만, 대부분은 엄밀한 온톨로지 시스템이라기보다 knowledge graph RAG에 가깝다.

## 10. 차별점

이 프로젝트의 차별점은 다음 문장으로 정리할 수 있다.

> 단순히 "내 노트와 대화"가 아니라, 명시적 온톨로지로 내 지식을 검증하고 추론한 뒤, 출처가 있는 최소 컨텍스트만 AI에게 가져오는 시스템.

기존 personal knowledge graph 서비스와 달라야 할 점:

- T-Box/A-Box 분리
- domain/range 검증
- reasoner 기반 추론
- query별 context pack 생성
- 출처 기반 evidence path 제공
- 토큰 절약을 목표로 한 최소 컨텍스트 검색
- 프로젝트, 회의, 스터디, 문서, 코드까지 모두 포괄

## 11. 다음 MVP 방향

90분 또는 짧은 해커톤 MVP라면 범위를 줄여야 한다.

권장 MVP:

1. `ontology/tbox.yaml` 작성
   - 개인 지식 도메인의 entity type, relation type, domain/range 정의
2. `ontology/abox/*.yaml` 작성
   - 실제 샘플 프로젝트, 회의, 공부 자료, 개념, 결정사항 몇 개를 입력
3. validator 작성
   - domain/range 위반
   - 존재하지 않는 entity 참조
   - orphan entity
   - 필수 필드 누락
4. 간단한 inference 작성
   - Concept 기준 관련 자료 추론
   - Project 기준 필요한 context pack 추론
5. query demo 작성
   - 질문을 넣으면 관련 entity, relation path, source document를 반환

초기 데모 질문 예시:

```text
resume 프로젝트 지원 최적화와 관련된 이전 결정, 공부 자료, 회의 내용을 찾아줘.
```

또는:

```text
OAuth 관련해서 내가 전에 정리한 자료와 관련 프로젝트를 찾아줘.
```

MVP 결과물은 다음처럼 나오면 좋다.

```text
Context Pack: OAuth

Relevant Concepts:
- OAuth
- Access Token
- Refresh Token

Relevant Study Materials:
- oauth-note.md

Relevant Meetings:
- 2026-05-16-auth-study.md

Relevant Projects:
- command-center
- resume-apply

Evidence Paths:
- Project(command-center) depends_on Concept(OAuth)
- StudyMaterial(oauth-note) explains Concept(OAuth)
- Meeting(auth-study) discusses Concept(OAuth)
```

## 12. 현재 결론

이 프로젝트는 단순 knowledge graph 또는 RAG 앱으로 만들면 약하다. 핵심은 **온톨로지의 형식성**이다.

반드시 가져야 할 질문:

- 도메인의 개념 체계를 정의했는가?
- T-Box와 A-Box를 분리했는가?
- 관계마다 domain과 range를 정의했는가?
- Reasoner로 추론검사를 해봤는가?
- Inference 예시를 설명할 수 있는가?

이 질문에 답할 수 있어야 "온톨로지 기반 개인 지식 시스템"이라고 부를 수 있다.
