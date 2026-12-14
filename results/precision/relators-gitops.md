# Relator precision sample: gitops

Seed 20261207, at most 3 resolved relators per class. For each item, check that the target is the object the reference means, and fill in the verdict.

## ServiceRouting (479 resolved in this corpus)

### 1. ServiceRouting
Repository `gitops/Pradumnasaraf/DevOps`
- source: Service `nginx-gateway-service` in namespace `default` (namespace not stated, defaulted), file `docs/kubernetes/k8s-resources-type/gatewayapi/service.yaml`
  - spec.selector: `{"app": "nginx-app"}`
- target: Deployment `shared-pvc-kind` in namespace `default` (namespace not stated, defaulted), file `docs/kubernetes/k8s-resources-type/persistentvolume/kind/deployment.yaml`
  - pod labels: `{"app": "nginx-app"}`
- verdict: correct
- note: intent no

### 2. ServiceRouting
Repository `gitops/AhmadRafiee/DevOps_Certification`
- source: Service `mecan-service-clusterip` in namespace `default` (namespace not stated, defaulted), file `kubernetes/manifests/07.network/01.service-clusterip.yml`
  - spec.selector: `{"app": "mecan-sample-app"}`
- target: Pod `mecan-sample-app-pod` in namespace `default` (namespace not stated, defaulted), file `kubernetes/manifests/01.pod/01.simple-pod.yml`
  - pod labels: `{"app": "mecan-sample-app"}`
- verdict: correct
- note: intent no

### 3. ServiceRouting
Repository `gitops/skyhook-io/radar`
- source: Service `ondelete-stateful` in namespace `demo-rollouts`, file `scripts/rollouts-demo/80-rollout-visibility.yaml`
  - spec.selector: `{"app": "ondelete-stateful"}`
- target: StatefulSet `ondelete-stateful` in namespace `demo-rollouts`, file `scripts/rollouts-demo/80-rollout-visibility.yaml`
  - pod labels: `{"app": "ondelete-stateful", "app.kubernetes.io/name": "rollout-visibility", "app.kubernetes.io/part-of": "rollout-visibility"}`
- verdict: correct
- note: intent no

## NetworkPolicyScope (33 resolved in this corpus)

### 4. NetworkPolicyScope
Repository `gitops/argoproj/argo-cd`
- source: NetworkPolicy `argocd-redis-ha-proxy-network-policy` in namespace `default` (namespace not stated, defaulted), declared in 3 files: `manifests/ha/base/redis-ha/argocd-redis-ha-proxy-network-policy.yaml`, `manifests/ha/namespace-install-with-hydrator.yaml`, `manifests/ha/namespace-install.yaml`
  - spec.podSelector: `{"matchLabels": {"app.kubernetes.io/name": "argocd-redis-ha-haproxy"}}`
- target: Deployment `argocd-redis-ha-haproxy` in namespace `default` (namespace not stated, defaulted), declared in 2 files: `manifests/ha/namespace-install-with-hydrator.yaml`, `manifests/ha/namespace-install.yaml`
  - pod labels: `{"app.kubernetes.io/name": "argocd-redis-ha-haproxy"}`
- verdict: correct
- note: correct

