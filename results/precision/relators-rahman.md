# Relator precision sample: rahman

Seed 20261207, at most 3 resolved relators per class. For each item, check that the target is the object the reference means, and fill in the verdict.

## ServiceRouting (384 resolved in this corpus)

### 1. ServiceRouting
Repository `rahman/github/aditya43/microservices-applications`
- source: Service `event-bus-svc` in namespace `default` (namespace not stated, defaulted), file `03-Kubernetes-Basic-Microservices-App/k8s/event-bus-srv-ClusterIP.yaml`
  - spec.selector: `{"app": "event-bus"}`
- target: Deployment `event-bus-depl` in namespace `default` (namespace not stated, defaulted), file `03-Kubernetes-Basic-Microservices-App/k8s/event-bus-depl.yaml`
  - pod labels: `{"app": "event-bus"}`
- verdict: correct
- note:

### 2. ServiceRouting
Repository `rahman/github/xmlking/micro-apps`
- source: Service `postgres-headless` in namespace `default` (namespace not stated, defaulted), file `config/base/postgres/service-headless.yaml`
  - spec.selector: `{"app": "postgres"}`
- target: StatefulSet `postgres` in namespace `default` (namespace not stated, defaulted), file `config/base/postgres/statefulset.yaml`
  - pod labels: `{"app": "postgres"}`
- verdict: correct
- note:

### 3. ServiceRouting
Repository `rahman/gitlab/call518/OpenStack-on-Kubernetes`
- source: Service `rabbitmq` in namespace `default` (namespace not stated, defaulted), declared in 4 files: `src-newton/rabbitmq.yaml`, `src-ocata/rabbitmq.yaml`, `src-pike/rabbitmq.yaml`, `src-queens/rabbitmq.yaml`
  - spec.selector: `{"app": "rabbitmq"}`
- target: StatefulSet `rabbitmq` in namespace `default` (namespace not stated, defaulted), declared in 4 files: `src-newton/rabbitmq.yaml`, `src-ocata/rabbitmq.yaml`, `src-pike/rabbitmq.yaml`, `src-queens/rabbitmq.yaml`
  - pod labels: `{"app": "rabbitmq"}`
- verdict: correct
- note:

## IdentityAssignment (79 resolved in this corpus)

### 4. IdentityAssignment
Repository `rahman/github/kubernetes-native-testbed/kubernetes-native-testbed`
- source: Deployment `kubedb-operator` in namespace `infra`, file `manifests/infra/kubedb/kubedb.yaml`
  - serviceAccountName: `"kubedb-operator"`
- target: ServiceAccount `kubedb-operator` in namespace `infra`, file `manifests/infra/kubedb/kubedb.yaml`
- verdict: correct
- note:

### 5. IdentityAssignment
Repository `rahman/github/kubernetes-native-testbed/kubernetes-native-testbed`
- source: Deployment `order-db-discovery` in namespace `order`, file `manifests/order/db.yaml`
  - serviceAccountName: `"order-db-discovery"`
- target: ServiceAccount `order-db-discovery` in namespace `order`, file `manifests/order/db.yaml`
- verdict: correct
- note:

### 6. IdentityAssignment
Repository `rahman/github/kubernetes-native-testbed/kubernetes-native-testbed`
- source: StatefulSet `loki` in namespace `monitoring`, file `manifests/infra/loki/loki.yaml`
  - serviceAccountName: `"loki"`
- target: ServiceAccount `loki` in namespace `monitoring`, file `manifests/infra/loki/loki.yaml`
- verdict: correct
- note:

## VolumeMount (118 resolved in this corpus)

### 7. VolumeMount
Repository `rahman/github/kubernetes-native-testbed/kubernetes-native-testbed`
- source: Deployment `grafana` in namespace `monitoring`, file `manifests/infra/prometheus-operator/instance.yaml`
  - volumes (first 400 characters): `[{"name": "grafana-datasources", "secret": {"secretName": "grafana-datasources"}}, {"configMap": {"name": "grafana-dashboards"}, "name": "grafana-dashboards"}, {"configMap": {"name": "grafana-dashboard-apiserver"}, "name": "grafana-dashboard-apiserver"}, {"configMap": {"name": "grafana-dashboard-cluster-total"}, "name": "grafana-dashboard-cluster-total"}, {"configMap": {"name": "grafana-dashboard-`
  - volumes, entry naming `grafana-dashboard-node-rsrc-use` (one of 26 entries): `{"configMap": {"name": "grafana-dashboard-node-rsrc-use"}, "name": "grafana-dashboard-node-rsrc-use"}`
