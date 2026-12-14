# Relator precision

Random samples of resolved relators (seed 20261207), judged against Kubernetes semantics:
is the target the object Kubernetes would connect if the repository were applied?
The sheets in this folder hold every item, its verdict and a note. A note "intent: no"
marks a link that Kubernetes would make but that joins two unrelated examples of one repository.

| corpus | sampled | correct | wrong | unclear | precision | 95% Wilson lower bound | intent: no |
|---|---:|---:|---:|---:|---:|---:|---:|
| rahman | 21 | 21 | 0 | 0 | 100.0% | 84.5% | 0 |
| gitops | 30 | 30 | 0 | 0 | 100.0% | 88.6% | 3 |
| kubeobjects | 40 | 40 | 0 | 0 | 100.0% | 91.2% | 0 |
| all | 91 | 91 | 0 | 0 | 100.0% | 95.9% | 3 |
