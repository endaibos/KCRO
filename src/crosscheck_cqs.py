#!/usr/bin/env python3
"""
crosscheck_cqs.py --- answer CQ1-CQ8 from the YAML files directly, without the graph.

    python src/crosscheck_cqs.py --jsonl rahman/corpora/rahman.jsonl \
        --compare results/cqs-rahman-v050.json --out results/crosscheck-rahman-v050.json
    python src/crosscheck_cqs.py --arrow data/k8s_dataset --compare results/cqs-kubeobjects-v050.json

A separate implementation of the same field definitions as the mapper, written from
the Kubernetes API reference and sharing no code with instantiate_kcro.py. It reads
each manifest and evaluates the eight single-resource questions per object.

Two counts are reported per question:
  per_declaration  every manifest occurrence counts (what a per-file scanner reports)
  per_object       occurrences of the same object are merged first, where an object
                   is identified as in the graph: repository, kind, namespace
                   ("default" when unset) and name. This is the number the graph
                   should give.

The difference between the two is the deduplication of objects declared more than
once in a repository (overlays, copies per environment).

Containers are read from spec.containers of the pod template, at the path each
workload kind defines: spec for a Pod, spec.jobTemplate.spec.template.spec for a
CronJob, spec.template.spec for the other workloads. Init containers are not read,
as in the mapper.
"""
import argparse, json, sys
from collections import Counter
from pathlib import Path

import yaml

# kind -> API groups it may carry; "" is the core group. An object with another
# DNS-style group is a different (third-party) resource and is not counted.
NATIVE = {
    "Pod": {""}, "Service": {""}, "ConfigMap": {""}, "Secret": {""}, "ServiceAccount": {""},
    "ReplicationController": {""},
    "Deployment": {"apps", "extensions"}, "StatefulSet": {"apps", "extensions"},
    "DaemonSet": {"apps", "extensions"}, "ReplicaSet": {"apps", "extensions"},
    "Job": {"batch"}, "CronJob": {"batch"},
    "Ingress": {"networking.k8s.io", "extensions"},
    "NetworkPolicy": {"networking.k8s.io", "extensions"},
    "Role": {"rbac.authorization.k8s.io"}, "ClusterRole": {"rbac.authorization.k8s.io"},
    "RoleBinding": {"rbac.authorization.k8s.io"},
    "ClusterRoleBinding": {"rbac.authorization.k8s.io"},
}
WORKLOADS = {"Pod", "Deployment", "StatefulSet", "DaemonSet", "ReplicaSet", "Job", "CronJob",
             "ReplicationController"}


def group_of(doc):
    av = doc.get("apiVersion")
    return av.split("/", 1)[0] if isinstance(av, str) and "/" in av else ""


def native(doc):
    kind, g = doc.get("kind"), group_of(doc)
    return kind in NATIVE and (g in NATIVE[kind] or "." not in g)


def d(x):
    return x if isinstance(x, dict) else {}


def pod_spec(kind, spec, cronjob_path=True):
    if kind == "Pod":
        return spec
    if kind == "CronJob" and cronjob_path:
        spec = d(d(d(spec.get("jobTemplate")).get("spec")))
    return d(d(spec.get("template")).get("spec"))


def findings(kind, doc, cronjob_path=True):
    """Yield (question, finding key) for one object. The key is relative to the object."""
    spec = d(doc.get("spec"))
    if kind in WORKLOADS:
        ps = pod_spec(kind, spec, cronjob_path)
        sa = ps.get("serviceAccountName") or ps.get("serviceAccount")
        if not sa or sa == "default":
            yield "CQ3", ()
        for c in ps.get("containers") or []:
            c = d(c)
            cn = c.get("name", "c")
            if d(c.get("securityContext")).get("privileged") is True:
                yield "CQ1", (cn,)
            if not d(c.get("resources")).get("limits"):
                yield "CQ2", (cn,)
            img = c.get("image") or ""
            if isinstance(img, str) and img and "@" not in img:
                last = img.rsplit("/", 1)[-1]
                if ":" not in last:
                    yield "CQ4", (cn, "missing")
                elif img.rsplit(":", 1)[1] == "latest":
                    yield "CQ4", (cn, "latest")
    elif kind in ("Role", "ClusterRole"):
        for i, rule in enumerate(doc.get("rules") or []):
            rule = d(rule)
            for f in ("verbs", "resources", "apiGroups"):
                if "*" in (rule.get(f) or []):
                    yield "CQ5", (i, f)
    elif kind in ("RoleBinding", "ClusterRoleBinding"):
        if d(doc.get("roleRef")).get("name") == "cluster-admin":
            for s in doc.get("subjects") or []:
                s = d(s)
                if s.get("kind") == "ServiceAccount":
                    yield "CQ6", (s.get("namespace"), s.get("name"))
    elif kind == "Service":
        if spec.get("type") in ("NodePort", "LoadBalancer", "ExternalName"):
            yield "CQ7", ()
    elif kind == "Ingress":
        if not spec.get("tls"):
            yield "CQ8", ()


