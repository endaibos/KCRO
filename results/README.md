# Results

Start with [`portability-table-v053.md`](portability-table-v053.md) and [`portability-table-v052.md`](portability-table-v052.md), which list what releases 0.5.3 and 0.5.2 changed, and [`portability-table-v050.md`](portability-table-v050.md). It is the summary
of the 0.5.0 evaluation: coverage, relators, graph sizes, consistency and competency
questions on the four corpora. Every figure in it comes from one of the files below.

## Evaluation of 0.5.0

| File | Produced by | Content |
|---|---|---|
| `portability-<corpus>-v05x.json` | `src/portability_report.py` | Objects, coverage, relators (original and new, per class), custom resources and their CRDs, Flux source references. |
| `cqs-<corpus>-v05x.json` | `src/cq_runner.py --cqs --out` | Answers to the 14 competency questions. On Stack run for 0.5.2 and 0.5.3 (`cqs-stack-v05x.json`, about 7 GB of memory), so the SPARQL answers on all four graphs are compared with them; for 0.5.0 the Stack answers are in `sparql-stack-v050.json` without a comparison. |
| `cqs-kubeobjects-v030.json` | `src/cq_runner.py --cqs --out` | The same questions on the released 0.3.0 graph, for comparison. |
| `consistency-<corpus>-v05x.json` | `src/consistency_check.py` | HermiT verdict, reasoning time and unsatisfiable classes for the ontology with one graph. |
| `consistency-tbox-only.json` | `src/consistency_check.py` | The same check for the ontology alone. |
| `consistency-<corpus>-v05x-by-parts.json` | `src/consistency_by_parts.py` | KubeObjects (50 parts) and Stack (175 parts) checked in groups of whole repositories. |
| `consistency-kubeobjects-v05x.json` | `src/consistency_check.py` | KubeObjects as a single graph: no result after 2,700 s. |
| `sparql-<corpus>-v05x.json` | `src/sparql_cqs.py` | The 14 questions as SPARQL on Oxigraph: answers, load time and query times, and a comparison with `cqs-<corpus>-v05x.json`. |
| `crosscheck-<corpus>-v05x.json` | `src/crosscheck_cqs.py` | CQ1 to CQ8 recomputed from the raw manifests without the mapper, next to the graph's answers. |
| `precision/relators-<corpus>.md`, `.json` | `src/sample_relators.py` | Random samples of relators, each with the two manifests it links, for judging by hand. Verdicts are filled in on the `.md` sheets. |
| `precision/README.md` | sheets above | Precision per corpus with 95% Wilson lower bounds: 91 of 91 correct. |
| `reference-resolution-v05x.json` | `src/reference_resolution.py --version v05x` | Resolution per reference: relators plus the references recorded as `kcro:unresolvedReference` and `lookup_rate`, the same without ImageReference and WorkloadManagement, which never need a second manifest. For 0.5.3: 96.9%, 95.9%, 90.3% and 72.9% per reference, and 94.4%, 90.7%, 79.5% and 32.4% for lookups (KubeObjects, Rahman, GitOps, Stack; computed from the raw counts). |
| `foops-v050.json` | FOOPS! (foops.linkeddata.es), run on `https://w3id.org/kcro` on 2026-12-09 | FAIR assessment of the published ontology: overall score 0.8125 and every check. |
| `foops-v051.json` | FOOPS! (foops.linkeddata.es), run on `https://w3id.org/kcro` on 2026-12-14 | FOOPS! assessment of release 0.5.1: 91.7%. Only the two public-registry checks fail (LOV submission under review). |
| `foops-v052.json` | FOOPS! (foops.linkeddata.es), run on `https://w3id.org/kcro` on 2026-12-15 | FOOPS! assessment of release 0.5.2: 91.7%. Only the two public-registry checks fail (LOV submission under review). |
| `foops-v053.json` | FOOPS! (foops.linkeddata.es), run on `https://w3id.org/kcro` on 2026-12-17 | FOOPS! assessment of release 0.5.3: 91.7%. Only the two public-registry checks fail (LOV submission under review). |
| `rebuild-v05x-status.txt` | `src/rebuild_v050.sh`, `src/rebuild_v052.sh`, `src/rebuild_v053.sh` | One line per step of the last full rebuild, with its outcome and duration. |
| `census-stack-v05x.json` | `src/build_abox_partitioned.py` | Individuals per class in the Stack graph. |

`<corpus>` is one of `kubeobjects`, `rahman`, `stack`, `gitops`. The GitOps corpus
also has two subsets: `gitops-crd` (repositories that contain Flux or Argo CD
resources) and `gitops-topic-only` (the other repositories).

## Analysis of 0.3.0

| File | Produced by | Content |
|---|---|---|
| `security_analysis.json` | `src/survey.py --security` | Security-field survey of the KubeObjects corpus. |
| `srq3_report.md` | `src/srq3.py` | Coverage, graph size and competency questions for 0.3.0. |
| `verify-kubeobjects.txt` | `src/instantiate_kcro.py --verify` | Class counts of a rebuild restricted to the 0.3.0 scope, which gives the published 537,947 triples. |

## Support files

| File | Content |
|---|---|
| `gufo.ttl` | Local copy of gUFO, so the consistency checks run offline. |
| `layout_positions.json`, `full_positions.bin`, `full_positions_2d.bin` | Node positions for the graph explorer (`src/compute_layout.py`), computed for the 0.3.0 graph. |

## `earlier-runs/`

Outputs from before the final 0.5.0 run. They are kept for the record and are not
used by the summary table.

- Files without a suffix were measured with the 17 kinds of 0.3.0, before the
  extension. `portability-table.md` and `consistency-table.md` summarise them.
- Files ending in `-s1`, `-s2`, `-s3` were measured after single steps of the
  extension: step 1 adds `CustomResourceDefinition`, step 3 adds the Flux and Argo CD
  kinds, step 2 adds the open `CustomResource` category. The steps were run in the
  order 1, 3, 2.

The matching graphs are in `ontology/earlier-runs/`.

File names ending in `-v053` are the results of release 0.5.3 (rebuilt with `src/rebuild_v053.sh`; `precision/check-v053.json` confirms that all 91 judged relators are in its graphs); `-v052` files are the results of release 0.5.2 (rebuilt with `src/rebuild_v052.sh`); `-v050` files are kept as the record of release 0.5.0, which the 0.5.2 results reproduce except for graph sizes and run-as-root findings (`portability-table-v052.md`). `precision/check-v052.json` (`src/check_precision_v052.py`) confirms that every judged relator is in the 0.5.2 graphs.
