# Relator precision sample: kubeobjects

Seed 20261207, at most 4 resolved relators per class. For each item, check that the target is the object the reference means, and fill in the verdict.

## ServiceRouting (13,357 resolved in this corpus)

### 1. ServiceRouting
Repository `gitea-helm-chart`
- source: Service `release-name-postgresql` in namespace `default`
  - spec.selector: `{"app.kubernetes.io/component": "primary", "app.kubernetes.io/instance": "release-name", "app.kubernetes.io/name": "postgresql"}`
- target: StatefulSet `release-name-postgresql` in namespace `default`
  - pod labels: `{"app.kubernetes.io/component": "primary", "app.kubernetes.io/instance": "release-name", "app.kubernetes.io/managed-by": "Helm", "app.kubernetes.io/name": "postgresql", "app.kubernetes.io/version": "16.1.0", "helm.sh/chart": "postgresql-13.3.1"}`
- verdict: correct
- note: intent: yes (same rendered chart)

### 2. ServiceRouting
Repository `oneuptime`
- source: Service `release-name-otel-collector` in namespace `default`, file `HelmChart_Public_oneuptime`
  - spec.selector: `{"app": "release-name-otel-collector"}`
- target: Deployment `release-name-otel-collector` in namespace `default`, file `HelmChart_Public_oneuptime`
  - pod labels: `{"app": "release-name-otel-collector", "appname": "oneuptime", "date": "1761351900"}`
- verdict: correct
- note: intent: yes (same rendered chart)

### 3. ServiceRouting
Repository `helm-charts~8ed11fad`
- source: Service `release-name-grafana` in namespace `default`, file `infra_kube-prometheus-stack`
  - spec.selector: `{"app.kubernetes.io/instance": "release-name", "app.kubernetes.io/name": "grafana"}`
- target: Deployment `release-name-grafana` in namespace `default`, file `infra_kube-prometheus-stack`
  - pod labels: `{"app.kubernetes.io/instance": "release-name", "app.kubernetes.io/name": "grafana"}`
- verdict: correct
- note: intent: yes (same rendered chart)

### 4. ServiceRouting
Repository `binderhub`
- source: Service `hub` in namespace `default` (namespace not stated, defaulted), file `helm-chart_binderhub`
  - spec.selector: `{"app": "jupyterhub", "component": "hub", "release": "release-name"}`
- target: Deployment `hub` in namespace `default` (namespace not stated, defaulted), file `helm-chart_binderhub`
  - pod labels: `{"app": "jupyterhub", "app.kubernetes.io/component": "hub", "app.kubernetes.io/instance": "release-name", "app.kubernetes.io/name": "jupyterhub", "component": "hub", "hub.jupyter.org/network-access-proxy-api": "true", "hub.jupyter.org/network-access-proxy-http": "true", "hub.jupyter.org/network-access-singleuser": "true", "release": "release-name"}`
- verdict: correct
- note: intent: yes (same rendered chart)

## NetworkPolicyScope (701 resolved in this corpus)

### 5. NetworkPolicyScope
Repository `microservices~55005664`
- source: NetworkPolicy `release-name-memcachedindexqueries` in namespace `default`, file `section_16_helm_grafana-loki`
  - spec.podSelector: `{"matchLabels": {"app.kubernetes.io/instance": "release-name", "app.kubernetes.io/managed-by": "Helm", "app.kubernetes.io/name": "memcachedindexqueries", "app.kubernetes.io/version": "1.6.24", "helm.sh/chart": "memcachedindexqueries-6.14.0"}}`
- target: StatefulSet `release-name-memcachedindexqueries` in namespace `default`, file `section_16_helm_grafana-loki`
  - pod labels: `{"app.kubernetes.io/instance": "release-name", "app.kubernetes.io/managed-by": "Helm", "app.kubernetes.io/name": "memcachedindexqueries", "app.kubernetes.io/version": "1.6.24", "helm.sh/chart": "memcachedindexqueries-6.14.0"}`
- verdict: correct
- note: intent: yes (same rendered chart)

### 6. NetworkPolicyScope
Repository `microservices~55005664`
- source: NetworkPolicy `release-name-memcachedchunks` in namespace `default`, file `section_16_helm_grafana-loki`
  - spec.podSelector: `{"matchLabels": {"app.kubernetes.io/instance": "release-name", "app.kubernetes.io/managed-by": "Helm", "app.kubernetes.io/name": "memcachedchunks", "app.kubernetes.io/version": "1.6.24", "helm.sh/chart": "memcachedchunks-6.14.0"}}`
