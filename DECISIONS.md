# KCRO: architecture decision record

This file records the decisions behind KCRO, the Kubernetes Cybersecurity Research Ontology,
its mapping pipeline and its knowledge graphs, from the first commit (November 2025) to
release 0.5.3 (17 December 2026). For each decision it says what the problem was, what was
decided, what was rejected, and what followed from it, with the commits and files that
show it.

It complements three other documents:

- [`CHANGELOG-CORPORA.md`](CHANGELOG-CORPORA.md), the dated work log with every measurement;
- [`results/`](results/), the result files, with `portability-table-v050.md` and
  `portability-table-v052.md` as the summaries;
- [`MAPPER.md`](MAPPER.md), how the mapper turns a manifest into triples.

When this file and a result file disagree on a number, the result file is right.

Status values: **Accepted** (in force), **Superseded** (replaced by a later record, named),
**Open** (known, not decided).

---

## Timeline

| Date | Version | Event | Commit / tag |
|---|---|---|---|
| 2025-11-10 | | Repository created | `ebd62dd` |
| 2026-06-04 | | Graph visualizer (SPARQL drill-down, full-graph views) | `86d1ba9` |
| 2026-06-10 | 0.3.0 draft | First ontology draft and mapper | `786a430` |
| 2026-06-13 | | ABox regenerated, SPARQL panel, competency-question harness | `b3a4252` |
| 2026-06-15 | | Ontology FAIRified (metadata, licence, IRIs) | `33e40d6` |
| 2026-06-18 | 0.3.0 | Restructured layout; released as the thesis artefact | `b2d43b5`, tag `v0.3.0` |
| 2026-06-22 | | `verify_counts.py`, the guard on the released graph | `e2e00d2` |
| 2026-06 | 0.4.0 | Instance-level provenance (branch `v0.4.0-provenance`, never tagged) | |
| 2026-07-03 | | Thesis defended (TScIT 45, University of Twente) | |
| 2026-09-22 to 09-27 | | Three new corpora built: Rahman, the Stack, GitOps | `7a4a4ff` |
| 2026-11-12 | 0.5.0-draft | Custom resources, GitOps delivery kinds, results on four corpora | `9c57635` to `0fbb3e4` |
| 2026-12-07 | | Co-author review; fixes to CronJobs, repository identity, provenance | `00455f7` |
| 2026-12-08 | 0.5.0 | Full rebuild and release; Zenodo DOI 10.5281/zenodo.24981012 | `327f43d`, `2da6c06`, tag `v0.5.0` |
| 2026-12-09 | | WIDOCO documentation on GitHub Pages | `831a2b4`, `99a77fe` |
| 2026-12-10 | | w3id content negotiation live; FOOPS! 81% | `72e8c69` |
| 2026-12-14 | | Precision verdicts recorded (91 of 91 correct) | `446c7eb` |
| 2026-12-14 | 0.5.1 | Fuller metadata; prefix.cc; LOV submission; FOOPS! 92%; DOI 10.5281/zenodo.25207397 | `af262b4`, `53f1a20`, tag `v0.5.1` |
| 2026-12-14 | | Ontological (UFO) review received | |
| 2026-12-15 | 0.5.2 | Modelling revised after that review; full rebuild; DOI 10.5281/zenodo.25214857 | `4376131`, `c5810e2`, tag `v0.5.2` |
| 2026-12-15 | | Two peer reviews of the paper draft; resolution counted per reference, Stack answers compared, test set and query guide | `0b8c9da`, `b094553`, `ca578c6` |
| 2026-12-17 | | Number check of the paper before submission: two text errors and one stale result file corrected | `4f00648` |
| 2026-12-17 | 0.5.3 | Validation experiments; ReplicationController and hostPath added; two definitions corrected; parallel full rebuild, timings repeated alone | `2cd9ba9`, tag `v0.5.3` |

---

## Part A. Foundations (0.3.0, thesis)

### ADR-01. Build a semantic layer on top of KubeObjects, without republishing it

- **Date:** 2025-11 to 2026-06. **Status:** Accepted.
- **Context.** KubeObjects (Grella et al., 2026) is a large, deduplicated corpus of real
  Kubernetes manifests with repository metadata. What was missing was a formal vocabulary
  for security findings and a graph that can be queried and reasoned over.
- **Decision.** KCRO adds the ontology, a mapper and the graphs. It reads the corpus as
  published and does not modify or redistribute it. The manifests stay the authoritative
  source, and every object in the graph points back to them (see ADR-08).
- **Consequences.** Anyone with the corpus can rebuild the graphs. The repository carries
  only derived data.

### ADR-02. Ground the ontology in gUFO

- **Date:** 2026-06. **Status:** Accepted.
- **Context.** A Kubernetes configuration mixes things (Pods, Services), dependencies
  between things (a RoleBinding that grants a Role to a ServiceAccount, a Service that
  routes to Pods) and properties of things (a container that runs privileged). A flat
  vocabulary would mix these up.
