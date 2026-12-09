#!/usr/bin/env python3
"""
sample_relators.py --- draw resolved relators for a manual precision check.

    python src/sample_relators.py --corpus rahman --jsonl rahman/corpora/rahman.jsonl \
        --per-class 3 --out results/precision/relators-rahman.md

Builds the graph of one corpus with the normal mapper, remembers which manifest every
individual came from, and draws a random sample of resolved relators per class (fixed
seed). For each relator it prints the fields of both manifests that the link was made
from, so a reader can judge whether the target is the right one. The sheet has a
verdict line per item: correct / wrong / unclear.

WorkloadManagement and ImageReference are not sampled: the first links a workload to
its own pod template and the second an image string to itself, so neither can pick a
wrong target.

It also counts, over ALL resolved relators of the corpus, how many were resolved with
a namespace that neither manifest states (both ends defaulted to "default"). Those links
rest on the assumption that the manifests are applied to the same namespace, which a
kustomize overlay or a `kubectl -n` can break. SchemaConformance is left out of this
count: a CRD is cluster-scoped, and the link is made on repository, group and kind.
"""
import argparse, json, random, sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import instantiate_kcro as ik  # noqa: E402

JUDGED = ("ServiceRouting", "NetworkPolicyScope", "IdentityAssignment", "VolumeMount",
          "EnvReference", "IngressBackend", "RoleBinding", "ClusterRoleBinding",
          "SchemaConformance", "SourceReference")


class Recording(ik.KCROGraph):
    """The normal graph builder, plus a map from every minted IRI to its manifest."""
    def __init__(self):
        super().__init__()
        self.rec, self._cur = {}, None

    def ingest_row(self, repo, path, kind, ns, name, doc):
        self._cur = {"repo": repo, "path": path, "kind": kind, "name": name,
                     "ns": ns or "default", "ns_explicit": ns is not None, "doc": doc}
        try:
            self.ingest(repo, kind, ns, name, doc)
        finally:
            self._cur = None

    def add_type(self, iri, cls):
        if self._cur is not None:
            if iri not in self.rec:
                self.rec[iri] = dict(self._cur, paths=[self._cur["path"]])
            elif self._cur["path"] not in self.rec[iri]["paths"]:
                # same repository, kind, namespace and name: one individual
                self.rec[iri]["paths"].append(self._cur["path"])
        return super().add_type(iri, cls)


def files(x):
    """The file(s) an object is declared in. An object declared in several files of
    one repository (same kind, namespace and name) is one individual: list them all."""
    ps = [q for q in x.get("paths", [x["path"]]) if q]
    if not ps:
        return ""
    if len(ps) == 1:
        return f", file `{ps[0]}`"
    return f", declared in {len(ps)} files: " + ", ".join(f"`{q}`" for q in sorted(ps))


def rows(a):
    """(repo, path, content) per file."""
    if a.jsonl:
        for line in open(a.jsonl):
            r = json.loads(line)
            yield (r.get("repo") or r.get("repo_full_name") or "repo"), r.get("path", ""), r.get("content") or ""
    else:
        from datasets import load_from_disk
        ds = load_from_disk(a.arrow)
        repo_of = ik.arrow_repo_key(ds)
        for r in ds:
            yield repo_of(r), r.get("repo_sub_path") or "", r.get("content") or ""


def d(x):
    return x if isinstance(x, dict) else {}


def podspec(doc):
    spec = d(doc.get("spec"))
    if doc.get("kind") == "Pod":
        return spec
    if doc.get("kind") == "CronJob":
        spec = d(d(spec.get("jobTemplate")).get("spec"))
    return d(d(spec.get("template")).get("spec"))


def pod_labels(doc):
    if doc.get("kind") == "Pod":
        return d(d(doc.get("metadata")).get("labels"))
    spec = d(doc.get("spec"))
    return d(d(d(spec.get("template")).get("metadata")).get("labels"))


