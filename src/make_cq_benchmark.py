#!/usr/bin/env python3
"""
make_cq_benchmark.py --- package the 14 competency questions as a text-to-SPARQL test set.

    python src/make_cq_benchmark.py [--version v053]

Writes benchmark/kcro-cq-benchmark.json (questions, gold SPARQL, gold answer counts on
the four graphs of a release, default 0.5.3) and benchmark/answers-<corpus>.json (gold answer sets for the
graphs that are in the repository).

Each gold query is a SELECT DISTINCT over the variables that identify one answer. Its
number of rows must equal the published answer in results/sparql-<corpus>-<version>.json,
which src/sparql_cqs.py and src/cq_runner.py agree on. The script stops if it does not,
so the test set cannot drift from the paper. Graphs that are not present locally
(KubeObjects and Stack are rebuilt, not stored) keep their published counts.
"""
import json
import sys
from pathlib import Path

from pyoxigraph import RdfFormat, Store

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "benchmark"

PREFIXES = {
    "kcro": "https://w3id.org/kcro#",
    "gufo": "http://purl.org/nemo/gufo#",
    "prov": "http://www.w3.org/ns/prov#",
    "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
}
PREFIX_BLOCK = "".join(f"PREFIX {p}: <{u}>\n" for p, u in PREFIXES.items())

GRAPHS = {
    "kubeobjects": ("ontology/kcro-abox-kubeobjects-{v}.ttl", False),
    "rahman": ("ontology/kcro-abox-rahman-{v}.ttl", True),
    "gitops": ("ontology/kcro-abox-gitops-{v}.ttl", True),
    "stack": ("ontology/kcro-abox-stack-{v}.nt", False),
}

EXPOSED = "VALUES ?exposure { kcro:NodePortExposure kcro:LoadBalancerExposure }"
WILDCARD = "VALUES ?wildcard { kcro:WildcardVerbs kcro:WildcardResources kcro:WildcardAPIGroups }"

# id: (question, answer unit, level, gold query)
QUESTIONS = {
 "CQ1": ("Which containers run in privileged mode?",
         "container", "one bearer",
         "SELECT DISTINCT ?container WHERE {\n  ?finding a kcro:PrivilegedContainer ; gufo:inheresIn ?container .\n}"),
 "CQ2": ("Which containers declare no resource limits?",
         "container", "one bearer",
         "SELECT DISTINCT ?container WHERE {\n  ?finding a kcro:AbsentResourceLimit ; gufo:inheresIn ?container .\n}"),
 "CQ3": ("Which pods run under the default ServiceAccount?",
         "pod", "one bearer",
         "SELECT DISTINCT ?pod WHERE {\n  ?finding a kcro:DefaultServiceAccount ; gufo:inheresIn ?pod .\n}"),
 "CQ4": ("Which containers use an image without a pinned tag, that is, tagged latest or not tagged at all? Give each finding and its container.",
         "image-tag finding (a container declared in several files can have one per declaration)", "one bearer",
         "SELECT DISTINCT ?finding ?container WHERE {\n  ?finding a ?tag ; gufo:inheresIn ?container .\n  VALUES ?tag { kcro:ImageTagLatest kcro:ImageTagMissing }\n}"),
 "CQ5": ("Which RBAC rules use a wildcard for verbs, resources or API groups? Give each wildcard finding and the role that has it.",
         "wildcard finding (one per rule and field)", "one bearer",
         f"SELECT DISTINCT ?finding ?role WHERE {{\n  ?finding a ?wildcard ; gufo:inheresIn ?role .\n  {WILDCARD}\n}}"),
 "CQ6": ("Which ServiceAccounts are granted the cluster-admin role, and by which binding?",
         "(binding, ServiceAccount) pair", "one reference",
         "SELECT DISTINCT ?binding ?serviceAccount WHERE {\n  ?finding a kcro:ClusterAdminBinding ; gufo:inheresIn ?binding .\n  ?binding gufo:mediates ?serviceAccount .\n  ?serviceAccount a kcro:ServiceAccount .\n}"),
 "CQ7": ("Which Services are exposed outside the cluster, as NodePort, LoadBalancer or ExternalName?",
         "Service", "one bearer",
         "SELECT DISTINCT ?service WHERE {\n  ?exposure a ?level ; gufo:inheresIn ?service .\n  VALUES ?level { kcro:NodePortExposure kcro:LoadBalancerExposure kcro:ExternalNameExposure }\n}"),
 "CQ8": ("Which Ingresses do not configure TLS?",
         "Ingress", "one bearer",
         "SELECT DISTINCT ?ingress WHERE {\n  ?finding a kcro:AbsentIngressTLS ; gufo:inheresIn ?ingress .\n}"),
 "CQ9": ("Which privileged containers run in a pod that a NodePort or LoadBalancer Service routes to?",
         "container", "several references",
         f"SELECT DISTINCT ?container WHERE {{\n  ?e a ?exposure ; gufo:inheresIn ?service .\n  {EXPOSED}\n  ?routing a kcro:ServiceRouting ; gufo:mediates ?service, ?pod .\n  ?pod a kcro:Pod .\n  ?container gufo:isProperPartOf ?pod .\n  ?finding a kcro:PrivilegedContainer ; gufo:inheresIn ?container .\n}}"),
 "CQ10": ("Which pods that a NodePort or LoadBalancer Service routes to mount a Secret as a volume, and which Secret?",
          "(pod, Secret) pair", "several references",
          f"SELECT DISTINCT ?pod ?secret WHERE {{\n  ?mount a kcro:VolumeMount ; gufo:mediates ?pod, ?secret .\n  ?pod a kcro:Pod .\n  ?secret a kcro:Secret .\n  ?routing a kcro:ServiceRouting ; gufo:mediates ?service, ?pod .\n  ?e a ?exposure ; gufo:inheresIn ?service .\n  {EXPOSED}\n}}"),
 "CQ11": ("Which ServiceAccounts are used by a pod with a privileged container and bound to a role that grants a wildcard permission?",
          "ServiceAccount", "several references",
          f"SELECT DISTINCT ?serviceAccount WHERE {{\n  ?finding a kcro:PrivilegedContainer ; gufo:inheresIn ?container .\n  ?container gufo:isProperPartOf ?pod .\n  ?assignment a kcro:IdentityAssignment ; gufo:mediates ?pod, ?serviceAccount .\n  ?serviceAccount a kcro:ServiceAccount .\n  ?binding gufo:mediates ?serviceAccount, ?role .\n  ?w a ?wildcard ; gufo:inheresIn ?role .\n  {WILDCARD}\n}}"),
 "CQ12": ("Which source repositories contain a privileged container?",
          "repository", "provenance",
          "SELECT DISTINCT ?repository WHERE {\n  ?finding a kcro:PrivilegedContainer ; gufo:inheresIn ?container .\n  ?container prov:wasDerivedFrom ?repository .\n}"),
 "CQ13": ("Which custom resources have the CRD that defines their type in the same repository?",
          "custom resource", "custom resources",
          "SELECT DISTINCT ?resource WHERE {\n  ?crd kcro:definesType ?type .\n  ?resource a ?type .\n  FILTER EXISTS { ?crd prov:wasDerivedFrom ?repository . ?resource prov:wasDerivedFrom ?repository }\n}"),
 "CQ14": ("Which sources (Git, OCI or Helm repositories, Helm charts) do Flux delivery resources pull from?",
          "source object", "custom resources",
          "SELECT DISTINCT ?source WHERE {\n  ?reference a kcro:SourceReference ; gufo:mediates ?source .\n  ?source a ?type .\n  VALUES ?type { kcro:GitRepository kcro:OCIRepository kcro:HelmRepository kcro:HelmChart }\n}"),
}