- **Decision.** Use gUFO, the lightweight OWL implementation of the Unified Foundational
  Ontology. Kubernetes object types are **kinds** (`gufo:Kind`). Shared supertypes are
  **categories** (for example `Workload`). Cross-object references are **relators** that
  mediate their relata. Security findings are **aspects** that inhere in the object they
  are about. Each class is also an instance of its gUFO meta-type (punning), as gUFO
  intends.
- **Rejected.** A plain OWL taxonomy with object properties for references: it cannot say
  that a reference is itself an entity with its own provenance and existence conditions.
- **Consequences.** The graphs can be checked for consistency against gUFO with an OWL
  reasoner (HermiT). The reviews in December 2026 (Part E) were judged against UFO's
  rules, and the model was changed to meet them.

### ADR-03. Model misconfigurations as aspects, not as SHACL shapes

- **Date:** 2026-06, stated explicitly 2026-12. **Status:** Accepted.
- **Context.** A misconfiguration could also be written as a SHACL shape that a manifest
  violates.
- **Decision.** A finding is an individual with an IRI that inheres in the object.
- **Why.** A shape gives a validation report beside the graph, not a statement in it. An
  aspect can be counted, linked to the risk layer, annotated with its grounding (CIS,
  NSA/CISA, Kubernetes Pod Security Standards), and joined with other findings in one
  query, as the multi-hop competency questions require.
- **Consequences.** SHACL is still useful for checking that a graph conforms to KCRO.
  The two can coexist; no shapes are published yet.

### ADR-04. Treat a missing safe setting as a finding

- **Date:** 2026-06; wording revised 2026-12-07 and 2026-12-15. **Status:** Accepted.
- **Context.** Several risks are absences: `runAsNonRoot` not set, no resource limits.
  UFO aspects normally inhere because of something present.
- **Decision.** An absence that leaves a capability open is recorded as an aspect of the
  object, following the COVER reference ontology's view of vulnerabilities as
  dispositions. Since 0.5.2 the ontology and the paper call this a **pragmatic choice**,
  not a claim that absences are natural properties.
- **Consequences.** Absence findings can be queried like any other finding. How they are
  computed matters; see ADR-27.

### ADR-05. A deterministic mapper with stable IRIs; the released graph is frozen

- **Date:** 2026-06. **Status:** Accepted.
- **Decision.** `src/instantiate_kcro.py` maps each manifest to triples with no
  randomness. An object's IRI is a hash of (repository, kind, namespace, name), so the same
  input always gives the same graph. The 0.3.0 graph `ontology/kcro-abox.ttl`
  (537,947 triples) is kept exactly as released and evaluated in the thesis, and
  `src/verify_counts.py` checks that it has not changed.
- **Consequences.** Later mapper fixes (ADR-17) change the numbers of new graphs but never
  the released one. 0.3.0 can be rebuilt exactly only from tag `v0.3.0`.

### ADR-06. Answer competency questions with indexed joins, and check them with SPARQL

- **Date:** 2026-06; SPARQL check 2026-12. **Status:** Accepted.
- **Context.** rdflib's SPARQL took minutes to hours on the full graph.
- **Decision.** `src/cq_runner.py` answers the competency questions as indexed dictionary
  joins (seconds). In December 2026 all 14 were also written in SPARQL
  (`src/sparql_cqs.py`) and run in Oxigraph. The answers must be equal, and they are. CQ1
  to CQ8 are also recomputed from the raw manifests by `src/crosscheck_cqs.py`, without
  the graph.
- **Consequences.** There are three independent implementations, and a disagreement
  between them points to a bug. The cross-check found the CronJob bug (ADR-17).

### ADR-07. Visualizer: GPU 2D and a precomputed 3D layout

- **Date:** 2026-06. **Status:** Accepted (side tool, not part of the evaluated resource).
- **Context.** The 0.3.0 graph has about 208,000 instance nodes. `3d-force-graph` draws
  one mesh per node, and force layouts (igraph DRL/FR/LGL) are far too slow. The graph is
  also a forest of about 16,000 disconnected pod clusters, so a global force layout is
  the wrong shape anyway.
- **Decision.** Cosmos for live 2D on the GPU. For 3D, a precomputed "galaxy" layout
  (`src/compute_layout.py`: connected components, each placed around a centre) drawn as
  one point cloud. Per-pod drill-down uses live SPARQL CONSTRUCT.
- **Consequences.** The viewer was checked over HTTP, not in a browser, and
  `results/full_positions.bin` predates the 0.5.x graphs (Open, see Part F).

---

## Part B. Provenance and new corpora (0.4.0, 2026-06 to 2026-09)

### ADR-08. Record where every object comes from

- **Date:** 2026-06 (0.4.0); extended 2026-12-07. **Status:** Accepted.
- **Context.** A finding is only useful if one can go back to the manifest it came from.
  The thesis named the lack of instance-level provenance as a limitation.
- **Decision.** Each object and container is linked to its source `kcro:Repository` with
  `prov:wasDerivedFrom`, with namespace, stars, forks and language. From 0.5.0,
  `kcro:sourcePath` and `kcro:sourceCommit` give the file and commit, on the corpora
  that have them (GitOps, Rahman, Stack).