### 5. NetworkPolicyScope
Repository `gitops/controlplaneio-fluxcd/flux-operator`
- source: NetworkPolicy `allow-webhooks` in namespace `default` (namespace not stated, defaulted), declared in 30 files: `config/data/flux/v2.2.3/policies.yaml`, `config/data/flux/v2.3.0/policies.yaml`, `config/data/flux/v2.4.0/policies.yaml`, `config/data/flux/v2.5.0/policies.yaml`, `config/data/flux/v2.5.1/policies.yaml`, `config/data/flux/v2.6.0/policies.yaml`, `config/data/flux/v2.6.1/policies.yaml`, `config/data/flux/v2.6.2/policies.yaml`, `config/data/flux/v2.6.3/policies.yaml`, `config/data/flux/v2.6.4/policies.yaml`, `config/data/flux/v2.7.0/policies.yaml`, `config/data/flux/v2.7.1/policies.yaml`, `config/data/flux/v2.7.2/policies.yaml`, `config/data/flux/v2.7.3/policies.yaml`, `config/data/flux/v2.7.4/policies.yaml`, `config/data/flux/v2.7.5/policies.yaml`, `config/data/flux/v2.8.0/policies.yaml`, `config/data/flux/v2.8.1/policies.yaml`, `config/data/flux/v2.8.2/policies.yaml`, `config/data/flux/v2.8.3/policies.yaml`, `config/data/flux/v2.8.5/policies.yaml`, `config/data/flux/v2.8.6/policies.yaml`, `config/data/flux/v2.8.7/policies.yaml`, `config/data/flux/v2.8.8/policies.yaml`, `config/data/flux/v2.9.0/policies.yaml`, `config/data/flux/v2.9.1/policies.yaml`, `config/data/flux/v2.9.2/policies.yaml`, `config/data/flux/v2.9.3/policies.yaml`, `config/data/flux/v2.9.4/policies.yaml`, `config/data/flux/v2.9.5/policies.yaml`
  - spec.podSelector: `{"matchLabels": {"app": "notification-controller"}}`
- target: Deployment `notification-controller` in namespace `default` (namespace not stated, defaulted), declared in 30 files: `config/data/flux/v2.2.3/notification-controller.yaml`, `config/data/flux/v2.3.0/notification-controller.yaml`, `config/data/flux/v2.4.0/notification-controller.yaml`, `config/data/flux/v2.5.0/notification-controller.yaml`, `config/data/flux/v2.5.1/notification-controller.yaml`, `config/data/flux/v2.6.0/notification-controller.yaml`, `config/data/flux/v2.6.1/notification-controller.yaml`, `config/data/flux/v2.6.2/notification-controller.yaml`, `config/data/flux/v2.6.3/notification-controller.yaml`, `config/data/flux/v2.6.4/notification-controller.yaml`, `config/data/flux/v2.7.0/notification-controller.yaml`, `config/data/flux/v2.7.1/notification-controller.yaml`, `config/data/flux/v2.7.2/notification-controller.yaml`, `config/data/flux/v2.7.3/notification-controller.yaml`, `config/data/flux/v2.7.4/notification-controller.yaml`, `config/data/flux/v2.7.5/notification-controller.yaml`, `config/data/flux/v2.8.0/notification-controller.yaml`, `config/data/flux/v2.8.1/notification-controller.yaml`, `config/data/flux/v2.8.2/notification-controller.yaml`, `config/data/flux/v2.8.3/notification-controller.yaml`, `config/data/flux/v2.8.5/notification-controller.yaml`, `config/data/flux/v2.8.6/notification-controller.yaml`, `config/data/flux/v2.8.7/notification-controller.yaml`, `config/data/flux/v2.8.8/notification-controller.yaml`, `config/data/flux/v2.9.0/notification-controller.yaml`, `config/data/flux/v2.9.1/notification-controller.yaml`, `config/data/flux/v2.9.2/notification-controller.yaml`, `config/data/flux/v2.9.3/notification-controller.yaml`, `config/data/flux/v2.9.4/notification-controller.yaml`, `config/data/flux/v2.9.5/notification-controller.yaml`
  - pod labels: `{"app": "notification-controller"}`
- verdict: correct
- note: correct

### 6. NetworkPolicyScope
Repository `gitops/carvel-dev/kapp`
- source: NetworkPolicy `ingressgateway-network-policy-pilot` in namespace `istio-system`, declared in 2 files: `examples/cf-for-k8s-v0.2.0-custom/config.yml`, `pkg/kapp/diffgraph/assets/cf-for-k8s.yml`
  - spec.podSelector: `{"matchLabels": {"app": "istio-ingressgateway"}}`
- target: DaemonSet `istio-ingressgateway` in namespace `istio-system`, declared in 2 files: `examples/cf-for-k8s-v0.2.0-custom/config.yml`, `pkg/kapp/diffgraph/assets/cf-for-k8s.yml`
  - pod labels: `{"app": "istio-ingressgateway", "chart": "gateways", "heritage": "Tiller", "istio": "ingressgateway", "release": "istio"}`
