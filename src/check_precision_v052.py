#!/usr/bin/env python3
"""check_precision_v052.py --- are the judged relators still in the 0.5.2 graphs?

The relator samples in results/precision/ were drawn from the 0.5.0 graphs and judged
by hand. Redrawing them from the 0.5.2 graphs would replace the judged items, so they
are kept, and this script checks that every judged link is still in the 0.5.2 graph of
its corpus, between the same two objects:

  * a relator item: a relator of the same class mediates the source object and each
    target object (a workload is matched through the pod template it manages);
  * a SchemaConformance item (a 0.5.0 relator that 0.5.2 replaces by instantiation):
    the custom resource instantiates a kind that the CRD kcro:definesType.

Objects are matched on repository, kind, name and namespace as the sheet states them.

    python src/check_precision_v052.py [--corpora rahman gitops kubeobjects]
"""
import argparse, json, re, sys
from collections import defaultdict
from pathlib import Path

from rdflib import Graph, Literal, RDF, RDFS, URIRef

ROOT = Path(__file__).resolve().parent.parent
K = "https://w3id.org/kcro#"
GUFO = "http://purl.org/nemo/gufo#"
PROV_DERIVED = URIRef("http://www.w3.org/ns/prov#wasDerivedFrom")
GRAPHS = {"rahman": "ontology/kcro-abox-rahman-v052.ttl",
          "gitops": "ontology/kcro-abox-gitops-v052.ttl",
          "kubeobjects": "ontology/kcro-abox-kubeobjects-v052.ttl"}
WORKLOADS = {"Deployment", "StatefulSet", "DaemonSet", "ReplicaSet", "Job", "CronJob"}

END = re.compile(r"^- (source|target): (\S+) `([^`]*)` in namespace `([^`]*)`")


def items(md):
    """Parse a judged sheet into [(n, class, repo, [(role, kind, name, ns)], verdict)]."""
    out, cur = [], None
    for line in md.splitlines():
        m = re.match(r"^### (\d+)\. (\w+)", line)
        if m:
            cur = dict(n=int(m.group(1)), cls=m.group(2), repo=None, ends=[], verdict=None)
            out.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r"^Repository `([^`]*)`", line)
        if m:
            cur["repo"] = m.group(1)
        m = END.match(line)
        if m:
            cur["ends"].append(m.groups())
        m = re.match(r"^- verdict: (.*)$", line)
        if m:
            cur["verdict"] = m.group(1).strip()
    return out


class Index:
    def __init__(self, g):
        self.g = g
        repo_label = {s: str(o) for s, o in g.subject_objects(RDFS.label)
                      if (s, RDF.type, URIRef(K + "Repository")) in g}
        ns = {s: str(o) for s, o in g.subject_objects(URIRef(K + "namespace"))}
        self.obj = defaultdict(set)            # (repo, kind, name, ns) -> {iri}
        for s, o in g.subject_objects(RDFS.label):
            lab = str(o)
            if "/" not in lab or (s, RDF.type, URIRef(K + "Repository")) in g:
                continue
            kind, name = lab.split("/", 1)
            for r in g.objects(s, PROV_DERIVED):
                self.obj[(repo_label.get(r), kind, name, ns.get(s, "default"))].add(s)
        self.mediates = defaultdict(set)
        for r, m in g.subject_objects(URIRef(GUFO + "mediates")):
            self.mediates[r].add(m)

    def find(self, repo, kind, name, ns):
        """The object, and for a workload also the pod template it manages."""
        objs = set(self.obj.get((repo, kind, name, ns), ()))
        if kind in WORKLOADS:
            for r in self.g.subjects(RDF.type, URIRef(K + "WorkloadManagement")):
                if self.mediates[r] & objs:
                    objs |= self.mediates[r] - objs
        return objs

    def relator_links(self, cls, src, tgts):
        for r in self.g.subjects(RDF.type, URIRef(K + cls)):
            m = self.mediates[r] if cls not in ("RoleBinding", "ClusterRoleBinding") \
                else self.mediates[r] | {r}
            if m & src and all(m & t for t in tgts):
                return True
        return False

    def instantiation(self, cr, crd):
        defines = URIRef(K + "definesType")
        types = {t for c in crd for t in self.g.objects(c, defines)}
        return any((x, RDF.type, t) in self.g for x in cr for t in types)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpora", nargs="*", default=list(GRAPHS))
    a = ap.parse_args()
    bad = 0
    summary = {}
    for c in a.corpora:
        sheet = ROOT / "results" / "precision" / f"relators-{c}.md"
        g = Graph()
        g.parse(ROOT / GRAPHS[c], format="turtle")
        ix = Index(g)
        found = missing = 0
        for it in items(sheet.read_text()):
            ends = [ix.find(it["repo"], k, n, ns) for _, k, n, ns in it["ends"]]
            if it["cls"] == "SchemaConformance":
                ok = ix.instantiation(ends[0], ends[1])
            else:
                ok = bool(ends[0]) and all(ends[1:]) and \
                     ix.relator_links(it["cls"], ends[0], ends[1:])
            found += ok; missing += not ok
            if not ok:
                print(f"  {c} item {it['n']} ({it['cls']}): NOT found in the 0.5.2 graph")
        print(f"{c}: {found} of {found + missing} judged items found in the 0.5.2 graph")
        summary[c] = {"found": found, "missing": missing}
        bad += missing
    out = ROOT / "results" / "precision" / "check-v052.json"
    out.write_text(json.dumps(summary, indent=2) + "\n")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