- **Consequences.** The KubeObjects graph grew from 537,947 to 680,035 triples, purely
  additively. When this was merged into the custom-resource branch, git merged the mapper
  without a conflict but silently dropped the provenance code. The file was rebuilt by
  hand. Since then every rebuild is compared with the previous one, not trusted
  because the merge was clean.

### ADR-09. Test portability on three more corpora with one input format

- **Date:** 2026-09-22 to 2026-09-27. **Status:** Accepted.
- **Context.** The thesis evaluated KCRO on one corpus. A resource-track reviewer will
  ask whether it works on other data.
- **Decision.** Three more corpora, all written to the same JSONL line format
  (`repo_full_name, path, commit, corpus, host, content`), so one loader and one
  smoke test serve all four:
  - **Rahman et al.** (TOSEM 2023), rebuilt from their published URL tables. 1,985 of
    2,039 URLs could still be fetched; 54 had gone. This corpus can no longer be rebuilt
    exactly.
  - **the-stack-yaml-k8s**, downloaded (276,520 manifests).
  - **GitOps**, collected from the GitHub API by a recorded protocol
    (`gitops/PROTOCOL.json`): five topic queries, 970 candidates, 100 fetched, 57 admitted.
- **Rejected.** Shallow `git clone` for GitOps. The machine's git was blocked by the
  Xcode licence, so each repository was fetched as a tarball pinned to a commit SHA. The
  tree is the same, and the commit is stated rather than implied.
- **Consequences.** `src/smoke_corpus.py` checks every corpus before ingest. Its
  field-name check caught a bug in which all JSONL rows got the repository "repo", which
  merged 108 of 1,858 Rahman objects (5.8%). The bug was fixed before any figure was
  published. Weaknesses kept as stated limitations: all 57 GitOps repositories were
  admitted by topic, and the "contains a Flux or Argo resource" rule never admitted one
  on its own; only 30 of the 57 contain such a resource.

### ADR-10. Never publish corpus files

- **Date:** 2026-09. **Status:** Accepted.
- **Context.** The corpora hold third-party manifests word for word, and the Rahman corpus
  contains a real credential (a Grafana API key).
- **Decision.** Corpus JSONL files are git-ignored and never pushed. The branch that
  holds the pipeline work in progress (`corpus-pipeline`) stays local. Graphs are
  released; raw manifests are not. GitHub push protection is never bypassed.
- **Consequences.** Reproduction needs the build scripts and their sources (Section 8 of
  the changelog). Depositing an archived corpus would first need a decision on redaction
  (Open).

---

## Part C. Custom resources (0.5.0, 2026-11 to 2026-12)

### ADR-11. Select classes by (API group, kind), and add them in measured steps

- **Date:** 2026-11-12. **Status:** Accepted.
- **Context.** With the 17 kinds of 0.3.0, coverage (share of objects that get a class)
  was 80.7% on KubeObjects but 38.3% on GitOps, because GitOps repositories are mostly
  custom resources. Kind names are reused across projects: a Knative `Service` is not a
  Kubernetes `Service`.
- **Decision.** New classes are keyed on the pair (API group, kind) in `GROUP_KIND_CLASS`.
  The 0.3.0 table `KIND_CLASS` and `obj_iri` are untouched, so 0.3.0 IRIs are unchanged.
  The extension was done in steps, each measured on all four corpora:

  | Step | Change | GitOps | Rahman | KubeObjects | Stack |
  |---|---|---:|---:|---:|---:|
  | start | 17 kinds | 38.32% | 69.08% | 80.67% | 84.07% |
  | S1 | `CustomResourceDefinition` | 47.67% | 69.08% | 82.32% | 87.04% |
  | S1b | reject native kind names from foreign API groups | 47.56% | 69.04% | 82.27% | 87.04% |
  | S3 | eight Flux / Argo CD kinds, `SourceReference` | 57.96% | 70.45% | 82.59% | 87.04% |
  | S2 | open `CustomResource` category | 83.02% | 84.76% | 94.67% | 87.04% |

- **Consequences.** S1b lowered coverage slightly on purpose: an object that shares only
  its name with a native kind no longer gets that kind's security rules.

### ADR-12. An open category for custom resources, limited to third-party API groups

- **Date:** 2026-11-12. **Status:** Accepted; the kind it used was superseded by ADR-22.
- **Decision.** `kcro:CustomResource` is a gUFO category. Only objects from third-party
  API groups enter it. Native kinds outside the 17 (Namespace, PersistentVolumeClaim, ...)
  and client-side files (kustomize build files, Talos config) stay untyped.
- **Consequences.** That is why GitOps stops at 83% and not 100%. Custom resources are
  typed and linked, but no security aspect is derived from them yet (Open).

### ADR-13. GitOps delivery kinds sit under `CustomResource` only

- **Date:** 2026-11-12. **Status:** Open.
- **Context.** Placing `HelmRelease`, `GitRepository`, `ArgoApplication` and the others
  also under one of the five functional groupings was considered.
- **Decision.** They are subclasses of `kcro:CustomResource` only. No grouping fits a
  source object such as `GitRepository`, and the groupings are disjoint.
- **Consequences.** Left as an open modelling decision.

### ADR-14. New relators are created only when their target is found