- verdict: correct
- note: intent: yes (same Istio bundle; selector matches the gateway pods)

## IdentityAssignment (223 resolved in this corpus)

### 7. IdentityAssignment
Repository `gitops/carvel-dev/kapp`
- source: Deployment `istio-pilot` in namespace `istio-system`, declared in 2 files: `examples/cf-for-k8s-v0.2.0-custom/config.yml`, `pkg/kapp/diffgraph/assets/cf-for-k8s.yml`
  - serviceAccountName: `"istio-pilot-service-account"`
- target: ServiceAccount `istio-pilot-service-account` in namespace `istio-system`, declared in 2 files: `examples/cf-for-k8s-v0.2.0-custom/config.yml`, `pkg/kapp/diffgraph/assets/cf-for-k8s.yml`
- verdict: correct
- note: intent: yes

### 8. IdentityAssignment
Repository `gitops/stefanprodan/podinfo`
- source: CronJob `backup-daily` in namespace `default` (namespace not stated, defaulted), file `deploy/bases/database/cronjob-backup-daily.yaml`
  - serviceAccountName: `"database"`
- target: ServiceAccount `database` in namespace `default` (namespace not stated, defaulted), file `deploy/bases/database/serviceaccount.yaml`
- verdict: correct
- note: intent: yes (same base folder)

### 9. IdentityAssignment
Repository `gitops/argoproj/argo-cd`
- source: Deployment `argocd-server` in namespace `default` (namespace not stated, defaulted), declared in 8 files: `examples/known-hosts/argocd-known-hosts-mounts.yaml`, `manifests/base/server/argocd-server-deployment.yaml`, `manifests/ha/base/controller-deployment/argocd-server-deployment.yaml`, `manifests/ha/base/overlays/argocd-server-deployment.yaml`, `manifests/ha/namespace-install-with-hydrator.yaml`, `manifests/ha/namespace-install.yaml`, `manifests/namespace-install-with-hydrator.yaml`, `manifests/namespace-install.yaml`
  - serviceAccountName: `"argocd-server"`
- target: ServiceAccount `argocd-server` in namespace `default` (namespace not stated, defaulted), declared in 5 files: `manifests/base/server/argocd-server-sa.yaml`, `manifests/ha/namespace-install-with-hydrator.yaml`, `manifests/ha/namespace-install.yaml`, `manifests/namespace-install-with-hydrator.yaml`, `manifests/namespace-install.yaml`
- verdict: correct
- note: intent: yes

## VolumeMount (186 resolved in this corpus)

### 10. VolumeMount
Repository `gitops/argoproj/argo-cd`
- source: StatefulSet `argocd-redis-ha-server` in namespace `argocd`, file `manifests/ha/base/redis-ha/chart/upstream.yaml`
  - volumes: `[{"name": "config", "configMap": {"name": "argocd-redis-ha-configmap"}}, {"name": "health", "configMap": {"name": "argocd-redis-ha-health-configmap", "defaultMode": 493}}]`
- target: ConfigMap `argocd-redis-ha-configmap` in namespace `argocd`, file `manifests/ha/base/redis-ha/chart/upstream.yaml`
- verdict: correct
- note: intent: yes (same chart output)

### 11. VolumeMount
Repository `gitops/xunholy/k8s-gitops`
- source: Job `cmangos-ptr-barber-migration` in namespace `game-servers`, file `kubernetes/apps/base/game-servers/cmangos-ptr/app/migrations/barber-migration-job.yaml`
  - volumes: `[{"name": "sql-scripts", "configMap": {"name": "cmangos-ptr-barber-migration-sql"}}]`
- target: ConfigMap `cmangos-ptr-barber-migration-sql` in namespace `game-servers`, file `kubernetes/apps/base/game-servers/cmangos-ptr/app/migrations/barber-migration-job.yaml`
- verdict: correct
- note: intent: yes (same file)

### 12. VolumeMount
Repository `gitops/xunholy/k8s-gitops`
- source: Job `cmangos-ptr-attunement-account-boost-migration` in namespace `game-servers`, file `kubernetes/apps/base/game-servers/cmangos-ptr/app/migrations/attunement-account-boost-migration-job.yaml`
  - volumes: `[{"name": "sql-scripts", "configMap": {"name": "cmangos-ptr-attunement-account-boost-migration-sql"}}]`