- target: ConfigMap `grafana-dashboard-node-rsrc-use` in namespace `monitoring`, file `manifests/infra/prometheus-operator/instance.yaml`
- verdict: correct / wrong / unclear
- note:

### 8. VolumeMount
Repository `rahman/github/kubernetes-native-testbed/kubernetes-native-testbed`
- source: Deployment `registry-harbor-registry` in namespace `default` (namespace not stated, defaulted), file `manifests/infra/harbor/harbor.yaml`
  - volumes: `[{"name": "registry-root-certificate", "secret": {"secretName": "registry-harbor-core"}}, {"name": "registry-config", "configMap": {"name": "registry-harbor-registry"}}]`
- target: Secret `registry-harbor-core` in namespace `default` (namespace not stated, defaulted), file `manifests/infra/harbor/harbor.yaml`
- verdict: correct / wrong / unclear
- note:

### 9. VolumeMount
Repository `rahman/github/kubernetes-native-testbed/kubernetes-native-testbed`
- source: Deployment `registry-harbor-core` in namespace `default` (namespace not stated, defaulted), file `manifests/infra/harbor/harbor.yaml`
  - volumes (first 400 characters): `[{"name": "config", "configMap": {"name": "registry-harbor-core", "items": [{"key": "app.conf", "path": "app.conf"}]}}, {"name": "secret-key", "secret": {"secretName": "registry-harbor-core", "items": [{"key": "secretKey", "path": "key"}]}}, {"name": "token-service-private-key", "secret": {"secretName": "registry-harbor-core"}}, {"name": "ca-download", "secret": {"secretName": "registry-harbor-ngi`
  - volumes, entry naming `registry-harbor-nginx` (one of 4 entries): `{"name": "ca-download", "secret": {"secretName": "registry-harbor-nginx"}}`
- target: Secret `registry-harbor-nginx` in namespace `default` (namespace not stated, defaulted), file `manifests/infra/harbor/harbor.yaml`
- verdict: correct / wrong / unclear
- note:

## EnvReference (32 resolved in this corpus)

### 10. EnvReference
Repository `rahman/github/kubernetes-native-testbed/kubernetes-native-testbed`
- source: StatefulSet `registry-harbor-database` in namespace `default` (namespace not stated, defaulted), file `manifests/infra/harbor/harbor.yaml`
  - envFrom: `[{"secretRef": {"name": "registry-harbor-database"}}]`
- target: Secret `registry-harbor-database` in namespace `default` (namespace not stated, defaulted), file `manifests/infra/harbor/harbor.yaml`
- verdict: correct / wrong / unclear
- note:

### 11. EnvReference
Repository `rahman/gitlab/call518/OpenStack-on-Kubernetes`
- source: StatefulSet `glance` in namespace `default` (namespace not stated, defaulted), declared in 4 files: `src-newton/glance.yaml`, `src-ocata/glance.yaml`, `src-pike/glance.yaml`, `src-queens/glance.yaml`
  - envFrom: `[{"configMapRef": {"name": "env-common"}}]`
- target: ConfigMap `env-common` in namespace `default` (namespace not stated, defaulted), declared in 4 files: `src-newton/configMap-env-common.yaml`, `src-ocata/configMap-env-common.yaml`, `src-pike/configMap-env-common.yaml`, `src-queens/configMap-env-common.yaml`
- verdict: correct / wrong / unclear
- note:

### 12. EnvReference
Repository `rahman/github/vany0114/microservices-dotnetcore-docker-sf-k8s`
- source: Deployment `frontend` in namespace `default` (namespace not stated, defaulted), declared in 2 files: `deploy/k8s/gke/website/website-deployment-with-proxy.yaml`, `deploy/k8s/gke/website/website-deployment.yaml`
  - envFrom: `[{"configMapRef": {"name": "env-config"}}]`
- target: ConfigMap `env-config` in namespace `default` (namespace not stated, defaulted), declared in 2 files: `deploy/k8s/gke/env-config.yaml`, `deploy/k8s/local/env-config.yaml`
- verdict: correct / wrong / unclear
- note:

## IngressBackend (4 resolved in this corpus)