- **Date:** 2026-11-12. **Status:** Accepted.
- **Context.** A relator must mediate at least two entities. The 0.3.0 relators could be
  left with one when the target manifest was missing.
- **Decision.** The relators added in 0.5.0 (`SourceReference`, and `SchemaConformance`
  until ADR-23) are created only when the target exists. They are reported apart from the
  original relators, as the share of references that find a target.
- **Consequences.** They are never under-mediated. For the original relators a missing
  target has been recorded explicitly since 0.5.2 (ADR-25).

### ADR-15. Domain of the descriptive data properties is `gufo:Endurant`

- **Date:** 2026-11-12. **Status:** Accepted.
- **Context.** With domain `kcro:KubernetesObject`, the Rahman graph was inconsistent:
  RBAC bindings are relators (aspects in gUFO), and gUFO makes aspects and objects
  disjoint. Earlier "consistent" results had been obtained while `kcro:namespace` was not
  declared, so they had not tested this.
- **Decision.** `kcro:namespace`, `apiGroup`, `apiVersion` and `resourceKind` have domain
  `gufo:Endurant`.
- **Consequences.** These properties must not be put on classes (types are not
  endurants). The first 0.5.2 run did exactly that and every graph became inconsistent
  (ADR-22).

### ADR-16. Check consistency by parts when the whole graph does not finish

- **Date:** 2026-11-12. **Status:** Accepted.
- **Context.** HermiT does not finish on KubeObjects as one graph (45 minutes, 24 GB
  heap), nor on the Stack.
- **Decision.** `src/consistency_by_parts.py` splits a graph into parts of whole
  repositories. Every part must be consistent. KubeObjects uses 50 parts, the Stack 175.
  Rahman and GitOps are checked whole.
- **Consequences.** This is weaker than a check of the whole graph, and the paper says so.
  It is enough to catch modelling errors, which show up in every part (as in ADR-15
  and ADR-22).

### ADR-17. Fixes after the co-author review, then a full rebuild

- **Date:** 2026-12-07 to 2026-12-08. **Status:** Accepted.
- **Decisions.**
  1. **CronJob pod template.** CronJobs keep it at `spec.jobTemplate.spec.template`, not
     `spec.template`, so their containers were missed. Found by the cross-check (ADR-06).
     It also affects 0.3.0, which stays as released.
  2. **KubeObjects repository identity.** `repo_full_name` holds the name without the
     owner: 3,006 names for 3,576 repositories (201 are called `helm-charts`). A short
     hash is now added to a name that is shared; unique names keep their identifiers.
     The graph grew to 995,725 triples.
  3. **File and commit provenance** (ADR-08).
  4. **A kind for every custom resource.** In gUFO every instance of a category must
     instantiate a kind, so `UnmodelledCustomResource` was added. Superseded by ADR-22.
- **Consequences.** Everything was rebuilt with `src/rebuild_v050.sh` and released as
  0.5.0 (87 classes).

---

## Part D. Publication and FAIR (2026-12-08 to 2026-12-14)

### ADR-18. One persistent IRI, versioned IRIs, a DOI per release

- **Date:** 2026-12-08 to 2026-12-10. **Status:** Accepted.
- **Decisions.**
  - The ontology IRI is `https://w3id.org/kcro`. Each release has a version IRI
    (`/0.5.0`, `/0.5.1`, `/0.5.2`). With content negotiation, w3id sends a browser to
    the HTML documentation and a client to Turtle, RDF/XML, JSON-LD or N-Triples. All
    are served from `docs/` on GitHub Pages.
  - Every release is a GitHub release archived on Zenodo with its own DOI. The concept
    DOI 10.5281/zenodo.24981011 always resolves to the latest one.
  - The documentation is generated with WIDOCO (`src/make_docs.py`). Each release's
    documentation is frozen in `docs/<version>/`.
  - Licences: CC BY 4.0 for the ontology and graphs, MIT for the code.
- **Consequences.** The FOOPS! assessment rose from 81% (0.5.0) to 92% (0.5.1, ADR-20).

### ADR-19. Measure relator precision on a judged random sample

- **Date:** 2026-12-09 to 2026-12-14. **Status:** Accepted.
- **Context.** Coverage says how many objects are typed, not whether the links between
  them are right.
- **Decision.** A random sample of relators was drawn from each of three corpora by
  `src/sample_relators.py`: Rahman 21, GitOps 30, KubeObjects 40. Each was checked
  against the source manifests, with every file the objects are declared in listed on
  the sheet. All 91 are correct. With the Wilson 95% interval, the lower bounds are
  84.5%, 88.6% and 91.2% (95.9% for all 91 together).
- **Rule.** The sampler is never rerun: that would draw new samples and overwrite the
  verdicts. After a model change, `src/check_precision_v052.py` checks that every judged
  link is still in the new graph (it found 91 of 91 in 0.5.2).

### ADR-20. Release 0.5.1: metadata only

- **Date:** 2026-12-14. **Status:** Accepted.
- **Context.** FOOPS! asked for metadata the header lacked.
- **Decision.** Add `dcterms:created` (2026-05, when work on the thesis started),
  `dcterms:bibliographicCitation`, `bibo:status`, `foaf:logo`, `dcterms:source` (the
  KubeObjects paper and repository) and `owl:priorVersion`. Correct the description
  ("18 reference types", not 20). Register the prefix `kcro` on prefix.cc and submit the
  ontology to LOV.