def fields(cls, end, doc):
    """The fields of one manifest that matter for judging a link of class cls."""
    spec = d(doc.get("spec"))
    if cls == "ServiceRouting":
        return {"spec.selector": spec.get("selector")} if end == 0 else {"pod labels": pod_labels(doc)}
    if cls == "NetworkPolicyScope":
        return {"spec.podSelector": spec.get("podSelector")} if end == 0 else {"pod labels": pod_labels(doc)}
    if cls == "IdentityAssignment":
        ps = podspec(doc)
        return {"serviceAccountName": ps.get("serviceAccountName") or ps.get("serviceAccount")} if end == 0 else {}
    if cls in ("VolumeMount", "EnvReference"):
        if end == 1:
            return {}
        ps = podspec(doc)
        if cls == "VolumeMount":
            return {"volumes": [v for v in ps.get("volumes") or [] if isinstance(v, dict)
                                and ("secret" in v or "configMap" in v)]}
        return {"envFrom": [e for c in ps.get("containers") or [] if isinstance(c, dict)
                            for e in c.get("envFrom") or []]}
    if cls == "IngressBackend":
        return {"spec.rules": spec.get("rules"), "spec.backend": spec.get("backend") or spec.get("defaultBackend")} if end == 0 else {}
    if cls in ("RoleBinding", "ClusterRoleBinding"):
        return {"roleRef": doc.get("roleRef"), "subjects": doc.get("subjects")} if end == 0 else {}
    if cls == "SchemaConformance":
        if doc.get("kind") == "CustomResourceDefinition":
            return {"spec.group": spec.get("group"), "spec.names.kind": d(spec.get("names")).get("kind")}
        return {"apiVersion": doc.get("apiVersion")}
    if cls == "SourceReference":
        if end == 0:
            return {k: v for k, v in {"spec.sourceRef": spec.get("sourceRef"),
                                      "spec.chart.spec.sourceRef": d(d(spec.get("chart")).get("spec")).get("sourceRef"),
                                      "spec.chartRef": spec.get("chartRef")}.items() if v}
        return {}
    return {}


POD_SIDE = {"Pod", "Deployment", "StatefulSet", "DaemonSet", "ReplicaSet", "Job", "CronJob"}


def is_source(cls, r):
    """True for the end that makes the reference: the pod for identity, volume and
    env references, the Service, NetworkPolicy or Ingress for selector and backend
    references, the custom resource for schema conformance, and the Flux delivery
    resource for source references."""
    if r is None:
        return False
    k = r["kind"]
    return {"ServiceRouting": k == "Service", "NetworkPolicyScope": k == "NetworkPolicy",
            "IngressBackend": k == "Ingress", "SchemaConformance": k != "CustomResourceDefinition",
            "SourceReference": k in ("Kustomization", "HelmRelease")}.get(cls, k in POD_SIDE)