- target: StatefulSet `release-name-memcachedchunks` in namespace `default`, file `section_16_helm_grafana-loki`
  - pod labels: `{"app.kubernetes.io/instance": "release-name", "app.kubernetes.io/managed-by": "Helm", "app.kubernetes.io/name": "memcachedchunks", "app.kubernetes.io/version": "1.6.24", "helm.sh/chart": "memcachedchunks-6.14.0"}`
- verdict: correct
- note: intent: yes (same rendered chart)

### 7. NetworkPolicyScope
Repository `issassist.helm`
- source: NetworkPolicy `block-external-egress-connections` in namespace `default` (namespace not stated, defaulted)
  - spec.podSelector: `{"matchLabels": {"external-egress": "block"}}`
- target: Deployment `tsm-agent-valkey` in namespace `default` (namespace not stated, defaulted)
  - pod labels: `{"app.kubernetes.io/component": "dictionary-server", "app.kubernetes.io/name": "valkey", "app.kubernetes.io/part-of": "tsm-agent", "external-egress": "block"}`
- verdict: correct
- note: intent: yes; opt-in label external-egress=block, the policy is meant for any pod that carries it

### 8. NetworkPolicyScope
Repository `iaac`
- source: NetworkPolicy `release-name-postgresql-ha-postgresql` in namespace `default`, file `helm_postgresql-ha`
  - spec.podSelector: `{"matchLabels": {"app.kubernetes.io/component": "postgresql", "app.kubernetes.io/instance": "release-name", "app.kubernetes.io/name": "postgresql-ha"}}`
- target: StatefulSet `release-name-postgresql-ha-postgresql` in namespace `default`, file `helm_postgresql-ha`
  - pod labels: `{"app.kubernetes.io/component": "postgresql", "app.kubernetes.io/instance": "release-name", "app.kubernetes.io/managed-by": "Helm", "app.kubernetes.io/name": "postgresql-ha", "app.kubernetes.io/version": "17.2.0", "helm.sh/chart": "postgresql-ha-15.1.1", "role": "data"}`
- verdict: correct
- note: intent: yes (same rendered chart)

## IdentityAssignment (6,726 resolved in this corpus)

### 9. IdentityAssignment
Repository `llmos-operator`
- source: Deployment `release-name-llmos-gpu-stack-device-manager` in namespace `default` (namespace not stated, defaulted), file `deploy_charts_system-charts`
  - serviceAccountName: `"release-name-llmos-gpu-stack-device-manager"`
- target: ServiceAccount `release-name-llmos-gpu-stack-device-manager` in namespace `default` (namespace not stated, defaulted), file `deploy_charts_system-charts`
- verdict: correct
- note: intent: yes

### 10. IdentityAssignment
Repository `helm-charts~8df513c9`
- source: Deployment `productpage-v1` in namespace `default` (namespace not stated, defaulted), file `charts_bookinfo`
  - serviceAccountName: `"bookinfo-productpage"`
- target: ServiceAccount `bookinfo-productpage` in namespace `default` (namespace not stated, defaulted), file `charts_bookinfo`
- verdict: correct
- note: intent: yes

### 11. IdentityAssignment
Repository `erda-release`
- source: Deployment `erda-operator` in namespace `erda-system`, file `erda-helm_erda`
  - serviceAccountName: `"dice-operator"`
- target: ServiceAccount `dice-operator` in namespace `erda-system`, file `erda-helm_erda`
- verdict: correct
- note: intent: yes

### 12. IdentityAssignment
Repository `helm-elastiflow`
- source: StatefulSet `release-name-elasticsearch-data` in namespace `default` (namespace not stated, defaulted), file `charts_elasticsearch`
  - serviceAccountName: `"release-name-elasticsearch-data"`
- target: ServiceAccount `release-name-elasticsearch-data` in namespace `default` (namespace not stated, defaulted), file `charts_elasticsearch`
- verdict: correct
- note: intent: yes

## VolumeMount (6,938 resolved in this corpus)