- **Consequences.** FOOPS! 92%. The only failing checks are the two that look KCRO up in
  LOV, which pass once LOV accepts it. Classes, axioms and graphs are unchanged.

### ADR-21. Term IRIs are never removed; replaced terms are deprecated

- **Date:** 2026-12-15. **Status:** Accepted.
- **Context.** The paper promises that term IRIs stay stable. 0.5.2 replaces two classes.
- **Decision.** Replaced classes stay in the ontology with `owl:deprecated true` and a
  comment naming what replaces them. Nothing is deleted.

---

## Part E. Release 0.5.2: the ontological review (2026-12-14 to 2026-12-15)

A review of 0.5.0 against UFO raised four groups of points. They were fixed in the model
and the pipeline, not explained away in text, and every graph and result was rebuilt
(`src/rebuild_v052.sh`).

### ADR-22. A generated kind for every custom-resource type

- **Status:** Accepted; supersedes the kind of ADR-17 item 4.
- **Context.** `UnmodelledCustomResource` was one kind for hundreds of unrelated types (416
  on GitOps). A kind gives its instances one identity principle, and a cert-manager
  `Certificate` and a Crossplane `Composition` do not share one.
- **Decision.** The mapper generates one kind per (API group, kind), as a subclass of
  `kcro:CustomResource`, at `https://w3id.org/kcro/type/<group>/<kind>`, for example
  `.../type/cert-manager.io/Certificate`. Parts are percent-encoded, because one Stack
  manifest has the kind `${KIND}`.
- **What went wrong first.** The generated kinds first carried `kcro:apiGroup` and
  `kcro:resourceKind`. Their domain is `gufo:Endurant` (ADR-15), so each type was inferred
  to be an endurant, and every graph became inconsistent. The kinds now carry only a
  label.
- **Consequences.** Coverage is unchanged. Generated kinds: KubeObjects 564, GitOps 416,
  Rahman 72, Stack 6.

### ADR-23. A CRD defines a type; `SchemaConformance` becomes instantiation

- **Status:** Accepted; supersedes the `SchemaConformance` relator of ADR-14.
- **Context.** A custom resource "conforming" to its CRD is not a dependency between two
  objects: the resource is an instance of the type the CRD declares.
- **Decision.** New property `kcro:definesType` from a CRD to the kind it defines (gUFO
  higher-order typing). The custom resource is an instance of that kind. CQ13 ("custom
  resources whose CRD is in the same repository") now joins on these two facts.
- **Consequences.** CQ13's answers are unchanged (KubeObjects 132, GitOps 1,039, Rahman 0,
  Stack 0). The first SPARQL version took 117 ms on the Stack, above the 0.1 s the paper
  reports. Rewritten with `FILTER EXISTS`, it takes 8.9 ms on GitOps; the slowest
  query on the Stack is now CQ9 at 86.8 ms. Seven judged precision items are now
  instantiation links.

### ADR-24. Threat agents are played through roles

- **Status:** Accepted.
- **Context.** `ThreatAgent` was a role mixin with no role under it, and the example
  attacker was typed directly as a Pod and a ThreatAgent. A role mixin must be specialised
  by roles of specific kinds.
- **Decision.** Two roles: `CompromisedContainer` (of the kind `Container`) and
  `ExternalAttacker` (of a new kind `Person`). The axiom
  `ThreatAgent ⊑ ∃hasSecurityAspect.ThreatCapability` states what makes something a
  threat agent. The example individual is a compromised container.
- **Consequences.** 88 classes in use (62 kinds, 14 categories, 6 phases, 2 event types,
  1 role mixin, 2 roles, 1 subkind), plus 2 deprecated. Consistent with gUFO.

### ADR-25. Relators are justified, and missing targets are recorded

- **Status:** Accepted.
- **Context.** The review asked what makes each link a relator rather than a plain
  relation, and called relators with a missing target "unresolved relators", which UFO
  does not allow.
- **Decisions.**
  - Every relator's definition states what creates it and what it depends on, for
    example `ServiceRouting` arises from EndpointSlice membership.
  - A reference whose target has no manifest is recorded as the data property
    `kcro:unresolvedReference "Kind/name"` on the object that makes it, not as a relator.
  - RBAC bindings stay relators, as a stated exception: a binding is itself a Kubernetes
    object, and its targets (such as `cluster-admin`) exist in every cluster even when no
    manifest declares them.
- **Consequences.** Unresolved references recorded: Stack 88,979, KubeObjects 2,093,
  GitOps 798, Rahman 71. Relator counts and resolution rates are unchanged.

### ADR-26. The documentation shows every class definition

- **Status:** Accepted.
- **Context.** Because classes are punned with their gUFO meta-type (ADR-02), WIDOCO took
  them for individuals and dropped their descriptions.
- **Decision.** `src/make_docs.py` renders the HTML from a copy in which the meta-type
  is moved into the description ("gUFO meta-type: Kind."). The published serialisations
  stay exact copies of the ontology.