### 13. IngressBackend
Repository `rahman/github/patrikduch/netcore-microservices`
- source: Ingress `hello-world-ingress-static` in namespace `ingress-basic`, declared in 3 files: `deployment/aks/examples/ingress-controller/test-ingress.yaml`, `deployment/aks/examples/ingress-controller/with-cors/Test-ingress.yaml`, `deployment/aks/examples/ingress-controller/without-cors/Test-Ingress.yaml`
  - spec.rules: `[{"http": {"paths": [{"path": "/static(/|$)(.*)", "pathType": "Prefix", "backend": {"service": {"name": "aks-helloworld-one", "port": {"number": 80}}}}]}}]`
  - spec.backend: `null`
- target: Service `aks-helloworld-one` in namespace `ingress-basic`, declared in 2 files: `deployment/aks/examples/ingress-controller/without-cors/Test.yaml`, `deployment/aks/examples/services/ingress-controller/without-cors/Test.yaml`
- verdict: correct / wrong / unclear
- note:

### 14. IngressBackend
Repository `rahman/github/patrikduch/netcore-microservices`
- source: Ingress `hello-world-ingress` in namespace `ingress-basic`, declared in 2 files: `deployment/aks/examples/ingress-controller/with-cors/Test-ingress.yaml`, `deployment/aks/examples/ingress-controller/without-cors/Test-Ingress.yaml`
  - spec.rules: `[{"http": {"paths": [{"path": "/(.*)", "pathType": "Prefix", "backend": {"service": {"name": "aks-helloworld-one", "port": {"number": 80}}}}]}}]`
  - spec.backend: `null`
- target: Service `aks-helloworld-one` in namespace `ingress-basic`, declared in 2 files: `deployment/aks/examples/ingress-controller/without-cors/Test.yaml`, `deployment/aks/examples/services/ingress-controller/without-cors/Test.yaml`
- verdict: correct / wrong / unclear
- note:

### 15. IngressBackend
Repository `rahman/github/dotnet/tye`
- source: Ingress `ingress` in namespace `default` (namespace not stated, defaulted), declared in 2 files: `test/E2ETest/testassets/generate/apps-with-ingress.1.18.yaml`, `test/E2ETest/testassets/generate/apps-with-ingress.1.19.yaml`
  - spec.rules (first 400 characters): `[{"http": {"paths": [{"backend": {"serviceName": "appa", "servicePort": 80}, "path": "/A(/|$)(.*)"}, {"backend": {"serviceName": "appb", "servicePort": 80}, "path": "/B(/|$)(.*)"}]}}, {"host": "a.example.com", "http": {"paths": [{"backend": {"serviceName": "appa", "servicePort": 80}, "path": "/()(.*)"}]}}, {"host": "b.example.com", "http": {"paths": [{"backend": {"serviceName": "appb", "servicePor`
  - spec.rules, entry naming `appa` (one of 3 entries): `{"http": {"paths": [{"backend": {"serviceName": "appa", "servicePort": 80}, "path": "/A(/|$)(.*)"}, {"backend": {"serviceName": "appb", "servicePort": 80}, "path": "/B(/|$)(.*)"}]}}`
  - spec.rules, entry naming `appa` (one of 3 entries): `{"host": "a.example.com", "http": {"paths": [{"backend": {"serviceName": "appa", "servicePort": 80}, "path": "/()(.*)"}]}}`
  - spec.backend: `null`
- target: Service `appa` in namespace `default` (namespace not stated, defaulted), declared in 2 files: `test/E2ETest/testassets/generate/apps-with-ingress.1.18.yaml`, `test/E2ETest/testassets/generate/apps-with-ingress.1.19.yaml`
- verdict: correct / wrong / unclear
- note:

## RoleBinding (31 resolved in this corpus)

### 16. RoleBinding
Repository `rahman/github/spring-cloud/spring-cloud-dataflow`
- source: RoleBinding `scdf-rb` in namespace `default` (namespace not stated, defaulted), declared in 2 files: `src/kubernetes/server/server-rolebinding.yaml`, `src/templates/kubernetes/server/server-rolebinding.yaml`
  - roleRef: `{"kind": "Role", "name": "scdf-role", "apiGroup": "rbac.authorization.k8s.io"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "scdf-sa"}]`
- target: Role `scdf-role` in namespace `default` (namespace not stated, defaulted), declared in 2 files: `src/kubernetes/server/server-roles.yaml`, `src/templates/kubernetes/server/server-roles.yaml`
- target: ServiceAccount `scdf-sa` in namespace `default` (namespace not stated, defaulted), declared in 2 files: `src/kubernetes/server/service-account.yaml`, `src/templates/kubernetes/server/service-account.yaml`
- verdict: correct / wrong / unclear
- note:

