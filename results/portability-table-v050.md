# KCRO v0.5.0-draft: coverage, relators and consistency on four corpora

All figures are produced by `src/portability_report.py` and `src/consistency_check.py`
from the corpora and ABoxes in this repository. Per-corpus detail is in
`results/portability-<corpus>-v050.json`.

## 1. Coverage by step

Coverage = objects typed by KCRO / objects that carry a `kind`.

| Step | Change | gitops | rahman | kubeobjects | stack |
|---|---|---:|---:|---:|---:|
| v0.3.0 | the 17 original kinds | 38.32% | 69.08% | 80.67% | 84.07% |
| 1 | + `CustomResourceDefinition` | 47.67% | 69.08% | 82.32% | 87.04% |
| 1b | correction: native kind name, foreign API group | 47.56% | 69.04% | 82.27% | 87.04% |
| 3 | + eight Flux / Argo CD kinds | 57.96% | 70.45% | 82.59% | 87.04% |
| 2 | + open `CustomResource` category | **83.02%** | **84.76%** | **94.67%** | **87.04%** |

Steps are numbered as proposed, and were run in the order shown. Step 2 is a
catch-all: run before step 3 it would also absorb the Flux and Argo objects, and
step 3 would then measure no gain.

Step 1b is a correction, not an extension. `serving.knative.dev/Service`,
`projectcalico.org/NetworkPolicy` or `batch.volcano.sh/Job` share a kind name with a
native kind but are different resources (18 objects in gitops, 1 in rahman, 33 in
kubeobjects, 10 in stack). They are no longer typed as the native kind; from step 2
they are custom resources. The rule applies only when the manifest names a DNS-style
group that is not the kind's own: a manifest with no `apiVersion` is an incomplete
native manifest and is typed as in v0.3.0.

Notes on single cells:

- **rahman, step 1:** no gain, the corpus contains no CRDs.
- **stack, steps 3 and 2:** no gain. The corpus contains no Flux or Argo resource and
  only 17 custom resources in 276,520 objects. Its remaining 13% is native kinds
  outside the original 17 (Namespace 10,128, PersistentVolumeClaim 8,837,
  PersistentVolume 3,496, StorageClass 3,090).
- **kubeobjects, step 3:** 239 Flux / Argo objects.

### Why gitops stops at 83%

The open category admits only objects whose API group is neither native Kubernetes nor
a client-side tool. What remains outside on gitops:

| residue | objects |
|---|---:|
| native kinds outside the original 17 (Namespace 423, PersistentVolumeClaim 146, ...) | 1,043 |
| files that are not cluster resources (kustomize build files 1,426, kustomize components, Talos machine configuration, test-harness manifests) | 1,722 |

1,418 of the 1,426 kustomize build files carry no `metadata.name`.

## 2. Relators

### Original relators (the ten classes of v0.3.0)

| corpus | relators | unresolved | resolved |
|---|---:|---:|---:|
| gitops | 3,078 | 108 | 96.5% |
| rahman | 1,660 | 22 | 98.7% |
| kubeobjects | 66,134 | 620 | 99.1% |
| stack | 236,923 | 7,130 | 97.0% |

"Unresolved" = mediates fewer than two entities. Every unresolved relator, in every
corpus, is a `ClusterRoleBinding` or `RoleBinding` whose role or subject is not in the
corpus.

These counts are higher than in the first 0.5.0 run for two reasons. The mapper now
reads the pod template of a `CronJob` at `spec.jobTemplate.spec.template`; before,
the containers of CronJobs were missed, with their image, volume and environment
relators. And on kubeobjects, repositories that share a name (201 are called
`helm-charts`) are now kept apart, so their objects no longer merge.

### New relators (v0.5.0)

Both are created only when their target is found, so "unresolved" does not apply to
them. Their quality is the share of references that find a target, which can fail:

| corpus | custom resources | defining CRD in the same repository | defining CRD anywhere in the corpus | Flux source references | resolved in the same repository |
|---|---:|---:|---:|---:|---:|
| gitops | 5,775 | 1,361 (23.6%) | 4,009 (69.4%) | 1,017 | 556 (54.7%) |
| gitops, repositories with Flux / Argo resources (30) | 3,558 | 205 (5.8%) | 825 (23.2%) | 1,017 | 556 (54.7%) |
| gitops, other repositories (27) | 2,217 | 1,156 (52.1%) | 1,275 (57.5%) | 0 | |
| rahman | 424 | 0 (0.0%) | 0 (0.0%) | 0 | |
| kubeobjects | 9,341 | 132 (1.4%) | 6,768 (72.5%) | 50 | 47 (94.0%) |
| stack | 17 | 0 (0.0%) | 0 (0.0%) | 0 | |

Custom resources include the eight typed Flux / Argo kinds. The ABox links a custom
resource to a CRD (`kcro:SchemaConformance`) only within one repository; the
"anywhere in the corpus" column is a measurement, not a set of links. Flux source
references are read from `spec.sourceRef`, `spec.chart.spec.sourceRef` and
`spec.chartRef`. Custom resources of types KCRO does not model are typed
`kcro:UnmodelledCustomResource`, a kind under the category `kcro:CustomResource`.

## 3. ABoxes