- **Consequences.** 111 class definitions are shown.

### ADR-27. `runAsNonRoot` and `runAsUser` are evaluated per container

- **Status:** Accepted; corrects ADR-04's implementation.
- **Context.** The mapper read these settings from the pod's securityContext only. A
  container's own setting overrides the pod's.
- **Decision.** The effective value is computed for each container. A pod-level finding is
  recorded only if at least one container is left with it.
- **Consequences.** This was a real error. On KubeObjects, 1,952 of the 12,948
  `AbsentRunAsNonRoot` findings of 0.5.0 (15%) were wrong, because every container set the
  value itself (now 10,996). `RunAsNonRootDisabled` rose (18 to 69), because a container
  that sets `runAsNonRoot: false` is now seen. No competency question uses these classes.

### ADR-28. A release is rebuilt in full and compared with the previous one

- **Date:** practised since 2026-12-08, written down 2026-12-15. **Status:** Accepted.
- **Decision.** A model change means rerunning everything (graphs, coverage, relators,
  14 CQs in both implementations, the cross-check, consistency including the long
  by-parts runs, precision presence, FOOPS!). Each result is then compared with the
  previous release before tagging. A difference must be explained or fixed.
- **Correction (2026-12-15).** Until this date the Stack SPARQL answers were never compared:
  the indexed implementation had not been run on the Stack graph, and the comparison step
  reports a mismatch only when there is something to compare with, so the empty mismatch
  list meant no comparison. The indexed answers were then computed (`cqs-stack-v052.json`)
  and all 14 are equal; `src/rebuild_v052.sh` now runs both. Lesson: a check must fail
  when its input is missing, not pass.
- **0.5.2 outcome.** Coverage, relator counts, resolution and all 14 CQ answers are
  identical to 0.5.0. Every graph is consistent (Rahman and GitOps whole, KubeObjects in
  50 parts, the Stack in 175). KubeObjects as one graph still gives no result after
  2,700 s. Graph sizes: KubeObjects 998,286, the Stack 4,841,868, GitOps 115,611, Rahman
  31,004 triples. FOOPS! 92%.

### ADR-29. Report resolution per reference, not only per relator

- **Date:** 2026-12-15. **Status:** Accepted.
- **Context.** A review of the 0.5.2 paper draft pointed out that the relator table
  (96.5% to 99.1% resolved) only counts references that became relators. Apart from
  bindings, a reference whose target is missing never becomes one, so it never entered
  the denominator.
- **Decision.** `src/reference_resolution.py` adds back the misses recorded as
  `kcro:unresolvedReference` (ADR-25), leaving out Flux sources, which are reported
  separately. Per reference: KubeObjects 96.9%, Rahman 95.8%, GitOps 90.3%, Stack 72.4%
  (`results/reference-resolution-v052.json`). The Stack is low because it holds single
  files, not whole repositories. Both rates are reported.
- **Second review (same day).** `ImageReference` and `WorkloadManagement` never need a
  second manifest (an image is created from its name, a pod template from its workload),
  so they always resolve and dominate the denominator on GitOps and Stack. Without them
  (`lookup_rate`): KubeObjects 94.4%, Rahman 90.6%, GitOps 79.5%, Stack 31.7%. The paper
  reports all three rates with the formula and drops the resolution figure from the
  abstract. None of them is a count per source reference.
- **Consequences.** Label selectors that match nothing are not recorded, so the rate per
  reference is still an upper bound. Recording them would change the graphs and is left
  for the next release. The same review led to stating that relators such as
  `ServiceRouting` are derived from the manifests and describe declared, not observed,
  relationships, and that CQ9 lists candidates rather than a lower bound.

### ADR-30. Make the graphs easy to query for AI assistants, without claiming more

- **Date:** 2026-12-15. **Status:** Accepted.
- **Context.** Assistants built on language models are increasingly used to ask questions
  of security data. KCRO's graphs are a checkable source of facts for them, but only if
  an assistant can write correct queries, and nothing measured that.
- **Decision.** Two additions, no change to the ontology or graphs: `AGENTS.md`, a short
  guide to the query patterns and their pitfalls, with examples that run on the stored
  graphs; and `benchmark/`, the 14 competency questions as a text-to-SPARQL test set
  with gold queries and answers. `src/make_cq_benchmark.py` checks every gold query
  against the published answers, so the test set cannot drift from the paper. CQ4
  returns findings, not containers: a container declared in several files can carry a
  tag finding from each declaration, and the published answer counts findings.
- **Rejected.** Presenting KCRO as an "AI-first" resource. That would be a claim without
  an evaluation. Whether grounding in KCRO improves an assistant's answers is a
  question for a later experiment that uses this test set.

### ADR-31. Test against independent evidence, and fix what it finds

- **Date:** 2026-12-17. **Status:** Accepted.
- **Context.** Both reviews of the paper draft noted that every check so far (a second
  implementation, SPARQL against Python, the judged relators) shared KCRO's own reading of
  Kubernetes, and asked for evidence KCRO did not produce.