- target: ConfigMap `cmangos-ptr-attunement-account-boost-migration-sql` in namespace `game-servers`, file `kubernetes/apps/base/game-servers/cmangos-ptr/app/migrations/attunement-account-boost-migration-job.yaml`
- verdict: correct
- note: intent: yes (same file)

## EnvReference (17 resolved in this corpus)

### 13. EnvReference
Repository `gitops/ricsanfre/pi-cluster`
- source: Deployment `frontend-service` in namespace `default` (namespace not stated, defaulted), file `kubernetes/apps/e-commerce/frontend-service/base/deployment.yaml`
  - envFrom: `[{"configMapRef": {"name": "frontend-service-config"}}, {"secretRef": {"name": "frontend-service-secret"}}]`
- target: ConfigMap `frontend-service-config` in namespace `default` (namespace not stated, defaulted), file `kubernetes/apps/e-commerce/frontend-service/base/configmap.yaml`
- verdict: correct
- note: intent: yes (same base folder)

### 14. EnvReference
Repository `gitops/learning-cloud-native-go/myapp`
- source: DaemonSet `istio-cni-node` in namespace `istio-system`, file `k8s/platform/istio-ambient/istio-ambient-manifest.yaml`
  - envFrom: `[{"configMapRef": {"name": "istio-cni-config"}}]`
- target: ConfigMap `istio-cni-config` in namespace `istio-system`, file `k8s/platform/istio-ambient/istio-ambient-manifest.yaml`
- verdict: correct
- note: intent: yes (same file)

### 15. EnvReference
Repository `gitops/ricsanfre/pi-cluster`
- source: Deployment `cart-service` in namespace `default` (namespace not stated, defaulted), file `kubernetes/apps/e-commerce/cart-service/base/deployment.yaml`
  - envFrom: `[{"configMapRef": {"name": "cart-service-config"}}, {"secretRef": {"name": "cart-service-oauth-secret"}}]`
- target: ConfigMap `cart-service-config` in namespace `default` (namespace not stated, defaulted), file `kubernetes/apps/e-commerce/cart-service/base/configmap.yaml`
- verdict: correct
- note: intent: yes (same base folder)

## IngressBackend (49 resolved in this corpus)

### 16. IngressBackend
Repository `gitops/HariSekhon/Kubernetes-configs`
- source: Ingress `traefik-dashboard` in namespace `traefik`, file `traefik/base/dashboard-ingress.yaml`
  - spec.rules: `[{"host": "traefik.DOMAIN.COM", "http": {"paths": [{"path": "/", "pathType": "Prefix", "backend": {"service": {"name": "traefik-dashboard", "port": {"number": 9000}}}}]}}]`
  - spec.backend: `null`
- target: Service `traefik-dashboard` in namespace `traefik`, file `traefik/base/dashboard-service.yaml`
- verdict: correct
- note: intent: yes

### 17. IngressBackend
Repository `gitops/AhmadRafiee/DevOps_Certification`
- source: Ingress `result-ingress` in namespace `default` (namespace not stated, defaulted), file `kubernetes/scenario/voting-app/result.yaml`
  - spec.rules: `[{"host": "result.kube.mecan.ir", "http": {"paths": [{"backend": {"service": {"name": "result", "port": {"number": 8081}}}, "path": "/", "pathType": "Prefix"}]}}]`
  - spec.backend: `null`
- target: Service `result` in namespace `default` (namespace not stated, defaulted), file `kubernetes/scenario/voting-app/result.yaml`
- verdict: correct
- note: intent: yes (same file)

### 18. IngressBackend
Repository `gitops/argoproj/argo-rollouts`
- source: Ingress `dynamic-stable-scale-ingress` in namespace `default` (namespace not stated, defaulted), file `test/e2e/functional/canary-dynamic-stable-scale.yaml`
  - spec.rules: `[{"http": {"paths": [{"path": "/*", "pathType": "Prefix", "backend": {"service": {"name": "dynamic-stable-scale-root", "port": {"name": "use-annotation"}}}}]}}]`
  - spec.backend: `null`
