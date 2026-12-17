# Querying the KCRO knowledge graphs: a guide for AI assistants

This file gives an assistant (or a person in a hurry) what it needs to write correct
SPARQL over the KCRO graphs without reading the whole ontology. It describes release
0.5.3. The full definitions are in [`ontology/kcro.ttl`](ontology/kcro.ttl) and the
[documentation](https://w3id.org/kcro); the reasons behind the design are in
[`DECISIONS.md`](DECISIONS.md). Every query in this file runs on the graphs in the
repository.

## What the graphs contain

Each graph is built from a corpus of Kubernetes manifests by a deterministic mapper
(`src/instantiate_kcro.py`). It describes **what the manifests declare**, not a
running cluster.

| Graph | File | Triples |
|---|---|---:|
| Rahman et al. | `ontology/kcro-abox-rahman-v053.ttl` | 31,162 |
| GitOps repositories | `ontology/kcro-abox-gitops-v053.ttl` | 115,677 |
| KubeObjects | rebuilt with `src/rebuild_v053.sh` | 1,000,846 |
| the-stack-yaml-k8s | rebuilt with `src/rebuild_v053.sh` | 4,960,517 |

```python
from pyoxigraph import Store, RdfFormat
store = Store()
store.bulk_load(path="ontology/kcro-abox-gitops-v053.ttl", format=RdfFormat.TURTLE)
for row in store.query(query): ...
```

## Prefixes

```sparql
PREFIX kcro: <https://w3id.org/kcro#>
PREFIX gufo: <http://purl.org/nemo/gufo#>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
```

Individuals live under `https://w3id.org/kcro/data#` (for example
`data:Deployment-3f2a…`, a hash of repository, kind, namespace and name). Kinds generated
for custom resource types live under `https://w3id.org/kcro/type/<api group>/<kind>`.

## Five patterns cover almost every question

### 1. Objects

Every Kubernetes object is an individual typed with its most specific class.

```turtle
?obj a kcro:Deployment ;
     rdfs:label "Deployment/web" ;          # "<Kind>/<name>"
     kcro:namespace "default" ;             # "default" when the manifest names none
     kcro:apiGroup "apps" ; kcro:apiVersion "apps/v1" ; kcro:resourceKind "Deployment" ;
     prov:wasDerivedFrom ?repository ;      # pattern 5
     kcro:sourcePath "deploy/web.yaml" ; kcro:sourceCommit "d0cf…" .
```

Native kinds: `Pod`, `Deployment`, `StatefulSet`, `DaemonSet`, `ReplicaSet`,
`ReplicationController`, `Job`,
`CronJob`, `Container`, `ContainerImage`, `Service`, `Ingress`, `NetworkPolicy`,
`ConfigMap`, `Secret`, `ServiceAccount`, `Role`, `ClusterRole`,
`CustomResourceDefinition`. Flux and Argo CD kinds: `HelmRelease`, `FluxKustomization`,
`GitRepository`, `OCIRepository`, `HelmRepository`, `HelmChart`, `ArgoApplication`,
`ArgoApplicationSet`.

A workload's pod template is a `kcro:Pod`. Containers are parts of their pod:

```turtle
?container a kcro:Container ; gufo:isProperPartOf ?pod .
```

### 2. Findings (security aspects)

A finding is an individual that **inheres in** the object it is about. Query a finding
by its class and follow `gufo:inheresIn` to the object.

```turtle
?finding a kcro:PrivilegedContainer ; gufo:inheresIn ?container ;
         kcro:datasetKey "container.securityContext.privileged=true" .
```

| Bearer | Finding classes |
|---|---|
| Container | `PrivilegedContainer`, `PrivilegeEscalationAllowed`, `AddedLinuxCapabilities`, `ContainerRunAsRoot`, `AbsentResourceLimit`, `ImageTagLatest`, `ImageTagMissing` |
| Pod | `HostNetworkPod`, `HostPIDPod`, `HostIPCPod`, `HostPathVolume`, `PodRunAsRoot`, `RunAsNonRootDisabled`, `AbsentRunAsNonRoot`, `AutomountTokenEnabled`, `DefaultServiceAccount` |
| Role, ClusterRole | `WildcardVerbs`, `WildcardResources`, `WildcardAPIGroups` (one per offending rule) |
| RoleBinding, ClusterRoleBinding | `ClusterAdminBinding` |
| Ingress | `AbsentIngressTLS` |
| Service | `ClusterIPExposure`, `NodePortExposure`, `LoadBalancerExposure`, `ExternalNameExposure` (the Service type, not a vulnerability) |

"Externally exposed" means `NodePortExposure` or `LoadBalancerExposure` (some questions
also count `ExternalNameExposure`; say which you use).

### 3. Relators (references between objects)

A reference between objects is a **relator** individual that `gufo:mediates` both ends.
`mediates` has no direction, so constrain each end by its class.

```turtle
?routing a kcro:ServiceRouting ; gufo:mediates ?service, ?pod .
?service a kcro:Service . ?pod a kcro:Pod .
```

| Relator | Mediates |
|---|---|
| `WorkloadManagement` | a workload (Deployment, StatefulSet, …) and its Pod |
| `ServiceRouting` | a Service and a Pod its selector matches |
| `IngressBackend` | an Ingress and a Service |
| `NetworkPolicyScope` | a NetworkPolicy and a Pod it selects |
| `IdentityAssignment` | a Pod and its ServiceAccount |
| `VolumeMount` | a Pod and a Secret or ConfigMap it mounts |
| `EnvReference` | a Pod and a Secret or ConfigMap it reads into its environment |
| `ImageReference` | a Container and its ContainerImage |
| `SourceReference` | a Flux HelmRelease or Kustomization and its source |

**RBAC bindings are themselves relators.** A `RoleBinding` or `ClusterRoleBinding`
individual mediates its role and its subjects directly:

```turtle
?binding a kcro:ClusterRoleBinding ; gufo:mediates ?role, ?serviceAccount .
```

A reference whose target has no manifest in the corpus is not a relator. It is recorded
on the referring object as `kcro:unresolvedReference "Secret/db-password"`.

### 4. Custom resources

A custom resource is an instance of a kind generated for its API group and kind, a
subclass of `kcro:CustomResource`. A CRD points to the kind it defines.

```turtle
?crd a kcro:CustomResourceDefinition ;
     kcro:definesType <https://w3id.org/kcro/type/cert-manager.io/Certificate> .
?cr a <https://w3id.org/kcro/type/cert-manager.io/Certificate> .
```

For the eight Flux and Argo CD kinds, `definesType` points to the KCRO class (for example
`kcro:HelmRelease`).

### 5. Provenance

Objects, containers and pods point to their source repository.

```turtle
?obj prov:wasDerivedFrom ?repository .
?repository a kcro:Repository ; rdfs:label "gitops/onedr0p/home-ops" .
```

KubeObjects repositories also carry `kcro:repoStars`, `kcro:repoForks` and
`kcro:repoLanguage`. On the GitOps, Rahman and Stack graphs, every object declared in a
manifest also has `kcro:sourcePath` (one per file that declares it) and
`kcro:sourceCommit`. Containers and pod templates have no file of their own: follow
`gufo:isProperPartOf` to the pod and `WorkloadManagement` to the workload.

## Example queries

Privileged containers, the object that declares them, and its repository and file. A
pod template has no file of its own, so the file is taken from its workload:

```sparql
SELECT DISTINCT ?container ?declaredBy ?repository ?path WHERE {
  ?finding a kcro:PrivilegedContainer ; gufo:inheresIn ?container .
  ?container gufo:isProperPartOf ?pod ; prov:wasDerivedFrom ?repository .
  OPTIONAL { ?wm a kcro:WorkloadManagement ; gufo:mediates ?pod, ?workload .
             FILTER(?workload != ?pod) }
  BIND(COALESCE(?workload, ?pod) AS ?declaredBy)
  OPTIONAL { ?declaredBy kcro:sourcePath ?path }
}
```

Pods behind a NodePort or LoadBalancer Service that run under the default
ServiceAccount (a multi-hop question):

```sparql
SELECT DISTINCT ?pod ?service WHERE {
  ?exposure a ?level ; gufo:inheresIn ?service .
  VALUES ?level { kcro:NodePortExposure kcro:LoadBalancerExposure }
  ?routing a kcro:ServiceRouting ; gufo:mediates ?service, ?pod .
  ?pod a kcro:Pod .
  ?finding a kcro:DefaultServiceAccount ; gufo:inheresIn ?pod .
}
```

ServiceAccounts bound to `cluster-admin`, with the binding:

```sparql
SELECT DISTINCT ?serviceAccount ?binding WHERE {
  ?finding a kcro:ClusterAdminBinding ; gufo:inheresIn ?binding .
  ?binding gufo:mediates ?serviceAccount .
  ?serviceAccount a kcro:ServiceAccount .
}
```

Count of findings per class:

```sparql
SELECT ?class (COUNT(?finding) AS ?n) WHERE {
  ?finding a ?class ; gufo:inheresIn ?bearer .
  FILTER(STRSTARTS(STR(?class), STR(kcro:)))
} GROUP BY ?class ORDER BY DESC(?n)
```

Secrets that pods reference but the corpus does not contain:

```sparql
SELECT ?pod ?missing WHERE {
  ?pod a kcro:Pod ; kcro:unresolvedReference ?missing .
  FILTER(STRSTARTS(?missing, "Secret/"))
}
```

Custom resources per generated kind:

```sparql
SELECT ?type (COUNT(?cr) AS ?n) WHERE {
  ?type rdfs:subClassOf kcro:CustomResource .
  ?cr a ?type .
} GROUP BY ?type ORDER BY DESC(?n) LIMIT 10
```

More, with gold answers: the 14 competency questions in
[`benchmark/`](benchmark/).

## Pitfalls

- **No reasoning is needed, and none is done.** Individuals carry their most specific
  class only. The graphs do not contain the class hierarchy, except the generated
  custom resource kinds. To ask for a category (for example every
  `kcro:WorkloadResource`), load `ontology/kcro.ttl` as well and use
  `rdf:type/rdfs:subClassOf*`, or list the classes with `VALUES`.
- **Use `DISTINCT`.** Patterns through relators repeat rows, for example a pod behind
  two Services.
- **Count the right thing.** Findings are per container or pod, wildcard findings per
  RBAC rule. An object declared in several files of one repository is one individual,
  so it can carry a finding from each declaration.
- **Relators are derived from the manifests.** A `ServiceRouting` means the Service's
  selector matches the pod template's labels within one repository, not that traffic
  flows in a running cluster. Answers are candidates in the configuration, not proven
  exposure.
- **Nothing crosses a repository.** References are resolved only within a repository
  and namespace.
- **Deprecated terms.** `kcro:UnmodelledCustomResource` and `kcro:SchemaConformance` are
  kept only so that their IRIs resolve; the graphs do not use them.
