# KCRO 0.5.2: what changed in the results

Release 0.5.2 revises the modelling after an ontological review of 0.5.0 (see `CHANGELOG-CORPORA.md`, section 7c). Every graph and result file was rebuilt with `src/rebuild_v052.sh` (log: `rebuild-v052-status.txt`). Coverage, relator counts and resolution, the custom-resource and Flux-source measurements and all 14 competency-question answers are **identical** to 0.5.0, so [`portability-table-v050.md`](portability-table-v050.md) remains the full account of them. This file lists what changed.

## 1. Graph sizes and the new statistics

| Corpus | Triples, 0.5.0 | Triples, 0.5.2 | Generated kinds | Custom resources typed by them | Unresolved references recorded |
|---|---:|---:|---:|---:|---:|
| stack | 4,735,931 | 4,841,868 | 6 | 12 | 88,979 |
| kubeobjects | 995,725 | 998,286 | 564 | 9,100 | 2,093 |
| gitops | 114,487 | 115,611 | 416 | 3,252 | 798 |
| gitops, repositories with Flux / Argo resources | 63,465 | 65,442 | 284 | 1,790 | 670 |
| gitops, other repositories | 51,050 | 50,777 | 179 | 1,462 | 128 |
| rahman | 30,576 | 31,004 | 72 | 300 | 71 |

Coverage and relators: unchanged on every corpus (for example gitops 83.02%, 3,078 original relators, 108 unresolved, 96.5% resolved).

## 2. Consistency (HermiT, 24 GB heap, ontology with gUFO inlined)

| Input | Triples | Result | Reasoning time |
|---|---:|---|---:|
| ontology alone | 0 | consistent, no unsatisfiable class | 0.5 s |
| rahman | 31,004 | consistent | 11.4 s |
| gitops, other repositories | 50,777 | consistent | 18.6 s |
| gitops, repositories with Flux / Argo resources | 65,442 | consistent | 25.6 s |
| gitops | 115,611 | consistent | 72.1 s |
| kubeobjects, in 50 parts of whole repositories | 1,012,822 in total | all 50 parts consistent | 384.6 s in total |
| kubeobjects, as one graph | 998,286 | no result after 2,700 s | |
| stack, in 175 parts of whole repositories | 4,920,133 in total | all 175 parts consistent | 2330 s in total |

## 3. SPARQL (Oxigraph, in memory)

| Corpus | Load | Slowest query | All answers equal the indexed implementation |
|---|---:|---:|---|
| stack | 4.8 s | 77.1 ms (CQ2) | yes (compared since 2026-12-15, see below) |
| kubeobjects | 1.2 s | 16.3 ms (CQ11) | yes |
| gitops | 0.1 s | 8.9 ms (CQ13) | yes |
| rahman | 0.0 s | 0.5 ms (CQ9) | yes |

Timings are medians of three runs after one warm-up run, for the COUNT form of each query, on an Apple M3 Max (64 GB, macOS) with pyoxigraph 0.5.13. **Correction (2026-12-15).** The first version of this table said "yes" for stack, but the stack run had no indexed answers to compare with (`indexed` was null for every question), so "no mismatch" meant nothing was compared. `src/cq_runner.py` has now been run on the stack graph (`cqs-stack-v052.json`), and the SPARQL run repeated with `--compare`: all 14 answers are equal. The repeated run also replaced the timings (before: load 5.0 s, slowest 86.8 ms, CQ9).

CQ13 now joins a custom resource with the CRD that `kcro:definesType` its kind in the same repository (it used the SchemaConformance relator). Its answers are unchanged: kubeobjects 132, gitops 1,039, rahman 0, stack 0.

## 4. Precision samples

The judged samples in `precision/` were drawn from the 0.5.0 graphs and are not redrawn. `src/check_precision_v052.py` confirms that every judged link is in the 0.5.2 graph, between the same objects: rahman 21 of 21, gitops 30 of 30, kubeobjects 40 of 40. The seven SchemaConformance items are now instantiation links (the custom resource instantiates the kind its CRD defines).

## 5. Run-as-root findings

Until 0.5.0 the mapper read `runAsNonRoot` and `runAsUser` from the pod's securityContext only. A container's own value overrides the pod's, so 0.5.2 records a pod-level finding only if some container is left with it.

| Corpus | AbsentRunAsNonRoot, 0.5.0 | 0.5.2 | RunAsNonRootDisabled, 0.5.0 | 0.5.2 | PodRunAsRoot, 0.5.0 | 0.5.2 |
|---|---:|---:|---:|---:|---:|---:|
| kubeobjects | 12,948 | 10,996 | 18 | 69 | 234 | 230 |
| stack | 98,140 | 97,017 | 50 | 170 | 382 | 370 |
| gitops | 692 | 621 | 5 | 8 | 2 | 2 |
| rahman | 430 | 429 | 0 | 0 | 0 | 0 |

On KubeObjects 1,952 of the 12,948 findings of 0.5.0 (15%) were in error: every container of those pods sets `runAsNonRoot` itself. RunAsNonRootDisabled rises because a container that sets `runAsNonRoot: false` is now seen even where the pod does not set it. No competency question uses these classes.