### 13. VolumeMount
Repository `pti-o2`
- source: Deployment `o2api` in namespace `oran-o2`, file `charts`
  - volumes: `[{"configMap": {"name": "oran-o2-scripts-configmap"}, "name": "scripts"}, {"configMap": {"name": "oran-o2-application-config"}, "name": "applicationconfig"}, {"configMap": {"name": "oran-o2-serverkey"}, "name": "serverkey"}, {"configMap": {"name": "oran-o2-servercrt"}, "name": "servercrt"}, {"configMap": {"name": "oran-o2-smocacrt"}, "name": "smocacrt"}]`
- target: ConfigMap `oran-o2-smocacrt` in namespace `oran-o2`, file `charts`
- verdict: correct
- note: intent: yes

### 14. VolumeMount
Repository `onepassword-scim-bridge-app`
- source: Deployment `release-name-redis-master` in namespace `default`, file `helm_onepassword-scim-bridge_charts_op-scim-bridge`
  - volumes: `[{"configMap": {"defaultMode": 493, "name": "release-name-redis-scripts"}, "name": "start-scripts"}, {"configMap": {"defaultMode": 493, "name": "release-name-redis-health"}, "name": "health"}, {"configMap": {"name": "release-name-redis-configuration"}, "name": "config"}]`
- target: ConfigMap `release-name-redis-health` in namespace `default`, file `helm_onepassword-scim-bridge_charts_op-scim-bridge`
- verdict: correct
- note: intent: yes

### 15. VolumeMount
Repository `athena`
- source: StatefulSet `release-name-mimir-ingester` in namespace `default`, file `orchestration_common`
  - volumes: `[{"configMap": {"items": [{"key": "mimir.yaml", "path": "mimir.yaml"}], "name": "release-name-mimir-config"}, "name": "config"}, {"configMap": {"name": "release-name-mimir-runtime"}, "name": "runtime-config"}]`
- target: ConfigMap `release-name-mimir-runtime` in namespace `default`, file `orchestration_common`
- verdict: correct
- note: intent: yes

### 16. VolumeMount
Repository `issassist.helm`
- source: Deployment `api` in namespace `default` (namespace not stated, defaulted)
  - volumes (first 400 characters): `[{"configMap": {"name": "api-config"}, "name": "api-config"}, {"name": "api-cert", "secret": {"secretName": "api-cert"}}, {"name": "issassist-ca-cert", "secret": {"secretName": "issassist-ca-cert"}}, {"name": "api-postgres-auth", "secret": {"secretName": "api-postgres-auth"}}, {"name": "api-valkey-auth", "secret": {"secretName": "api-valkey-auth"}}, {"name": "admin-auth", "secret": {"secretName": `
  - volumes, entry naming `api-jwt-secret-key` (one of 8 entries): `{"name": "api-jwt-secret-key", "secret": {"secretName": "api-jwt-secret-key"}}`
- target: Secret `api-jwt-secret-key` in namespace `default` (namespace not stated, defaulted)
- verdict: correct
- note: intent: yes

## EnvReference (1,478 resolved in this corpus)

### 17. EnvReference
Repository `miniapi`
- source: Deployment `release-name-miniapi` in namespace `default` (namespace not stated, defaulted), file `charts_miniapi`
  - envFrom: `[{"configMapRef": {"name": "release-name-miniapi"}}]`
- target: ConfigMap `release-name-miniapi` in namespace `default` (namespace not stated, defaulted), file `charts_miniapi`
- verdict: correct
- note: intent: yes

### 18. EnvReference
Repository `oaf-public-charts`
- source: Deployment `release-name-kutt` in namespace `default` (namespace not stated, defaulted), file `charts_kutt`
  - envFrom: `[{"secretRef": {"name": "kutt"}}]`
- target: Secret `kutt` in namespace `default` (namespace not stated, defaulted), file `charts_kutt`
- verdict: correct
- note: intent: yes

### 19. EnvReference
Repository `Chris-Service-Portfolio`
- source: Deployment `auth-scheduler-service` in namespace `default` (namespace not stated, defaulted), file `Chris-Auth-Entry-Service_K8sHelmCharts`
  - envFrom: `[{"configMapRef": {"name": "auth-scheduler-service"}}, {"secretRef": {"name": "auth-scheduler-service"}}]`