- target: Service `dynamic-stable-scale-root` in namespace `default` (namespace not stated, defaulted), file `test/e2e/functional/canary-dynamic-stable-scale.yaml`
- verdict: correct
- note: intent: yes; ALB 'use-annotation' backend: the name is the rollout's rootService, which exists, but the ALB sends traffic on to the stable/canary Services

## RoleBinding (99 resolved in this corpus)

### 19. RoleBinding
Repository `gitops/argoproj/argo-cd`
- source: RoleBinding `argocd-applicationset-controller` in namespace `default` (namespace not stated, defaulted), declared in 7 files: `manifests/base/applicationset-controller/argocd-applicationset-controller-rolebinding.yaml`, `manifests/core-install-with-hydrator.yaml`, `manifests/core-install.yaml`, `manifests/ha/namespace-install-with-hydrator.yaml`, `manifests/ha/namespace-install.yaml`, `manifests/namespace-install-with-hydrator.yaml`, `manifests/namespace-install.yaml`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": "argocd-applicationset-controller"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "argocd-applicationset-controller"}]`
- target: Role `argocd-applicationset-controller` in namespace `default` (namespace not stated, defaulted), declared in 7 files: `manifests/base/applicationset-controller/argocd-applicationset-controller-role.yaml`, `manifests/core-install-with-hydrator.yaml`, `manifests/core-install.yaml`, `manifests/ha/namespace-install-with-hydrator.yaml`, `manifests/ha/namespace-install.yaml`, `manifests/namespace-install-with-hydrator.yaml`, `manifests/namespace-install.yaml`
- target: ServiceAccount `argocd-applicationset-controller` in namespace `default` (namespace not stated, defaulted), declared in 7 files: `manifests/base/applicationset-controller/argocd-applicationset-controller-sa.yaml`, `manifests/core-install-with-hydrator.yaml`, `manifests/core-install.yaml`, `manifests/ha/namespace-install-with-hydrator.yaml`, `manifests/ha/namespace-install.yaml`, `manifests/namespace-install-with-hydrator.yaml`, `manifests/namespace-install.yaml`
- verdict: correct
- note: intent: yes; ServiceAccount subject without namespace takes the RoleBinding's namespace

### 20. RoleBinding
Repository `gitops/sysnet4admin/_Book_k8sInfra`
- source: RoleBinding `config-watcher` in namespace `metallb-system`, declared in 2 files: `ch3/3.3.4/metallb.yaml`, `ch5/5.2.2/metallb.yaml`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": "config-watcher"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "controller"}, {"kind": "ServiceAccount", "name": "speaker"}]`
- target: Role `config-watcher` in namespace `metallb-system`, declared in 2 files: `ch3/3.3.4/metallb.yaml`, `ch5/5.2.2/metallb.yaml`
- target: ServiceAccount `speaker` in namespace `metallb-system`, declared in 2 files: `ch3/3.3.4/metallb.yaml`, `ch5/5.2.2/metallb.yaml`
- target: ServiceAccount `controller` in namespace `metallb-system`, declared in 2 files: `ch3/3.3.4/metallb.yaml`, `ch5/5.2.2/metallb.yaml`
- verdict: correct
- note: intent: yes (book chapters ch3 and ch5 hold the same MetalLB bundle, merged)