- **Decision.** Two experiments (`experiments/`). (1) Bad Pods: 128 public manifests whose
  authors document which of privileged, hostPID, hostNetwork, hostIPC and hostPath each sets,
  mapped one per repository and compared with KCRO's findings; Kubernetes Goat as a smaller
  second set. (2) Online Boutique deployed to a local kind cluster: KCRO's `ServiceRouting`
  links compared with the cluster's EndpointSlices, mapping either the deployed file or the
  whole repository. The deliberately vulnerable apps are only read, never run.
- **What it found.** Release 0.5.2 missed every hostPath volume (no rule) and every
  ReplicationController (kind not modelled); otherwise it matched the labels exactly, and its
  two extra findings were a mislabelled file in Bad Pods. Routing: 12 of 12 links equal on the
  deployed file; the whole repository adds 2 links from optional components (the
  repository-as-a-whole assumption, measured); a LoadBalancer Service KCRO marks as exposed got
  no external address.
- **Fix (release 0.5.3).** `kcro:HostPathVolume` (a finding on the pod, grounded in the Pod
  Security Standards' baseline profile) and `kcro:ReplicationController` (a workload kind of
  the core group). Both were frequent enough to matter: 5.2% of pod specs on KubeObjects and 8.0% on
  the Stack mount a hostPath volume, and the Stack has 2,979 ReplicationControllers. With them,
  KCRO reports all 192 documented Bad Pods settings and no other.
- **Consequences.** A full rebuild; GitOps is unchanged except for 22 hostPath findings, the
  Stack changes most (coverage 87.0 → 88.1%, seven CQ answers). For hostPath and
  ReplicationController the check is no longer independent, since it motivated the fix.
  `src/rebuild_v053.sh` runs independent steps in parallel (about an hour instead of 2.5);
  reasoner and SPARQL timings are taken from runs repeated alone.

### ADR-32. Every published number is checked against a file, and timings come from an idle machine

- **Date:** 2026-12-17. **Status:** Accepted.
- **Context.** Before submission, every number in the paper was checked against the result
  files and, where needed, the corpora. Four problems surfaced that no earlier check had
  caught: (1) the share of the twenty most frequent kinds was 93.1% in the text but 91.8% in
  the data (`results/security_analysis.json`), probably carried over from an older draft;
  (2) a coverage value had been rounded twice (1,900 / 2,697 = 70.449% was logged as 70.45%
  and printed as 70.5%, correct is 70.4%); (3) the published "ontology alone" consistency
  file had been produced before the 0.5.2 header was final; (4) the Stack SPARQL answers had
  never been compared with the indexed implementation (ADR-28).
- **Decision.**
  - Every number in the paper is checked by a script against the result files, and every rate
    is computed from raw counts, never from a value already rounded in a file (the check itself
    first failed on 72.948% stored as 0.7295). For 0.5.3: 67 checks, all passing; the script is `src/check_paper_numbers.py` (75 checks after ADR-35).
  - A comparison step must fail when it has nothing to compare (`sparql_cqs.py` now records
    whether a comparison was made).
  - The rebuild may run steps in parallel (`src/rebuild_v053.sh`), but every reported time
    comes from a run alone on an otherwise idle machine: the SPARQL timings run last and alone;
    the reasoner checks of the ontology, Rahman, GitOps and the KubeObjects parts, and the
    Stack parts, were repeated alone after the rebuild. Parallel contention had slowed some
    reasoning by up to 50% (GitOps 123 s in parallel against 82 s alone). Run-to-run variation is of
    a similar size for long runs (Stack parts: 2,283 s in parallel, 2,500 s alone), so reasoning times
    are indicative to about 10%.
- **Consequences.** The two text errors were corrected in the paper before submission. The
  check script and the timing rule are part of the release procedure.
- **Open.** The Zenodo archive of release 0.5.3 stayed at "Received" for hours on the day of
  release; the paper can cite the concept DOI (10.5281/zenodo.24981011), which resolves to the
  latest version, together with the version IRI.

### ADR-33. Corrections after a third review; the concept DOI (2026-12-17)

- **Context.** A third review checked the paper's claims against the repository. Its
  checks were reproduced: an object declared in several files carries every path, so
  23.6% of the findings on Rahman (419 of 1,774) and 33.4% on GitOps (1,006 of 3,008) have
  more than one candidate file; the ontology has 21 existential restrictions on
  `gufo:inheresIn`, not 20; the API group enters the IRI for CRDs and every custom resource
  (the eight Flux and Argo CD kinds and the generated kinds), not for native kinds such as
  ReplicationController (corrected after a fourth review: an earlier version of this ADR said
  "only for CRDs and the eight Flux and Argo CD kinds"); no competency question uses the risk
  layer; and CQ7 is a one-bearer question that also counts ExternalName Services.
- **Decision.** The paper states these facts as measured. CQ7 is labelled by the three
  Service types it counts and listed with the one-bearer questions; Table 4 names its
  columns by what they include ("With M", "Non-local"); undefined rates are shown as
  dashes; the Bad Pods result separates the 192 documented settings from the two further
  findings on the mislabelled file; the precision paragraph says who judged the samples and
  that three GitOps links join examples not meant to be deployed together. The paper cites
  the concept DOI (10.5281/zenodo.24981011), since the 0.5.3 deposit was still being
  processed; `CITATION.cff` does the same. The test set in `benchmark/` is CC BY 4.0, as
  its JSON states, and `LICENSE.md` now says so. `src/rebuild_v053.sh` exits with 1 when a
  step fails, other than the expected timeout of the reasoner on the whole KubeObjects graph.