- target: Secret `auth-scheduler-service` in namespace `default` (namespace not stated, defaulted), file `Chris-Auth-Entry-Service_K8sHelmCharts`
- verdict: correct
- note: intent: yes; the ConfigMap and the Secret share the name, this item is the secretRef

### 20. EnvReference
Repository `helm-charts~c2777fa4`
- source: Deployment `release-name-harbor-registry` in namespace `default`, file `charts_harbor`
  - envFrom: `[{"secretRef": {"name": "release-name-harbor-registry"}}, {"secretRef": {"name": "release-name-harbor-registry"}}]`
- target: Secret `release-name-harbor-registry` in namespace `default`, file `charts_harbor`
- verdict: correct
- note: intent: yes; the chart lists the same secretRef twice

## IngressBackend (1,011 resolved in this corpus)

### 21. IngressBackend
Repository `jans`
- source: Ingress `release-name-nginx-ingress-u2f-config` in namespace `default` (namespace not stated, defaulted), file `charts_janssen`
  - spec.rules: `[{"host": "demoexample.jans.io", "http": {"paths": [{"backend": {"service": {"name": "auth-server", "port": {"number": 8080}}}, "path": "/.well-known/fido-configuration$", "pathType": "ImplementationSpecific"}]}}]`
  - spec.backend: `null`
- target: Service `auth-server` in namespace `default`, file `charts_janssen`
- verdict: correct
- note: intent: yes

### 22. IngressBackend
Repository `BasicMicroSocial`
- source: Ingress `ingress-srv` in namespace `default` (namespace not stated, defaulted)
  - spec.rules (first 400 characters): `[{"host": "posts.com", "http": {"paths": [{"backend": {"service": {"name": "posts-clusterip-srv", "port": {"number": 4000}}}, "path": "/posts/create", "pathType": "Prefix"}, {"backend": {"service": {"name": "query-srv", "port": {"number": 4002}}}, "path": "/posts", "pathType": "Prefix"}, {"backend": {"service": {"name": "comments-srv", "port": {"number": 4001}}}, "path": "/posts/?(.*)/comments", "`
  - spec.rules, entry naming `query-srv` (one of 1 entries): `{"host": "posts.com", "http": {"paths": [{"backend": {"service": {"name": "posts-clusterip-srv", "port": {"number": 4000}}}, "path": "/posts/create", "pathType": "Prefix"}, {"backend": {"service": {"name": "query-srv", "port": {"number": 4002}}}, "path": "/posts", "pathType": "Prefix"}, {"backend": {"service": {"name": "comments-srv", "port": {"number": 4001}}}, "path": "/posts/?(.*)/comments", "pathType": "Prefix"}, {"backend": {"service": {"name": "client-srv", "port": {"number": 3000}}}, "path": "/?(.*)", "pathType": "Prefix"}]}}`
  - spec.backend: `null`
- target: Service `query-srv` in namespace `default` (namespace not stated, defaulted)
- verdict: correct
- note: intent: yes

### 23. IngressBackend
Repository `installer~a9bd5039`
- source: Ingress `deltafi-ui-ingress` in namespace `default` (namespace not stated, defaulted), file `charts_deltafi`
  - spec.rules (first 400 characters): `[{"host": "local.deltafi.org", "http": {"paths": [{"backend": {"service": {"name": "deltafi-ui-service", "port": {"number": 80}}}, "path": "/(.*)", "pathType": "Prefix"}, {"backend": {"service": {"name": "deltafi-api-service", "port": {"number": 80}}}, "path": "/(api.*)", "pathType": "Prefix"}, {"backend": {"service": {"name": "deltafi-core-service", "port": {"number": 80}}}, "path": "/(graphql)-c`
  - spec.rules, entry naming `deltafi-ui-service` (one of 1 entries): `{"host": "local.deltafi.org", "http": {"paths": [{"backend": {"service": {"name": "deltafi-ui-service", "port": {"number": 80}}}, "path": "/(.*)", "pathType": "Prefix"}, {"backend": {"service": {"name": "deltafi-api-service", "port": {"number": 80}}}, "path": "/(api.*)", "pathType": "Prefix"}, {"backend": {"service": {"name": "deltafi-core-service", "port": {"number": 80}}}, "path": "/(graphql)-core", "pathType": "Prefix"}, {"backend": {"service": {"name": "deltafi-ingress-service", "port": {"number": 80}}}, "path": "/(deltafile/ingress)", "pathType": "Prefix"}, {"backend": {"service": {"name": "deltafi-ingress-service", "port": {"number": 80}}}, "path": "/(survey)", "pathType": "Prefix"}, {"backend": {"service": {"name": "deltafi-core-service", "port": {"number": 80}}}, "path": "/(deltafile/annotate/.*)", "pathType": "Prefix"}, {"backend": {"service": {"name": "deltafi-docs-service", "port": {"number": 80}}}, "path": "/(docs.*)", "pathType": "Prefix"}, {"backend": {"service": {"name": "deltafi-grafana", "port": {"number": 3000}}}, "path": "/(visualization.*)", "pathType": "Prefix"}]}}`
  - spec.backend: `null`
