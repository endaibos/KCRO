# KCRO — Kubernetes Cybersecurity Research Ontology

**A FAIR semantic layer for Kubernetes configuration security: an OWL 2 DL
ontology (KCRO), a deterministic mapping pipeline, and knowledge graphs built from
the [KubeObjects][kubeobjects] corpus and three further corpora.**

The data side of Kubernetes-security research is solved by **KubeObjects**
[Grella et al., 2026][kubeobjects-paper] — a large, deduplicated corpus of
real-world Kubernetes manifests enriched with repository metadata. What did not
yet exist is the **semantic layer** that should sit on top of it: a formal
vocabulary for the security findings, and a queryable knowledge graph that turns
the corpus into machine-reasonable facts. **This repository is that layer.**

> KCRO builds *on top of* KubeObjects and does not modify it. The repository includes an
> unmodified copy of the KubeObjects corpus (`data/k8s_dataset/`, SHA-256
> `f5e07c68f5fa0d4663463b7c2172431b139a5619aec73969a2c1fc2663e376e0`), identical to the
> one in [TheGrella/KubeObjects](https://github.com/TheGrella/KubeObjects), so that every
> graph can be rebuilt. The manifests remain the authoritative data source (credit and
> provenance below); KCRO adds the ontology, the mapping, and the graphs. The copy is
> stored with Git LFS, so archives that keep only LFS pointers (such as a Zenodo snapshot
> of a GitHub release) need the file from GitHub or from the KubeObjects repository.

## Versions

| Version | Where | What it is |
|---|---|---|
| 0.3.0 | tag [`v0.3.0`](https://github.com/endaibos/KCRO/releases/tag/v0.3.0) | The released ontology (72 classes) and the knowledge graph built from KubeObjects (537,947 triples), as evaluated in the thesis (TScIT 45). |
| 0.4.0 | branch `v0.4.0-provenance` | Experimental. Adds instance-level provenance (source repository, namespace) and the graph explorer. Superseded by 0.5.0, which contains it. |
| 0.5.0 | tag [`v0.5.0`](https://github.com/endaibos/KCRO/releases/tag/v0.5.0), DOI [10.5281/zenodo.24981012](https://doi.org/10.5281/zenodo.24981012) | Extends the ontology to Kubernetes custom resources (87 classes) and evaluates it on four corpora. |
| 0.5.1 | tag [`v0.5.1`](https://github.com/endaibos/KCRO/releases/tag/v0.5.1), DOI [10.5281/zenodo.25207397](https://doi.org/10.5281/zenodo.25207397) | 0.5.0 with fuller ontology metadata (creation date, citation, status, source, logo) and a corrected description. Same classes, axioms and graphs. |
| 0.5.2 | tag [`v0.5.2`](https://github.com/endaibos/KCRO/releases/tag/v0.5.2), DOI [10.5281/zenodo.25214857](https://doi.org/10.5281/zenodo.25214857) | Revised modelling after an ontological review. All graphs and results rebuilt. |
| **0.5.3** | branch `main`, tag [`v0.5.3`](https://github.com/endaibos/KCRO/releases/tag/v0.5.3) | Adds ReplicationController and a hostPath finding after an independent check (below); two definitions corrected; validation experiments, test set and decision record. All graphs and results rebuilt. The current release. |

- Persistent ontology IRI: <https://w3id.org/kcro>. With content negotiation it returns the [documentation](https://endaibos.github.io/KCRO/) to a browser and Turtle, RDF/XML, JSON-LD or N-Triples to a client; `https://w3id.org/kcro/0.5.0`, `/0.5.1`, `/0.5.2` and `/0.5.3` return those releases.
- Code and artefacts: <https://github.com/endaibos/KCRO>
- Built on KubeObjects: <https://github.com/TheGrella/KubeObjects>
- Licence: CC BY 4.0 for the ontology and graphs, MIT for the code; see [`LICENSE.md`](LICENSE.md)

### What 0.5.0 adds

- `CustomResourceDefinition` and an open `CustomResource` category, so objects of
  third-party kinds are typed, not dropped.
- Eight Flux and Argo CD delivery kinds (`HelmRelease`, `GitRepository`,
  `ArgoApplication`, ...).
- Two relators: `SchemaConformance` (a custom resource and the CRD that declares its
  type) and `SourceReference` (a Flux delivery resource and the source it pulls from).
- Declarations for the provenance terms (`prov:wasDerivedFrom`, `kcro:Repository`,
  `kcro:namespace`).
- Classes are selected by the pair of API group and kind, because kind names are
  reused across projects.

The 72 classes of 0.3.0 and the IRIs of their individuals are unchanged. The 0.3.0
graph `ontology/kcro-abox.ttl` is kept as released.

### What 0.5.3 changes

- `ReplicationController`, the core-group predecessor of ReplicaSet, is a workload kind (2,979 objects in the Stack corpus).
- `HostPathVolume`: a pod that mounts a volume from the node's file system (forbidden by the Pod Security Standards' baseline profile).
  791 findings on KubeObjects, 7,926 on the Stack.
- Both were added after a check against independently labelled manifests (Bad Pods) found the gaps; with them, KCRO reports all 192
  documented settings of Bad Pods, plus two settings that one mislabelled file declares. KubeLinter reports the same, and
  Checkov the same except hostPath, for which it has no rule. A second experiment compares `ServiceRouting` with the
  EndpointSlices of a running cluster. See [`experiments/`](experiments/).
- The definitions of `ServiceRouting` (declared routing, derived from manifests) and `kcro:namespace` (cluster-scoped kinds) are corrected.
- 90 classes. GitOps results are unchanged; the other corpora change slightly, the Stack most
  ([`results/portability-table-v053.md`](results/portability-table-v053.md)).

### What 0.5.2 changes

- Every custom resource of a type KCRO does not model by hand instantiates a kind
  generated for its API group and kind, under the category `CustomResource`
  (e.g. `https://w3id.org/kcro/type/cert-manager.io/Certificate`), instead of one kind
  for all of them.
- A CRD `kcro:definesType` that kind (gUFO higher-order typing). The relator
  `SchemaConformance` is replaced by this instantiation.
- `ThreatAgent` is played through the roles `CompromisedContainer` (a `Container`) and
  `ExternalAttacker` (a new kind `Person`), conferred by bearing a `ThreatCapability`.
- A reference whose target has no manifest is recorded as `kcro:unresolvedReference` on
  the referring object.
- `runAsNonRoot` / `runAsUser` findings take each container's own setting into account
  (0.5.0 read the pod only; on KubeObjects 15% of its AbsentRunAsNonRoot findings were in error).
- Each relator's definition states what creates it and what it depends on, and the
  documentation now shows every class definition with its gUFO meta-type.

`UnmodelledCustomResource` and `SchemaConformance` are kept as deprecated classes. Coverage,
relators and competency-question answers are unchanged; see
[`results/portability-table-v052.md`](results/portability-table-v052.md).

### Results on four corpora

| Corpus | Objects | Coverage, 0.3.0 | Coverage, 0.5.3 | Original relators resolved | Graph, 0.5.3 (triples) |
|---|---:|---:|---:|---:|---:|
| KubeObjects | 75,340 | 80.7% | 94.7% | 99.1% | 1,000,846 |
| Rahman et al. | 2,697 | 69.1% | 84.9% | 98.7% | 31,162 |
| the-stack-yaml-k8s | 276,520 | 84.1% | 88.1% | 97.1% | 4,960,517 |
| GitOps repositories | 16,284 | 38.3% | 83.0% | 96.5% | 115,677 |

Coverage is the share of objects that KCRO assigns a class. The full figures, with
the gain of each step, the new relators and the consistency checks, are in
[`results/portability-table-v050.md`](results/portability-table-v050.md), and what 0.5.2 changed in
[`results/portability-table-v052.md`](results/portability-table-v052.md) and 0.5.3 in
[`results/portability-table-v053.md`](results/portability-table-v053.md). How each
corpus was obtained is in [`CHANGELOG-CORPORA.md`](CHANGELOG-CORPORA.md).

---

## Repository layout

| Path | Content |
|---|---|
| [`ontology/kcro.ttl`](ontology/kcro.ttl) | The ontology (OWL 2 DL, 90 classes plus 2 deprecated, grounded in [gUFO](http://purl.org/nemo/gufo)). |
| [`ontology/kcro-abox.ttl`](ontology/kcro-abox.ttl) | The released 0.3.0 knowledge graph (537,947 triples). |
| `ontology/kcro-abox-*-v053.ttl` | The 0.5.3 graphs of the Rahman and GitOps corpora (the 0.5.2 and 0.5.0 graphs, `*-v052.ttl` and `*-v050.ttl`, are kept). The KubeObjects and Stack graphs are too large for the repository and are rebuilt (see below). |
| [`src/`](src/) | The mapper and the evaluation scripts (table below). |
| [`results/`](results/) | Outputs of the evaluation. Start with [`results/README.md`](results/README.md). |
| [`data/k8s_dataset/`](data/k8s_dataset/) | The KubeObjects corpus (Arrow, stored with Git LFS). |
| [`rahman/`](rahman/), [`stack/`](stack/), [`gitops/`](gitops/) | One builder script per additional corpus, with its input lists and collection protocol. `gitops/STRATA.json` splits the GitOps repositories into the 30 with Flux or Argo CD resources and the 27 without. |
| [`web/`](web/), [`figures/`](figures/) | The graph explorer pages and the figures. |
| [`corpus/`](corpus/) | The KubeObjects scraper, kept from the upstream repository. |
| `*/earlier-runs/` | Outputs of the first round on the new corpora (0.3.0 vocabulary), kept for the record. |
| [`DECISIONS.md`](DECISIONS.md) | Why KCRO is built the way it is: every design decision from 0.3.0 to 0.5.3, with its context and consequences. |
| [`CHANGELOG-CORPORA.md`](CHANGELOG-CORPORA.md) | Dated work log of the corpora and releases, with the measurements behind each change. |
| [`MAPPER.md`](MAPPER.md) | How the mapper turns a manifest into triples. |
| [`AGENTS.md`](AGENTS.md) | A short guide to querying the graphs (prefixes, the five main patterns, example queries, pitfalls), written so that an AI assistant can query them correctly. |
| [`ontology/kcro-void.ttl`](ontology/kcro-void.ttl) | A DCAT catalogue of the 0.5.3 graphs with VoID statistics (triples, entities, instances per class), generated by `src/make_void.py`. |
| [`benchmark/`](benchmark/) | The 14 competency questions as a text-to-SPARQL test set: questions, gold queries and verified answers on the four graphs. |

| Script | Purpose |
|---|---|
| [`instantiate_kcro.py`](src/instantiate_kcro.py) | The mapper: corpus to knowledge graph. Documented in [MAPPER.md](MAPPER.md). |
| [`build_abox_partitioned.py`](src/build_abox_partitioned.py) | The same build, one repository group at a time, for corpora too large for memory. |
| [`smoke_corpus.py`](src/smoke_corpus.py) | Checks a corpus file before it is mapped. |
| [`portability_report.py`](src/portability_report.py) | Coverage and relator resolution per corpus. |
| [`cq_runner.py`](src/cq_runner.py) | Answers the 14 competency questions. |
| [`sparql_cqs.py`](src/sparql_cqs.py) | The 14 competency questions in SPARQL, run in Oxigraph and compared with `cq_runner.py`. |
| [`make_cq_benchmark.py`](src/make_cq_benchmark.py) | Builds `benchmark/` and checks every gold query against the published answers. |
| [`crosscheck_cqs.py`](src/crosscheck_cqs.py) | Recomputes CQ1 to CQ8 from the raw manifests, without the ontology. |
| [`check_paper_numbers.py`](src/check_paper_numbers.py) | Checks every number of the ESWC paper against the result files (takes the paper's LaTeX source). |
| [`make_void.py`](src/make_void.py) | Writes the DCAT/VoID catalogue of the graphs, with pinned download links and checksums. |
| [`reference_resolution.py`](src/reference_resolution.py) | Share of original references that find a target, counted per reference rather than per relator. |
| [`sample_relators.py`](src/sample_relators.py), [`check_precision_v053.py`](src/check_precision_v053.py) | Random relator samples for judging by hand (run once), and the check that every judged link is in the 0.5.3 graphs. |
| [`consistency_check.py`](src/consistency_check.py), [`consistency_by_parts.py`](src/consistency_by_parts.py) | HermiT consistency of the ontology with one graph, or with a large graph split by repository. |
| [`survey.py`](src/survey.py), [`srq3.py`](src/srq3.py), [`verify_counts.py`](src/verify_counts.py) | The 0.3.0 analysis: security-field survey, full report, and a check that the released graph still has its published counts. |
| [`kcro_server.py`](src/kcro_server.py), [`compute_layout.py`](src/compute_layout.py) | Local SPARQL server and layout for the graph explorer. |
| [`make_docs.py`](src/make_docs.py) | Builds the HTML documentation and serialisations in `docs/` with WIDOCO. |
| [`rebuild_v053.sh`](src/rebuild_v053.sh), [`rebuild_v052.sh`](src/rebuild_v052.sh), [`rebuild_v050.sh`](src/rebuild_v050.sh) | Rebuild every graph and result file of a release (0.5.3 runs independent steps in parallel, about an hour on 16 cores). |
| [`experiments/`](experiments/) | Three validation experiments: KCRO against independently labelled manifests, declared routing against a running cluster, and KCRO against two configuration scanners. |

---

## Reproduce

Requires Python 3 and [`requirements.txt`](requirements.txt). The consistency checks
also need a Java runtime. Run everything from the repository root.

Always pass `--out` to the mapper. Without it the mapper writes to
`ontology/kcro-abox.ttl` and replaces the released 0.3.0 graph.

```bash
# 1. Build the 0.5.3 graph of KubeObjects
python src/instantiate_kcro.py --arrow data/k8s_dataset \
    --out ontology/kcro-abox-kubeobjects-v053.ttl --verify

# 2. Coverage and relator resolution
python src/portability_report.py --corpus kubeobjects --arrow data/k8s_dataset \
    --abox ontology/kcro-abox-kubeobjects-v053.ttl \
    --out results/portability-kubeobjects-v053.json

# 3. The 14 competency questions
python src/cq_runner.py --cqs --abox ontology/kcro-abox-kubeobjects-v053.ttl \
    --out results/cqs-kubeobjects-v053.json

# 4. Consistency (HermiT): a graph that ships with the repository, then KubeObjects by parts
python src/consistency_check.py --abox ontology/kcro-abox-rahman-v053.ttl --corpus rahman-v053
python src/consistency_by_parts.py --arrow data/k8s_dataset --corpus kubeobjects-v053

# 5. Check that the released 0.3.0 graph is unchanged (reads only)
python src/verify_counts.py
```

The three additional corpora are not stored here. They contain third-party manifests
verbatim, and one of them includes a credential that its original author committed.
Each is rebuilt by the script in its folder; the commands are in
[section 8 of the changelog](CHANGELOG-CORPORA.md#8-reproduction). A rebuilt corpus is
then mapped with `--jsonl <corpus>/corpora/<corpus>.jsonl` in place of `--arrow`.
The GitOps corpus is pinned to commit SHAs recorded in
[`gitops/PROTOCOL.json`](gitops/PROTOCOL.json).

The mapper is deterministic: IRIs are derived from content, so a second run gives
the same graph.

**If `data/k8s_dataset/` holds only Git LFS pointers** (small text files starting with
`version https://git-lfs.github.com/spec/v1`, as in a source archive of a release), fetch
the real file with `git lfs install && git lfs pull` in a clone, or copy it from
[TheGrella/KubeObjects](https://github.com/TheGrella/KubeObjects). Check it against the
SHA-256 given at the top of this file.

**Reasoner configuration.** `consistency_check.py` runs HermiT through owlready2 with a
24 GB heap (`--java-memory`) and an optional timeout (`--timeout`). Because owlready2
reads neither Turtle nor `owl:imports` chains, the script merges the ontology, gUFO (cached
in `results/gufo.ttl`) and the graph into one N-Triples file, and removes from that
reasoning copy only what HermiT cannot read or would fetch over the network:
`owl:imports`, `rdfs:seeAlso`, and values typed `xsd:date` (ontology metadata, plus gUFO's
`hasBeginPointInXSDDate` range, which KCRO does not use). Every removed triple is listed in
the result file. `kcro.ttl` itself is not changed.

### Map your own manifests

The mapper reads JSON Lines: one manifest file per line. `content` (the YAML text, which
may hold several documents) is required; `repo_full_name` decides the scope of
reference resolution (references are never resolved across repositories); `path` and
`commit` become `kcro:sourcePath` and `kcro:sourceCommit`. A made-up example, saved as
`my-corpus.jsonl`:

```json
{"repo_full_name": "example/shop", "path": "deploy/web.yaml", "commit": "0123abc", "content": "apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: web\nspec:\n  selector:\n    matchLabels: {app: web}\n  template:\n    metadata:\n      labels: {app: web}\n    spec:\n      containers:\n      - name: web\n        image: nginx:latest\n        securityContext: {privileged: true}\n"}
{"repo_full_name": "example/shop", "path": "deploy/svc.yaml", "commit": "0123abc", "content": "apiVersion: v1\nkind: Service\nmetadata:\n  name: web\nspec:\n  type: NodePort\n  selector: {app: web}\n  ports:\n  - port: 80\n"}
```

```bash
python src/instantiate_kcro.py --jsonl my-corpus.jsonl --out my-graph.ttl
python src/portability_report.py --corpus mine --jsonl my-corpus.jsonl --abox my-graph.ttl --out my-report.json
```

The graph (58 triples) then holds, among others, a `PrivilegedContainer` and an
`ImageTagLatest` finding on the container, a `NodePortExposure` on the Service, and a
`ServiceRouting` relator between the Service and the pod template, so the CQ9 query in
[`benchmark/kcro-cq-benchmark.json`](benchmark/kcro-cq-benchmark.json) returns the
container. Files that do not parse as YAML (for example unrendered Helm templates) are
skipped and counted.

To browse a graph locally:

```bash
KCRO_ABOX=ontology/kcro-abox-gitops-v053.ttl python src/kcro_server.py   # http://localhost:8000
```

---

## Citation

If you use KCRO, please cite both the ontology/thesis **and** the underlying
corpus:

```bibtex
@misc{kcro2026,
  author       = {Dorneanu, Andrei},
  title        = {KCRO: Kubernetes Cybersecurity Research Ontology},
  year         = {2026},
  version      = {0.5.3},
  doi          = {10.5281/zenodo.24981011},
  howpublished = {\url{https://w3id.org/kcro}},
  note         = {Code: \url{https://github.com/endaibos/KCRO}. ORCID: 0009-0000-0969-772X}
}

@misc{kubeobjects2026,
  author       = {Grella and Aliforenko and Mariot},
  title        = {KubeObjects: A Dataset of Real-World Kubernetes Objects},
  year         = {2026},
  howpublished = {\url{https://github.com/TheGrella/KubeObjects}},
  note         = {MSR 2026. DOI: 10.1145/3793302.3793317}
}
```

> The KubeObjects `@misc` above is for repo convenience. In a paper, cite the
> published MSR proceedings entry (`@inproceedings`, DOI `10.1145/3793302.3793317`)
> rather than this GitHub-URL form.

- **Ontology IRI:** <https://w3id.org/kcro>
- **DOI:** [10.5281/zenodo.24981012](https://doi.org/10.5281/zenodo.24981012) (0.5.0), [10.5281/zenodo.25207397](https://doi.org/10.5281/zenodo.25207397) (0.5.1), [10.5281/zenodo.25214857](https://doi.org/10.5281/zenodo.25214857) (0.5.2); [10.5281/zenodo.24981011](https://doi.org/10.5281/zenodo.24981011) always resolves to the latest version
- **Author:** A. Dorneanu, University of Twente
- **Licence:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (ontology and graphs), MIT (code); see [`LICENSE.md`](LICENSE.md)

---

## AI use statement (release 0.3.0)

The scope, design decisions, ontology engineering, and literature grounding of
KCRO are the author's. Claude (Anthropic) was used as an assistant for: ontology
review and refactoring (the gUFO meta-typing, the existential bearer restrictions);
implementing and refactoring the mapping pipeline (the gUFO aspect/relator
emitters, two-pass reference resolution, deterministic IRI minting); formalising
and executing the competency-question
SPARQL queries and analysis tooling; and documentation. **All AI-assisted changes
were reviewed by the author.** OWL 2 DL consistency was verified by the author with
HermiT in Protégé, and the generated knowledge graph was validated against the
SRQ1 survey counts (`--verify` / `security_analysis.json`).

[kubeobjects]: https://github.com/TheGrella/KubeObjects
[kubeobjects-paper]: https://doi.org/10.1145/3793302.3793317
[kubeobjects-repo]: https://github.com/TheGrella/KubeObjects
