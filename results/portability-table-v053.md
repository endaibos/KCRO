# KCRO 0.5.3: what changed in the results

Release 0.5.3 adds `ReplicationController` as a workload kind and a finding `HostPathVolume`
(a pod that mounts a hostPath volume), both after a check against independently labelled
manifests found the gaps (`experiments/`, ADR-31). It also corrects the definitions of
`ServiceRouting` and `kcro:namespace`. Every graph and result file was rebuilt with
`src/rebuild_v053.sh` (log: `rebuild-v053-status.txt`), which runs independent steps in
parallel. Everything not listed here is identical to 0.5.2
([`portability-table-v052.md`](portability-table-v052.md)); in particular GitOps is
unchanged apart from 22 hostPath findings, since it has no ReplicationController.

## 1. Graphs, coverage and the two additions

| Corpus | Triples, 0.5.2 | Triples, 0.5.3 | ReplicationControllers typed | HostPathVolume findings | Coverage, 0.5.2 | Coverage, 0.5.3 |
|---|---:|---:|---:|---:|---:|---:|
| stack | 4,841,868 | 4,960,517 | 2,979 | 7,926 | 87.04% | 88.12% |
| kubeobjects | 998,286 | 1,000,846 | 5 | 791 | 94.67% | 94.68% |
| gitops | 115,611 | 115,677 | 0 | 22 | 83.02% | 83.02% |
| rahman | 31,004 | 31,162 | 3 | 14 | 84.76% | 84.87% |

## 2. Relators and resolution (`reference-resolution-v053.json`)

| Corpus | Original relators | Unresolved bindings | Per relator | Missed references | Per reference | Lookups |
|---|---:|---:|---:|---:|---:|---:|
| kubeobjects | 66,154 | 620 | 99.1% | 1,469 | 96.9% | 94.4% |
| rahman | 1,670 | 22 | 98.7% | 49 | 95.9% | 90.7% |
| gitops | 3,078 | 108 | 96.5% | 211 | 90.3% | 79.5% |
| stack | 244,088 | 7,130 | 97.1% | 80,742 | 72.9% | 32.4% |

## 3. Competency questions (changed answers only)

| Question | kubeobjects | rahman | gitops | stack |
|---|---|---|---|---|
| CQ1 | 296 | 16 | 15 | 3,879 → 3,962 |
| CQ2 | 11,755 → 11,759 | 376 → 379 | 508 | 87,260 → 89,540 |
| CQ3 | 8,130 → 8,134 | 358 → 361 | 600 | 75,732 → 78,222 |
| CQ4 | 4,054 | 233 → 236 | 210 | 50,042 → 51,253 |
| CQ9 | 6 | 2 | 0 | 83 → 90 |
| CQ10 | 78 → 80 | 12 → 13 | 9 | 83 → 86 |
| CQ12 | 179 | 4 | 4 | 2,501 → 2,548 |

All 14 answers agree between SPARQL and the indexed implementation on all four graphs, and
the cross-check from raw manifests agrees on CQ1–CQ8 for kubeobjects, rahman and gitops.
SPARQL on the Stack graph: load 4.3 s, slowest query 80.2 ms (CQ2), median of three runs on
an idle Apple M3 Max (64 GB) with pyoxigraph 0.5.13. The precision check finds all 91 judged
links in the 0.5.3 graphs (`precision/check-v053.json`).

## 4. Consistency (HermiT, 24 GB heap)

| Input | Triples | Result | Reasoning time |
|---|---:|---|---:|
| ontology alone | 0 | consistent, no unsatisfiable class | 0.4 s |
| rahman | 31,162 | consistent | 11.8 s |
| gitops | 115,677 | consistent | 81.5 s |
| kubeobjects, in 50 parts | 1,015,386 in total | all 50 parts consistent | 395.3 s in total |
| kubeobjects, as one graph | 1,000,846 | no result after 2,700 s | |
| stack, in 175 parts | 5,040,512 in total | all 175 parts consistent | 2,500 s in total |

All times come from runs repeated alone after the parallel rebuild. The Stack parts took 2,283 s
during the parallel rebuild and 2,500 s alone: run-to-run variation is of the same order as the
effect of contention, so reasoning times are indicative to about 10%.