- target: Service `deltafi-ui-service` in namespace `default` (namespace not stated, defaulted), file `charts_deltafi`
- verdict: correct
- note: intent: yes

### 24. IngressBackend
Repository `Microservices~c4ab714b`
- source: Ingress `ingress-service` in namespace `default` (namespace not stated, defaulted)
  - spec.rules (first 400 characters): `[{"host": "ticketing.dev", "http": {"paths": [{"backend": {"service": {"name": "payments-srv", "port": {"number": 3000}}}, "path": "/api/payments/?(.*)", "pathType": "Prefix"}, {"backend": {"service": {"name": "auth-srv", "port": {"number": 3000}}}, "path": "/api/users/?(.*)", "pathType": "Prefix"}, {"backend": {"service": {"name": "tickets-srv", "port": {"number": 3000}}}, "path": "/api/tickets/?`
  - spec.rules, entry naming `payments-srv` (one of 1 entries): `{"host": "ticketing.dev", "http": {"paths": [{"backend": {"service": {"name": "payments-srv", "port": {"number": 3000}}}, "path": "/api/payments/?(.*)", "pathType": "Prefix"}, {"backend": {"service": {"name": "auth-srv", "port": {"number": 3000}}}, "path": "/api/users/?(.*)", "pathType": "Prefix"}, {"backend": {"service": {"name": "tickets-srv", "port": {"number": 3000}}}, "path": "/api/tickets/?(.*)", "pathType": "Prefix"}, {"backend": {"service": {"name": "orders-srv", "port": {"number": 3000}}}, "path": "/api/orders/?(.*)", "pathType": "Prefix"}, {"backend": {"service": {"name": "client-srv", "port": {"number": 3000}}}, "path": "/?(.*)", "pathType": "Prefix"}]}}`
  - spec.backend: `null`
- target: Service `payments-srv` in namespace `default` (namespace not stated, defaulted)
- verdict: correct
- note: intent: yes

## RoleBinding (1,818 resolved in this corpus)

### 25. RoleBinding
Repository `connected-vehicle-architecture`
- source: RoleBinding `tekton-triggers-binding` in namespace `default`, file `charts_hub_bobbycar-opt-dev-pipelines`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": "tekton-triggers-minimal"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "tekton-triggers-sa", "namespace": "default"}]`
- target: Role `tekton-triggers-minimal` in namespace `default`, file `charts_hub_bobbycar-opt-dev-pipelines`
- target: ServiceAccount `tekton-triggers-sa` in namespace `default`, file `charts_hub_bobbycar-opt-dev-pipelines`
- verdict: correct
- note: intent: yes

### 26. RoleBinding
Repository `truenas-csp`
- source: RoleBinding `hpe-csi-resizer-role-cfg` in namespace `default`, file `helm_charts_truenas-csp`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": "hpe-external-resizer-cfg"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "hpe-csi-controller-sa", "namespace": "default"}]`
- target: Role `hpe-external-resizer-cfg` in namespace `default`, file `helm_charts_truenas-csp`
- target: ServiceAccount `hpe-csi-controller-sa` in namespace `default`, file `helm_charts_truenas-csp`
- verdict: correct
- note: intent: yes

### 27. RoleBinding
Repository `spiffe-helm-charts-hardened`
- source: RoleBinding `release-name-spiffe-oidc-discovery-provider-pre-delete` in namespace `default`, file `charts_spire`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": "release-name-spiffe-oidc-discovery-provider-pre-delete"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "release-name-spiffe-oidc-discovery-provider-pre-delete", "namespace": "default"}]`
- target: Role `release-name-spiffe-oidc-discovery-provider-pre-delete` in namespace `default`, file `charts_spire`
- target: ServiceAccount `release-name-spiffe-oidc-discovery-provider-pre-delete` in namespace `default`, file `charts_spire`
- verdict: correct
- note: intent: yes

