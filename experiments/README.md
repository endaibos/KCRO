# Validation experiments

Two experiments test KCRO against evidence it did not produce (decision record, ADR-31).
Both were run on 17 December 2026, and repeated with the ontology and mapper of release 0.5.3. The inputs are public repositories fetched at pinned
commits; they are not redistributed here (`results/*.jsonl` and `results/*.ttl` are
rebuilt by the scripts and not committed).

| Input | Licence | Commit |
|---|---|---|
| [BishopFox/badPods](https://github.com/BishopFox/badPods) | MIT | `107e5d8c23375edb27d723c112a36c93547afef8` |
| [madhuakula/kubernetes-goat](https://github.com/madhuakula/kubernetes-goat) | MIT | `723a0db478f050d173d23b4ce5044b65bce0bdd0` |
| [GoogleCloudPlatform/microservices-demo](https://github.com/GoogleCloudPlatform/microservices-demo) | Apache-2.0 | `bf5eb8237cf98aa42c3c94fd331c038738843646` |

## 1. Findings against independently labelled manifests (`exp1_labelled.py`)

**Bad Pods** documents eight pod configurations: everything allowed; privileged and hostPID;
privileged only; hostPath only; hostPID only; hostNetwork only; hostIPC only; nothing
allowed. Each comes as eight resource types (Pod, Deployment, StatefulSet, DaemonSet,
ReplicaSet, ReplicationController, Job, CronJob) and two commands: 128 manifests. A
manifest's label is the configuration of its folder, fixed from the README before KCRO was
run. Each manifest is mapped as its own repository. Five documented attributes are compared
with KCRO findings: privileged → `PrivilegedContainer`, hostPID → `HostPIDPod`,
hostNetwork → `HostNetworkPod`, hostIPC → `HostIPCPod`, hostPath → `HostPathVolume`.

| Outcome (manifest × attribute) | Release 0.5.2 | Release 0.5.3 |
|---|---:|---:|
| Expected finding found | 140 | 192 |
| Expected finding missed | 0 | 0 |
| No finding where none expected | 306 | 446 |
| Finding where none expected | 2 | 2 |
| Expected, kind not modelled (ReplicationController) | 20 | 0 |
| Expected, no rule (hostPath) | 32 | 0 |

The two unexpected findings are in `hostipc/deamonset/hostipc-revshell-deamonset.yaml`,
filed as "hostIPC only" but declaring `hostNetwork: true` and `hostPID: true` as well,
unlike its sibling `hostipc-exec-deamonset.yaml`. KCRO reports what the file declares; the
label is wrong. The two gaps of 0.5.2 led to the additions of release 0.5.3, so for hostPath
and ReplicationController this check is no longer independent.

**Kubernetes Goat**: five scenarios whose guide states a configuration fact. Only one names
its manifest; for the others the manifest is inferred from the scenario.

| Scenario | Statement in the guide | Manifest | KCRO 0.5.3 |
|---|---|---|---|
| 13 DoS | "has not set any resource limits" | hunger-check (named) | `AbsentResourceLimit` |
| 4 Container escape | "privileges including HostPath" | system-monitor (inferred) | `PrivilegedContainer`, `HostPathVolume` |
| 8 NodePort | "Misconfigured NodePort Service" | internal-proxy (only NodePort) | `NodePortExposure` |
| 2 DIND | container runtime socket mounted from the host | health-check (inferred) | `HostPathVolume` |
| 16 RBAC | ServiceAccount "mapped with an overly permissive policy" | hunger-check (inferred) | `WildcardResources` on its Role |

Not tested: the omission rules (no labels exist for them), RBAC beyond one case, and
real-world files with unusual structure.

## 2. Declared routing against a running cluster (`exp2_routing.py`)

Online Boutique was applied from `release/kubernetes-manifests.yaml` to a local
single-node kind cluster (Kubernetes 1.35, inside Docker, no ports opened). After all 12
pods were ready, the cluster's EndpointSlices were read and each endpoint pod attributed to
its Deployment through its ReplicaSet; KCRO's `ServiceRouting` links were attributed to the
workload of their pod template. Both are compared as sets of (Service, workload) pairs.

| KCRO input | Declared | Observed | Both | Precision | Recall |
|---|---:|---:|---:|---:|---:|
| the deployed file | 12 | 12 | 12 | 100% | 100% |
| the whole repository (104 YAML files) | 14 | 12 | 12 | 85.7% | 100% |

The two extra links (`opentelemetrycollector`, `shoppingassistantservice`) come from optional
Kustomize components that this deployment does not include: the effect of assuming that a
repository is applied as a whole. `frontend-external`, a LoadBalancer Service that KCRO marks
with `LoadBalancerExposure`, received no external address in the cluster. Limits: one
application, equality selectors, one namespace, all pods ready. It was first run with the mapper of release
0.5.2 and repeated with 0.5.3 on a fresh cluster, with the same result.

## Reproduce

```bash
git clone https://github.com/BishopFox/badPods && git -C badPods checkout 107e5d8
git clone https://github.com/madhuakula/kubernetes-goat && git -C kubernetes-goat checkout 723a0db
python experiments/exp1_labelled.py --badpods badPods --goat kubernetes-goat \
    --badpods-commit 107e5d8c23375edb27d723c112a36c93547afef8 \
    --goat-commit 723a0db478f050d173d23b4ce5044b65bce0bdd0

git clone https://github.com/GoogleCloudPlatform/microservices-demo && git -C microservices-demo checkout bf5eb82
kind create cluster --name kcro-exp
kubectl --context kind-kcro-exp apply -f microservices-demo/release/kubernetes-manifests.yaml
kubectl --context kind-kcro-exp wait --for=condition=Ready pod --all --timeout=600s
python experiments/exp2_routing.py --repo microservices-demo \
    --commit bf5eb8237cf98aa42c3c94fd331c038738843646
kind delete cluster --name kcro-exp
```

Results: `results/exp1-results.json`, `results/exp2-results.json`.