### 21. RoleBinding
Repository `gitops/kapicorp/kapitan`
- source: RoleBinding `minikube-nginx-helm-ingress-nginx` in namespace `minikube-nginx-helm`, declared in 2 files: `examples/kubernetes/compiled/minikube-nginx-helm/ingress-nginx/templates/controller-rolebinding.yaml`, `tests/test_kubernetes_compiled/minikube-nginx-helm/ingress-nginx/templates/controller-rolebinding.yaml`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "Role", "name": "minikube-nginx-helm-ingress-nginx"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "minikube-nginx-helm-ingress-nginx", "namespace": "minikube-nginx-helm"}]`
- target: Role `minikube-nginx-helm-ingress-nginx` in namespace `minikube-nginx-helm`, declared in 2 files: `examples/kubernetes/compiled/minikube-nginx-helm/ingress-nginx/templates/controller-role.yaml`, `tests/test_kubernetes_compiled/minikube-nginx-helm/ingress-nginx/templates/controller-role.yaml`
- target: ServiceAccount `minikube-nginx-helm-ingress-nginx` in namespace `minikube-nginx-helm`, declared in 2 files: `examples/kubernetes/compiled/minikube-nginx-helm/ingress-nginx/templates/controller-serviceaccount.yaml`, `tests/test_kubernetes_compiled/minikube-nginx-helm/ingress-nginx/templates/controller-serviceaccount.yaml`
- verdict: correct
- note: intent: yes (example and test copies of the same Helm output, merged)

## ClusterRoleBinding (151 resolved in this corpus)

### 22. ClusterRoleBinding
Repository `gitops/projectsveltos/addon-controller`
- source: ClusterRoleBinding `addon-controller-rolebinding-extra` in namespace `default` (namespace not stated, defaulted), file `manifest/manifest.yaml`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole", "name": "addon-controller-role-extra"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "addon-controller", "namespace": "projectsveltos"}]`
- target: ClusterRole `addon-controller-role-extra` in namespace `default` (namespace not stated, defaulted), file `manifest/manifest.yaml`
- target: ServiceAccount `addon-controller` in namespace `projectsveltos`, file `manifest/manifest.yaml`
- verdict: correct
- note: intent: yes (same file); ClusterRole is cluster-scoped, the 'default' namespace shown is only a placeholder

### 23. ClusterRoleBinding
Repository `gitops/bex-co/bex`
- source: ClusterRoleBinding `activator` in namespace `default` (namespace not stated, defaulted), file `lego/operator/config/activator/rolebinding.yaml`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole", "name": "activator"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "activator", "namespace": "bex-system"}]`
- target: ClusterRole `activator` in namespace `default` (namespace not stated, defaulted), file `lego/operator/config/activator/role.yaml`
- target: ServiceAccount `activator` in namespace `bex-system`, file `lego/operator/config/activator/serviceaccount.yaml`
- verdict: correct
- note: intent: yes

### 24. ClusterRoleBinding
Repository `gitops/gimlet-io/capacitor`
- source: ClusterRoleBinding `capacitor-next-preset-clusteradmin` in namespace `default` (namespace not stated, defaulted), declared in 2 files: `self-host/yaml/capacitor-next-agent/rbac-preset-clusteradmin.yaml`, `self-host/yaml/capacitor-next/rbac-preset-clusteradmin.yaml`
  - roleRef: `{"apiGroup": "rbac.authorization.k8s.io", "kind": "ClusterRole", "name": "capacitor-next-preset-clusteradmin"}`
  - subjects: `[{"kind": "ServiceAccount", "name": "capacitor-next-preset-clusteradmin", "namespace": "flux-system"}]`
- target: ClusterRole `capacitor-next-preset-clusteradmin` in namespace `default` (namespace not stated, defaulted), declared in 2 files: `self-host/yaml/capacitor-next-agent/rbac-preset-clusteradmin.yaml`, `self-host/yaml/capacitor-next/rbac-preset-clusteradmin.yaml`
- target: ServiceAccount `capacitor-next-preset-clusteradmin` in namespace `flux-system`, declared in 2 files: `self-host/yaml/capacitor-next-agent/rbac-preset-clusteradmin.yaml`, `self-host/yaml/capacitor-next/rbac-preset-clusteradmin.yaml`
- verdict: correct
- note: intent: yes (two copies of the same RBAC preset, merged)

## SchemaConformance (1,039 resolved in this corpus)

### 25. SchemaConformance
Repository `gitops/argoproj/argo-rollouts`
- source: Experiment `experiment-with-mr` in namespace `default` (namespace not stated, defaulted), file `test/e2e/functional/experiment-measurement-retention-analysis.yaml`
  - apiVersion: `"argoproj.io/v1alpha1"`
- target: CustomResourceDefinition `experiments.argoproj.io` in namespace `default` (namespace not stated, defaulted), file `manifests/crds/experiment-crd.yaml`
  - spec.group: `"argoproj.io"`
  - spec.names.kind: `"Experiment"`