### 28. RoleBinding
Repository `alluxio`
- source: RoleBinding `alluxio-monitor-prometheus` in namespace `default` (namespace not stated, defaulted), file `integration_kubernetes_helm-chart_monitor`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": "alluxio-monitor-prometheus"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "alluxio-monitor-prometheus"}]`
- target: Role `alluxio-monitor-prometheus` in namespace `default` (namespace not stated, defaulted), file `integration_kubernetes_helm-chart_monitor`
- target: ServiceAccount `alluxio-monitor-prometheus` in namespace `default` (namespace not stated, defaulted), file `integration_kubernetes_helm-chart_monitor`
- verdict: correct
- note: intent: yes; ServiceAccount subject without namespace takes the RoleBinding's namespace

## ClusterRoleBinding (3,272 resolved in this corpus)

### 29. ClusterRoleBinding
Repository `cvat~b094a206`
- source: ClusterRoleBinding `release-name-traefik` in namespace `default` (namespace not stated, defaulted), file `helm-chart`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole", "name": "release-name-traefik"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "release-name-traefik", "namespace": "default"}]`
- target: ClusterRole `release-name-traefik` in namespace `default` (namespace not stated, defaulted), file `helm-chart`
- target: ServiceAccount `release-name-traefik` in namespace `default` (namespace not stated, defaulted), file `helm-chart`
- verdict: correct
- note: intent: yes; ClusterRole is cluster-scoped, the 'default' namespace shown is only a placeholder

### 30. ClusterRoleBinding
Repository `O-RAN-Intent-MANO-for-Network-Slicing`
- source: ClusterRoleBinding `release-name-grafana-clusterrolebinding` in namespace `default` (namespace not stated, defaulted), file `adapters_vnf-operator_deployment_helm-charts_oran-mano`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole", "name": "release-name-grafana-clusterrole"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "release-name-grafana", "namespace": "default"}]`
- target: ClusterRole `release-name-grafana-clusterrole` in namespace `default` (namespace not stated, defaulted), file `adapters_vnf-operator_deployment_helm-charts_oran-mano`
- target: ServiceAccount `release-name-grafana` in namespace `default`, file `adapters_vnf-operator_deployment_helm-charts_oran-mano`
- verdict: correct
- note: intent: yes; ClusterRole is cluster-scoped, the 'default' namespace shown is only a placeholder

### 31. ClusterRoleBinding
Repository `shipper-kubesphere`
- source: ClusterRoleBinding `tekton-events-controller-cluster-access` in namespace `default` (namespace not stated, defaulted), file `shipper`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole", "name": "tekton-events-controller-cluster-access"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "tekton-events-controller", "namespace": "tekton-pipelines"}]`
- target: ClusterRole `tekton-events-controller-cluster-access` in namespace `default` (namespace not stated, defaulted), file `shipper`
- target: ServiceAccount `tekton-events-controller` in namespace `tekton-pipelines`, file `shipper`
- verdict: correct
- note: intent: yes; ClusterRole is cluster-scoped, the 'default' namespace shown is only a placeholder

### 32. ClusterRoleBinding
Repository `helmrepo-supporting-tools`
- source: ClusterRoleBinding `release-name-argocd-server` in namespace `default` (namespace not stated, defaulted), file `charts_argo-cd`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole", "name": "release-name-argocd-server"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "argocd-server", "namespace": "default"}]`
- target: ClusterRole `release-name-argocd-server` in namespace `default` (namespace not stated, defaulted), file `charts_argo-cd`
- target: ServiceAccount `argocd-server` in namespace `default`, file `charts_argo-cd`
- verdict: correct
- note: intent: yes; ClusterRole is cluster-scoped, the 'default' namespace shown is only a placeholder

## SchemaConformance (132 resolved in this corpus)

### 33. SchemaConformance
Repository `hongbomiao.com`
- source: KafkaConnector `hm-dummy-log-elasticsearch-sink-kafka-connector` in namespace `hm-kafka`, file `kubernetes`
  - apiVersion: `"kafka.strimzi.io/v1beta2"`