def published(corpus, v):
    d = json.load(open(ROOT / f"results/sparql-{corpus}-{v}.json"))
    return d["triples"], {k: v["count"] for k, v in d["answers"].items()}


def main():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--version", default="v053")
    v = ap.parse_args().version
    release = f"{v[1]}.{v[2]}.{v[3]}"          # "v053" -> "0.5.3"
    OUT.mkdir(exist_ok=True)
    gold = {k: {} for k in QUESTIONS}
    graphs, problems = {}, []
    for corpus, (rel, in_repo) in GRAPHS.items():
        rel = rel.format(v=v)
        triples, counts = published(corpus, v)
        graphs[corpus] = {"file": rel, "in_repository": in_repo, "triples": triples}
        path = ROOT / rel
        if not path.exists():
            print(f"{corpus}: graph not present, keeping the published counts")
            for k in QUESTIONS:
                gold[k][corpus] = counts[k]
            continue
        store = Store()
        fmt = RdfFormat.N_TRIPLES if rel.endswith(".nt") else RdfFormat.TURTLE
        store.bulk_load(path=str(path), format=fmt)
        answers = {}
        for k, (_, _, _, q) in QUESTIONS.items():
            res = store.query(PREFIX_BLOCK + q)
            names = [v.value for v in res.variables]
            rows = sorted([[r[n].value for n in names] if len(names) > 1 else r[names[0]].value
                           for r in res], key=str)
            gold[k][corpus] = len(rows)
            if len(rows) != counts[k]:
                problems.append(f"{corpus} {k}: {len(rows)} rows, published {counts[k]}")
            answers[k] = {"columns": names, "rows": rows}
        print(f"{corpus}: checked {len(QUESTIONS)} questions")
        if in_repo:
            (OUT / f"answers-{corpus}.json").write_text(json.dumps(
                {"graph": rel, "release": release, "answers": answers}, indent=1) + "\n")
    if problems:
        sys.exit("gold queries disagree with the published answers:\n  " + "\n  ".join(problems))

    bench = {
        "name": "KCRO competency questions: a text-to-SPARQL test set for Kubernetes configuration security",
        "release": release,
        "ontology": "https://w3id.org/kcro/" + release,
        "licence": "CC BY 4.0",
        "prefixes": PREFIXES,
        "reasoning": "none; every query uses asserted rdf:type triples, which the mapper writes for the most specific class",
        "scoring": ("Run the predicted query on a graph and compare its rows with the gold rows as a set "
                    "(answer-set match), or compare the row count with the gold count. Gold rows are in "
                    "answers-<corpus>.json for the graphs stored in the repository; the other two graphs "
                    "are rebuilt with src/rebuild_<version>.sh and have gold counts only."),
        "graphs": graphs,
        "questions": [
            {"id": k, "question": q, "answer_unit": unit, "level": level,
             "sparql": PREFIX_BLOCK + sparql, "gold_count": gold[k]}
            for k, (q, unit, level, sparql) in QUESTIONS.items()
        ],
    }
    (OUT / "kcro-cq-benchmark.json").write_text(json.dumps(bench, indent=2) + "\n")
    print("wrote", (OUT / "kcro-cq-benchmark.json").relative_to(ROOT))


if __name__ == "__main__":
    main()