### 17. RoleBinding
Repository `rahman/github/kubernetes-native-testbed/kubernetes-native-testbed`
- source: RoleBinding `loki` in namespace `monitoring`, file `manifests/infra/loki/loki.yaml`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": "loki"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "loki"}]`
- target: Role `loki` in namespace `monitoring`, file `manifests/infra/loki/loki.yaml`
- target: ServiceAccount `loki` in namespace `monitoring`, file `manifests/infra/loki/loki.yaml`
- verdict: correct / wrong / unclear
- note:

### 18. RoleBinding
Repository `rahman/github/patrikduch/netcore-microservices`
- source: RoleBinding `ingress-nginx` in namespace `ingress-nginx`, file `deployment/aks/extensions/ingress-setup.yaml`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": "ingress-nginx"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "ingress-nginx", "namespace": "ingress-nginx"}]`
- target: Role `ingress-nginx` in namespace `ingress-nginx`, file `deployment/aks/extensions/ingress-setup.yaml`
- target: ServiceAccount `ingress-nginx` in namespace `ingress-nginx`, file `deployment/aks/extensions/ingress-setup.yaml`
- verdict: correct / wrong / unclear
- note:

## ClusterRoleBinding (37 resolved in this corpus)

### 19. ClusterRoleBinding
Repository `rahman/github/kubernetes-native-testbed/kubernetes-native-testbed`
- source: ClusterRoleBinding `node-exporter` in namespace `default` (namespace not stated, defaulted), file `manifests/infra/prometheus-operator/instance.yaml`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole", "name": "node-exporter"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "node-exporter", "namespace": "monitoring"}]`
- target: ClusterRole `node-exporter` in namespace `default` (namespace not stated, defaulted), file `manifests/infra/prometheus-operator/instance.yaml`
- target: ServiceAccount `node-exporter` in namespace `monitoring`, file `manifests/infra/prometheus-operator/instance.yaml`
- verdict: correct / wrong / unclear
- note:

### 20. ClusterRoleBinding
Repository `rahman/github/kubernetes-native-testbed/kubernetes-native-testbed`
- source: ClusterRoleBinding `prometheus-k8s` in namespace `default` (namespace not stated, defaulted), file `manifests/infra/prometheus-operator/instance.yaml`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole", "name": "prometheus-k8s"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "prometheus-k8s", "namespace": "monitoring"}]`
- target: ClusterRole `prometheus-k8s` in namespace `default` (namespace not stated, defaulted), file `manifests/infra/prometheus-operator/instance.yaml`
- target: ServiceAccount `prometheus-k8s` in namespace `monitoring`, file `manifests/infra/prometheus-operator/instance.yaml`
- verdict: correct / wrong / unclear
- note:

### 21. ClusterRoleBinding
Repository `rahman/github/agxp/CloudFlix`
- source: ClusterRoleBinding `prometheus` in namespace `default` (namespace not stated, defaulted), declared in 2 files: `monitor/kubernetes-prometheus/manifests-all.yaml`, `monitor/kubernetes-prometheus/manifests/prometheus/rbac.yaml`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole", "name": "prometheus"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "prometheus-k8s", "namespace": "monitoring"}]`
- target: ClusterRole `prometheus` in namespace `default` (namespace not stated, defaulted), declared in 2 files: `monitor/kubernetes-prometheus/manifests-all.yaml`, `monitor/kubernetes-prometheus/manifests/prometheus/rbac.yaml`
- target: ServiceAccount `prometheus-k8s` in namespace `monitoring`, declared in 2 files: `monitor/kubernetes-prometheus/manifests-all.yaml`, `monitor/kubernetes-prometheus/manifests/prometheus/rbac.yaml`
- verdict: correct / wrong / unclear
- note:

## Namespace assumption, all resolved relators

| class | resolved | neither manifest states a namespace |
|---|---:|---:|
| ServiceRouting | 384 | 288 (75.0%) |
| IdentityAssignment | 79 | 21 (26.6%) |
| VolumeMount | 118 | 58 (49.2%) |
| EnvReference | 32 | 30 (93.8%) |
| IngressBackend | 4 | 2 (50.0%) |
| RoleBinding | 31 | 2 (6.5%) |
| ClusterRoleBinding | 37 | 6 (16.2%) |
| all | 685 | 407 (59.4%) |