- target: CustomResourceDefinition `kafkaconnectors.kafka.strimzi.io` in namespace `default` (namespace not stated, defaulted), file `kubernetes`
  - spec.group: `"kafka.strimzi.io"`
  - spec.names.kind: `"KafkaConnector"`
- verdict: correct
- note: intent: yes; the repository's CRD serves v1beta2

### 34. SchemaConformance
Repository `installer~b67b8bdc`
- source: Menu `management-operation-audit` in namespace `default` (namespace not stated, defaulted), file `u4a-component`
  - apiVersion: `"component.t7d.io/v1beta1"`
- target: CustomResourceDefinition `menus.component.t7d.io` in namespace `default` (namespace not stated, defaulted), file `u4a-component`
  - spec.group: `"component.t7d.io"`
  - spec.names.kind: `"Menu"`
- verdict: correct
- note: intent: yes; CRD serves v1beta1

### 35. SchemaConformance
Repository `charts-dev`
- source: ScaledObject `compliance-quick-worker-scaled-object` in namespace `default`, file `opencomply`
  - apiVersion: `"keda.sh/v1alpha1"`
- target: CustomResourceDefinition `scaledobjects.keda.sh` in namespace `default` (namespace not stated, defaulted), file `opencomply`
  - spec.group: `"keda.sh"`
  - spec.names.kind: `"ScaledObject"`
- verdict: correct
- note: intent: yes; CRD serves v1alpha1

### 36. SchemaConformance
Repository `argocd~fefec740`
- source: CronTab `release-name-inst` in namespace `default` (namespace not stated, defaulted), file `test_e2e_testdata_helm-crd`
  - apiVersion: `"stable.example.com/v1"`
- target: CustomResourceDefinition `crontabs.stable.example.com` in namespace `default` (namespace not stated, defaulted), file `test_e2e_testdata_helm-crd`
  - spec.group: `"stable.example.com"`
  - spec.names.kind: `"CronTab"`
- verdict: correct
- note: intent: yes; test chart that ships its own CRD

## SourceReference (47 resolved in this corpus)

### 37. SourceReference
Repository `test-bigbang`
- source: HelmRelease `neuvector` in namespace `default`, file `chart`
  - spec.chart.spec.sourceRef: `{"kind": "GitRepository", "name": "neuvector", "namespace": "default"}`
- target: GitRepository `neuvector` in namespace `default`, file `chart`
- verdict: correct
- note: intent: yes

### 38. SourceReference
Repository `teutonet-helm-charts`
- source: HelmRelease `flux-podmonitor` in namespace `default`, file `charts_base-cluster`
  - spec.chart.spec.sourceRef: `{"kind": "HelmRepository", "name": "cetic", "namespace": "default"}`
- target: HelmRepository `cetic` in namespace `default`, file `charts_base-cluster`
- verdict: correct
- note: intent: yes

### 39. SourceReference
Repository `test-bigbang`
- source: HelmRelease `istiod` in namespace `default`, file `chart`
  - spec.chart.spec.sourceRef: `{"kind": "GitRepository", "name": "istiod", "namespace": "default"}`
- target: GitRepository `istiod` in namespace `default`, file `chart`
- verdict: correct
- note: intent: yes

### 40. SourceReference
Repository `bigbang`
- source: HelmRelease `kiali` in namespace `default`, file `chart`
  - spec.chart.spec.sourceRef: `{"kind": "GitRepository", "name": "kiali", "namespace": "default"}`
- target: GitRepository `kiali` in namespace `default`, file `chart`
- verdict: correct
- note: intent: yes

## Namespace assumption, all resolved relators

| class | resolved | neither manifest states a namespace |
|---|---:|---:|
| ServiceRouting | 13,357 | 7,028 (52.6%) |
| NetworkPolicyScope | 701 | 122 (17.4%) |
| IdentityAssignment | 6,726 | 2,371 (35.3%) |
| VolumeMount | 6,938 | 2,938 (42.3%) |
| EnvReference | 1,478 | 864 (58.5%) |
| IngressBackend | 1,011 | 661 (65.4%) |
| RoleBinding | 1,818 | 331 (18.2%) |
| ClusterRoleBinding | 3,272 | 589 (18.0%) |
| SourceReference | 47 | 5 (10.6%) |
| all | 35,348 | 14,909 (42.2%) |