def describe(r):
    return f"{r['kind']} `{r['name']}` in namespace `{r['ns']}`" + ("" if r["ns_explicit"] else " (namespace not stated, defaulted)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--jsonl"); ap.add_argument("--arrow")
    ap.add_argument("--per-class", type=int, default=3)
    ap.add_argument("--seed", type=int, default=20261207)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    kg = Recording()
    objects = []                                   # kept for the label-index pass
    for repo, path, text in rows(a):
        try:
            docs = list(yaml.safe_load_all(text))
        except yaml.YAMLError:
            continue
        for doc in docs:
            if not (isinstance(doc, dict) and doc.get("kind")):
                continue
            md = doc.get("metadata") or {}
            if not isinstance(md, dict):
                continue
            ns, name = md.get("namespace"), md.get("name", "?")
            if not all(v is None or isinstance(v, (str, int, float, bool)) for v in (ns, name)):
                continue
            kg.ingest_row(repo, path, doc["kind"], ns, name, doc)  # no src: not needed here
            objects.append((repo, doc["kind"], ns, name, doc))
    for repo, kind, ns, name, doc in objects:      # same second pass as instantiate_kcro.main
        kg.index_pod_labels(repo, ns, kind, name, doc)
    kg.resolve()

    RDF, GUFO, KCRO = ik.RDF, ik.GUFO, ik.KCRO
    by_class = defaultdict(list)
    defaulted, total = Counter(), Counter()
    for cls in JUDGED:
        for r in kg.g.subjects(RDF.type, KCRO[cls]):
            ends = sorted(kg.g.objects(r, GUFO.mediates), key=str)
            if len(ends) < 2:
                continue                                   # unresolved: nothing to judge
            if cls in ("RoleBinding", "ClusterRoleBinding"):
                ends = [r] + [e for e in ends if e != r]   # the binding is its own source end
            else:
                ends.sort(key=lambda e: 0 if is_source(cls, kg.rec.get(e)) else 1)
            recs = [kg.rec.get(e) for e in ends]
            if None in recs:
                continue
            total[cls] += 1
            if cls != "SchemaConformance" and not any(x["ns_explicit"] for x in recs):
                defaulted[cls] += 1
            by_class[cls].append((r, ends, recs))

    rnd = random.Random(a.seed)
    lines = [f"# Relator precision sample: {a.corpus}", "",
             f"Seed {a.seed}, at most {a.per_class} resolved relators per class. For each item, "
             "check that the target is the object the reference means, and fill in the verdict.", ""]
    n = 0
    for cls in JUDGED:
        pool = by_class.get(cls, [])
        if not pool:
            continue
        lines += [f"## {cls} ({total[cls]:,} resolved in this corpus)", ""]
        for r, ends, recs in rnd.sample(pool, min(a.per_class, len(pool))):
            n += 1
            # order: referring end first. For relators minted by the mapper the referring
            # end is the source kind of the reference.
            lines.append(f"### {n}. {cls}")
            lines.append(f"Repository `{recs[0]['repo']}`")
            for i, (e, x) in enumerate(zip(ends, recs)):
                role = "source" if i == 0 else "target"
                f = fields(cls, i, x["doc"])
                lines.append(f"- {role}: {describe(x)}" + files(x))
                for k, v in f.items():
                    shown = json.dumps(v, default=str)
                    if len(shown) <= 400:
                        lines.append(f"  - {k}: `{shown}`")
                        continue
                    lines.append(f"  - {k} (first 400 characters): `{shown[:400]}`")
                    # a long list hides the entry that matters: show the one(s)
                    # naming the other end
                    other = str(recs[1 - i]["name"])
                    hits = [e for e in (v if isinstance(v, list) else [])
                            if other in json.dumps(e, default=str)]
                    for e in hits:
                        lines.append(f"  - {k}, entry naming `{other}` "
                                     f"(one of {len(v)} entries): `{json.dumps(e, default=str)}`")
            lines += ["- verdict: correct / wrong / unclear", "- note:", ""]

    lines += ["## Namespace assumption, all resolved relators", "",
              "| class | resolved | neither manifest states a namespace |", "|---|---:|---:|"]
    for cls in JUDGED:
        if total[cls] and cls != "SchemaConformance":
            lines.append(f"| {cls} | {total[cls]:,} | {defaulted[cls]:,} ({100*defaulted[cls]/total[cls]:.1f}%) |")
    # SchemaConformance is matched on repository, API group and kind; no namespace
    T = sum(v for k, v in total.items() if k != "SchemaConformance")
    D = sum(defaulted.values())
    lines.append(f"| all | {T:,} | {D:,} ({100*D/T:.1f}%) |" if T else "| all | 0 | 0 |")

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("\n".join(lines) + "\n")
    Path(a.out).with_suffix(".json").write_text(json.dumps(
        {"corpus": a.corpus, "seed": a.seed, "sampled": n,
         "resolved": dict(total), "namespace_defaulted": dict(defaulted)}, indent=2))
    print(f"{n} items -> {a.out}; namespace stated by neither end: {D:,} of {T:,}")


if __name__ == "__main__":
    main()