- **Consequences.** No number in the graphs or result files changed.

### ADR-34. A VoID and DCAT description of the graphs; a comparison with two scanners (2026-12-17)

- **Context.** The paper listed a DCAT description of the graphs as missing, and the third
  review, like the earlier ones, noted that KCRO had not been compared with the
  configuration scanners practitioners use.
- **Decision.** `src/make_void.py` writes `ontology/kcro-void.ttl`: a `dcat:Catalog` of the
  four 0.5.3 graphs, each a `dcat:Dataset` and `void:Dataset` with its source corpus,
  licence, conformance to the version IRI, and statistics computed from the graph (triples,
  entities, classes, properties, and the instances of each KCRO class). Graphs in the
  repository have a download URL; the two large ones point to the rebuild script. The
  identifiers are fragments of the file on GitHub, because `w3id.org/kcro/graphs` is not
  redirected. `experiments/exp3_scanners.py` runs Checkov 3.4.15 and KubeLinter 0.8.3 on
  the 128 Bad Pods manifests and compares their checks for the five documented attributes
  with KCRO: KCRO and KubeLinter report all 192 documented settings, Checkov 160 (it has
  no hostPath rule), and all three report the same two settings on the mislabelled file.
- **Consequences.** On single-file settings KCRO matches the scanners; the comparison says
  nothing about the other checks of the tools or about real-world corpora, which remain
  future work. A public SPARQL endpoint is still missing.

### ADR-35. Claims narrowed after a fourth review; failure handling of the rebuild (2026-12-17)

- **Context.** A fourth review re-ran the competency questions on both distributed graphs,
  recounted the catalogue and the 640 scanner cases, and found every number correct. It
  found claims stated more broadly than the graphs support, which were checked here:
  workload pod templates carry no direct `prov:wasDerivedFrom` (411 on Rahman, 707 on
  GitOps) and are reached through their workload; containers carry the repository but no
  namespace; 15.9% of the Rahman findings (282) have several candidate commits as well as
  several paths; the GitOps subgroups resolve 96.58% and 96.40% of their relators, similar
  but not identical; the timed CQ9 counts container--pod pairs while the listing returns
  containers (equal, since each container is part of one pod); and the generated type IRIs
  (`https://w3id.org/kcro/type/...`) do not resolve.
- **Decision.** The paper narrows R1 and the provenance text to findings and the resources
  that declare them, with candidate files and commits; reports the Bad Pods comparison as
  a retest on the files that prompted the 0.5.3 additions and as agreement on test files,
  not a ranking of scanners; restores the whole-repository result of Online Boutique (14
  links, the same 12 observed); and shows the generated type IRI as text, not a link. In
  the repository, the rebuild script accepts the whole-KubeObjects reasoner run only when
  the current run recorded a timeout (exit codes 1 and 127 were masked before), runs each
  cross-check after its own competency-question job instead of waiting for a file that may
  be left from an earlier run, and deletes those outputs first. The catalogue pins each
  download link to the commit that last changed the graph and records SHA-256 checksums,
  including those of the two rebuilt graphs. The benchmark JSON states CQ7 by the three
  Service types. The paper's number check is `src/check_paper_numbers.py`.
- **Consequences.** No number changed. Open: the graph files import the unversioned
  ontology IRI; the generated type IRIs do not resolve; a public 0.5.3 Zenodo deposit.

---

## Part F. Open questions and known gaps

| Topic | State |
|---|---|
| GitOps delivery kinds outside the functional groupings | Open (ADR-13) |
| Security aspects derived from custom resources | None yet (ADR-12) |
| Consistency of KubeObjects and the Stack as single graphs | Only by parts (ADR-16) |
| Alignment axioms to UCO, STIX, CWE | Attachment points only (`ThreatIntelDescriptor`, `describedBy`); no axioms |
| Public SPARQL endpoint | Not provided (VoID/DCAT description added, ADR-34) |
| Resolvable IRIs for generated kinds; versioned ontology import in the graph files | Not yet (ADR-35) |
| LOV listing | Submitted 2026-12-14, awaiting review; FOOPS! rises when listed |
| GitOps selection | Topic-based only; code search would test the Flux/Argo rule (ADR-09) |
| Archived copy of the corpora | Needs a redaction decision (ADR-10) |
| Selectors that match nothing | Not recorded; would complete the rate of ADR-29 |
| Pod templates vs running Pods; one individual per manifest occurrence | Not separated; the graph describes declared configuration |
| Omission rules and RBAC findings against labelled data | Not yet tested independently (ADR-31 covers four pod settings, hostPath and one RBAC case) |
| Comparison with scanners on real-world corpora | Only on Bad Pods (ADR-34) |
| Visualizer | Checked over HTTP only; layout file predates 0.5.x (ADR-07) |
| CQ9 | Candidates declared in the configuration, not a bound on a deployed system; KubeObjects deduplicated within, not across, repositories |