- verdict: correct
- note: intent: yes; CRD serves v1alpha1

### 26. SchemaConformance
Repository `gitops/argoproj/argo-rollouts`
- source: Experiment `experiment-with-dry-run` in namespace `default` (namespace not stated, defaulted), file `test/e2e/functional/experiment-dry-run-analysis.yaml`
  - apiVersion: `"argoproj.io/v1alpha1"`
- target: CustomResourceDefinition `experiments.argoproj.io` in namespace `default` (namespace not stated, defaulted), file `manifests/crds/experiment-crd.yaml`
  - spec.group: `"argoproj.io"`
  - spec.names.kind: `"Experiment"`
- verdict: correct
- note: intent: yes; CRD serves v1alpha1

### 27. SchemaConformance
Repository `gitops/linode/apl-core`
- source: SealedSecret `obj-secrets` in namespace `apl-secrets`, file `tests/fixtures/env/manifests/namespaces/apl-secrets/sealedsecrets/obj-secrets.yaml`
  - apiVersion: `"bitnami.com/v1alpha1"`
- target: CustomResourceDefinition `sealedsecrets.bitnami.com` in namespace `default` (namespace not stated, defaulted), file `charts/sealed-secrets/crds/bitnami.com_sealedsecrets.yaml`
  - spec.group: `"bitnami.com"`
  - spec.names.kind: `"SealedSecret"`
- verdict: correct
- note: intent: yes; test fixture against the repo's own sealed-secrets chart, CRD serves v1alpha1

## SourceReference (544 resolved in this corpus)

### 28. SourceReference
Repository `gitops/ricsanfre/pi-cluster`
- source: Kustomization `metrics-server-app` in namespace `flux-system`, declared in 2 files: `kubernetes/clusters/dev/infra/metrics-server-app.yaml`, `kubernetes/clusters/prod/infra/metrics-server-app.yaml`
  - spec.sourceRef: `{"kind": "GitRepository", "name": "flux-system"}`
- target: GitRepository `flux-system` in namespace `flux-system`, file `kubernetes/clusters/dev/config/cluster.yaml`
- verdict: correct
- note: intent: partly; dev and prod copies merged, the GitRepository is declared only for dev (branch dev); prod's is created by flux bootstrap and is not in the repo

### 29. SourceReference
Repository `gitops/toboshii/home-ops`
- source: HelmRelease `ext-gateway` in namespace `ext-gateway`, file `cluster/apps/ext-gateway/helm-release.yaml`
  - spec.chart.spec.sourceRef: `{"kind": "HelmRepository", "name": "k8s-at-home-charts", "namespace": "flux-system"}`
- target: HelmRepository `k8s-at-home-charts` in namespace `flux-system`, file `cluster/charts/k8s-at-home-charts.yaml`
- verdict: correct
- note: intent: yes

### 30. SourceReference
Repository `gitops/toboshii/home-ops`
- source: HelmRelease `sabnzbd` in namespace `downloads`, file `cluster/apps/downloads/sabnzbd/helm-release.yaml`
  - spec.chart.spec.sourceRef: `{"kind": "HelmRepository", "name": "bjw-s-charts", "namespace": "flux-system"}`
- target: HelmRepository `bjw-s-charts` in namespace `flux-system`, file `cluster/charts/bjw-s-charts.yaml`
- verdict: correct
- note: intent: yes

## Namespace assumption, all resolved relators

| class | resolved | neither manifest states a namespace |
|---|---:|---:|
| ServiceRouting | 479 | 232 (48.4%) |
| NetworkPolicyScope | 33 | 21 (63.6%) |
| IdentityAssignment | 223 | 78 (35.0%) |
| VolumeMount | 186 | 72 (38.7%) |
| EnvReference | 17 | 10 (58.8%) |
| IngressBackend | 49 | 33 (67.3%) |
| RoleBinding | 99 | 35 (35.4%) |
| ClusterRoleBinding | 151 | 18 (11.9%) |
| SourceReference | 544 | 238 (43.8%) |
| all | 1,781 | 737 (41.4%) |