| corpus | triples |
|---|---:|
| stack | 4,735,931 |
| kubeobjects | 995,725 |
| gitops | 114,487 |
| gitops, repositories with Flux / Argo resources | 63,465 |
| gitops, other repositories | 51,050 |
| rahman | 30,576 |

Every object carries the file it was declared in (`kcro:sourcePath`) and the commit
(`kcro:sourceCommit`) where the corpus records them: gitops, rahman and stack. The
KubeObjects dataset records neither, so its objects point only to the repository.

The v0.3.0 ABox `ontology/kcro-abox.ttl` (537,947 triples) is unchanged. The
kubeobjects and stack v0.5.0 ABoxes are too large for the repository and are rebuilt
with `src/rebuild_v050.sh`.

## 4. Consistency (HermiT, 24 GB heap, TBox with gUFO inlined)

| input | ABox triples | result | reasoning time |
|---|---:|---|---:|
| TBox alone (87 classes) | 0 | consistent, no unsatisfiable class | 0.5 s |
| rahman | 30,576 | consistent | 11.1 s |
| gitops, other repositories | 51,050 | consistent | 27.8 s |
| gitops, repositories with Flux / Argo resources | 63,465 | consistent | 21.1 s |
| gitops | 114,487 | consistent | 82.0 s |
| kubeobjects, in 50 parts of whole repositories | 1,003,021 in total | all 50 parts consistent | 386.5 s in total |
| kubeobjects, as one ABox | 995,725 | no result after 2,700 s | |
| stack, in 175 parts of whole repositories | 4,790,421 in total | all 175 parts consistent | 2,245 s in total |

HermiT does not finish on kubeobjects as a single ABox; the limit is its size, since
the TBox alone reasons in half a second. Reference resolution never crosses a
repository, so each corpus was split into groups of whole repositories
(`src/consistency_by_parts.py`), each built with the normal mapper and checked on its
own. This is a per-part result, not a proof for the union: container images are
shared individuals across parts, which is also why the parts sum to more triples than
the single ABox. The largest kubeobjects part has 23,008 triples (9.8 s); the largest
stack part has 313,172 triples (757 s).

Declaring `kcro:namespace` with domain `kcro:KubernetesObject` made the rahman ABox
inconsistent: bindings are relators, relators are aspects in gUFO, and gUFO declares
`Aspect` and `Object` disjoint, while 90 bindings in rahman carry a namespace. The
manifest-level properties therefore have domain `gufo:Endurant`. Consistency results
obtained before the property was declared did not test this.

## 5. Competency questions

Answers from `src/cq_runner.py` (in-memory index) and `src/sparql_cqs.py` (the same 14
questions as SPARQL on Oxigraph); both give the same answers. Per-corpus files are
`results/cqs-<corpus>-v050.json` and `results/sparql-<corpus>-v050.json`.

| | question | kubeobjects v0.3.0 | kubeobjects | rahman | gitops | stack |
|---|---|---:|---:|---:|---:|---:|
| CQ1 | privileged containers | 284 | 296 | 16 | 15 | 3,879 |
| CQ2 | containers without resource limits | 10,726 | 11,755 | 376 | 508 | 87,260 |
| CQ3 | pods on the default ServiceAccount | 7,485 | 8,130 | 358 | 600 | 75,732 |
| CQ4 | unpinned image tags | 3,687 | 4,054 | 233 | 210 | 50,042 |
| CQ5 | wildcard RBAC rules | 2,425 | 2,535 | 65 | 360 | 9,624 |
| CQ6 | cluster-admin bindings to a ServiceAccount | 74 | 79 | 5 | 11 | 295 |
| CQ7 | externally exposed services | 1,156 | 1,210 | 119 | 112 | 15,768 |
| CQ8 | ingresses without TLS | 592 | 607 | 38 | 36 | 3,196 |
| CQ9 | privileged and externally reachable containers | 6 | 6 | 2 | 0 | 83 |
| CQ10 | secret-mounting pods behind exposed services | 90 | 78 | 12 | 9 | 83 |
| CQ11 | ServiceAccounts of privileged pods with wildcard roles | 34 | 39 | 0 | 0 | 10 |
| CQ12 | source repositories hosting a privileged container | not answerable | 179 | 4 | 4 | 2,501 |
| CQ13 | custom resources whose CRD is in the same repository | | 132 | 0 | 1,039 | 0 |
| CQ14 | distinct sources that Flux delivery resources pull from | | 41 | 0 | 349 | 0 |

The kubeobjects answers differ from v0.3.0 for three reasons. (1) The CronJob fix
above adds containers. (2) Repositories that share a name are kept apart, so objects
that v0.3.0 merged are now counted once per repository; this raises most counts and
lowers CQ10, where merged objects had joined Services and pods of different
repositories. (3) Correction 1b removes five `Role` objects of cloud IAM APIs and one
`voyager.appscode.com` Ingress from the native kinds.

`src/crosscheck_cqs.py` recomputes CQ1 to CQ8 from the raw manifests without the
mapper; on rahman, gitops and kubeobjects it gives the same 24 answers as the graph.
CQ9 remains a lower bound: it counts only exposure paths whose Service selector
resolves to a pod in the same repository.