def documents(a):
    """Yield (repo, file content)."""
    if a.jsonl:
        for line in open(a.jsonl):
            r = json.loads(line)
            yield r.get("repo") or r.get("repo_full_name") or "repo", r.get("content") or ""
    else:
        from datasets import load_from_disk
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from instantiate_kcro import arrow_repo_key      # same repository identity as the graph
        ds = load_from_disk(a.arrow)
        repo_of = arrow_repo_key(ds)
        for r in ds:
            yield repo_of(r), r.get("content") or ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jsonl"); ap.add_argument("--arrow")
    ap.add_argument("--compare", help="cq_runner.py JSON output for the same corpus")
    ap.add_argument("--out")
    a = ap.parse_args()
    if not (a.jsonl or a.arrow):
        sys.exit("give --jsonl or --arrow")

    per_decl = Counter()
    per_obj = {f"CQ{i}": set() for i in range(1, 9)}
    as_mapper = {"CQ1": set(), "CQ2": set(), "CQ3": set(), "CQ4": set()}  # CronJob read at spec.template
    service_accounts = set()          # (repo, ns, name) of ServiceAccount manifests, for CQ6
    cq6_candidates = set()
    cronjobs = set()
    skipped_files = 0

    for repo, text in documents(a):
        try:
            docs = list(yaml.safe_load_all(text))
        except yaml.YAMLError:
            skipped_files += 1
            continue
        for doc in docs:
            if not isinstance(doc, dict) or not doc.get("kind") or not native(doc):
                continue
            md = d(doc.get("metadata"))
            ns, name = md.get("namespace"), md.get("name", "?")
            if not all(v is None or isinstance(v, (str, int, float, bool)) for v in (ns, name)):
                continue
            kind = doc["kind"]
            ns = ns or "default"
            obj = (repo, kind, ns, name)
            if kind == "ServiceAccount":
                service_accounts.add((repo, ns, name))
            if kind == "CronJob":
                cronjobs.add(obj)
            for q, key in findings(kind, doc):
                per_decl[q] += 1
                if q == "CQ6":
                    sns, sname = key
                    cq6_candidates.add((obj, (repo, sns or ns, sname)))
                else:
                    per_obj[q].add((obj, key))
            if kind == "CronJob":
                for q, key in findings(kind, doc, cronjob_path=False):
                    as_mapper[q].add((obj, key))

    # CQ6 needs the ServiceAccount to exist in the corpus, as the graph does
    per_obj["CQ6"] = {(b, sa) for b, sa in cq6_candidates if sa in service_accounts}

    answers = {q: len(v) for q, v in per_obj.items()}
    # what the answer would be with CronJob pod templates read at spec.template.spec
    non_cron = {q: {x for x in per_obj[q] if x[0][1] != "CronJob"} for q in as_mapper}
    mapper_view = {q: len(non_cron[q] | as_mapper[q]) for q in as_mapper}

    expected = {}
    if a.compare:
        expected = json.load(open(a.compare)).get("answers", {})
        expected = {k: (v["count"] if isinstance(v, dict) else v) for k, v in expected.items()}

    print(f"{'':5} {'per declaration':>16} {'per object':>11} {'graph':>8}  {'CronJob read as mapper':>22}")
    rows = {}
    for q in sorted(answers, key=lambda x: int(x[2:])):
        exp = expected.get(q)
        mv = mapper_view.get(q)
        rows[q] = {"per_declaration": per_decl[q], "per_object": answers[q], "graph": exp,
                   "per_object_cronjob_as_mapper": mv}
        print(f"{q:5} {per_decl[q]:>16,} {answers[q]:>11,} {exp if exp is not None else '':>8}  "
              f"{mv if mv is not None else '':>22}")
    print(f"CronJob objects: {len(cronjobs):,}; files not parseable as YAML: {skipped_files:,}")

    if a.out:
        Path(a.out).write_text(json.dumps({"source": a.jsonl or a.arrow, "answers": rows,
                                           "cronjobs": len(cronjobs),
                                           "unparseable_files": skipped_files}, indent=2))
        print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
