#!/usr/bin/env python3
"""
sparql_cqs.py --- the 14 competency questions in SPARQL, timed on a triple store.

    python src/sparql_cqs.py --abox ontology/kcro-abox-rahman-v050.ttl \
        --compare results/cqs-rahman-v050.json --out results/sparql-rahman-v050.json

Loads one graph into Oxigraph (pyoxigraph, in memory), runs each question as a
SPARQL COUNT query, and records the answer and the query time (median of --runs
runs, after one warm-up run). With --compare, each answer is checked against the
indexed implementation in src/cq_runner.py, which must give the same number.

No reasoner is involved: every query uses asserted rdf:type triples, which the
mapper writes for the most specific class of each individual. Each query counts
the same thing as the matching function in cq_runner.py.
"""
import argparse, json, statistics, sys, time
from pathlib import Path

from pyoxigraph import RdfFormat, Store

PREFIXES = """PREFIX kcro: <https://w3id.org/kcro#>
PREFIX gufo: <http://purl.org/nemo/gufo#>
PREFIX prov: <http://www.w3.org/ns/prov#>
"""

EXPOSED = "VALUES ?l { kcro:NodePortExposure kcro:LoadBalancerExposure }"
WILDCARD = "VALUES ?wk { kcro:WildcardVerbs kcro:WildcardResources kcro:WildcardAPIGroups }"

# question -> (short description, query returning one binding ?n)
CQS = {
 "CQ1": ("privileged containers",
  "SELECT (COUNT(DISTINCT ?v) AS ?n) WHERE { ?v a kcro:PrivilegedContainer ; gufo:inheresIn ?c . }"),
 "CQ2": ("containers without resource limits",
  "SELECT (COUNT(DISTINCT ?v) AS ?n) WHERE { ?v a kcro:AbsentResourceLimit ; gufo:inheresIn ?c . }"),
 "CQ3": ("pods on the default ServiceAccount",
  "SELECT (COUNT(DISTINCT ?v) AS ?n) WHERE { ?v a kcro:DefaultServiceAccount ; gufo:inheresIn ?p . }"),
 "CQ4": ("unpinned image tags",
  "SELECT (COUNT(DISTINCT ?v) AS ?n) WHERE { ?v a ?t . VALUES ?t { kcro:ImageTagLatest kcro:ImageTagMissing } }"),
 "CQ5": ("wildcard RBAC rules",
  f"SELECT (COUNT(DISTINCT ?v) AS ?n) WHERE {{ ?v a ?wk . {WILDCARD} }}"),
 "CQ6": ("bindings granting cluster-admin to a ServiceAccount",
  """SELECT (COUNT(*) AS ?n) WHERE { SELECT DISTINCT ?b ?sa WHERE {
       ?v a kcro:ClusterAdminBinding ; gufo:inheresIn ?b .
       ?b gufo:mediates ?sa . ?sa a kcro:ServiceAccount . } }"""),
 "CQ7": ("externally exposed Services",
  """SELECT (COUNT(DISTINCT ?s) AS ?n) WHERE { ?q a ?l ; gufo:inheresIn ?s .
       VALUES ?l { kcro:NodePortExposure kcro:LoadBalancerExposure kcro:ExternalNameExposure } }"""),
 "CQ8": ("Ingresses without TLS",
  "SELECT (COUNT(DISTINCT ?v) AS ?n) WHERE { ?v a kcro:AbsentIngressTLS ; gufo:inheresIn ?i . }"),
 "CQ9": ("privileged containers behind an exposed Service",
  f"""SELECT (COUNT(*) AS ?n) WHERE {{ SELECT DISTINCT ?c ?p WHERE {{
       ?e a ?l ; gufo:inheresIn ?s . {EXPOSED}
       ?sr a kcro:ServiceRouting ; gufo:mediates ?s, ?p . ?p a kcro:Pod .
       ?c gufo:isProperPartOf ?p .
       ?pv a kcro:PrivilegedContainer ; gufo:inheresIn ?c . }} }}"""),
 "CQ10": ("exposed pods that mount a Secret",
  f"""SELECT (COUNT(*) AS ?n) WHERE {{ SELECT DISTINCT ?p ?sec WHERE {{
       ?vm a kcro:VolumeMount ; gufo:mediates ?p, ?sec . ?p a kcro:Pod . ?sec a kcro:Secret .
       ?sr a kcro:ServiceRouting ; gufo:mediates ?s, ?p .
       ?e a ?l ; gufo:inheresIn ?s . {EXPOSED} }} }}"""),
 "CQ11": ("ServiceAccounts of privileged pods bound to a wildcard role",
  f"""SELECT (COUNT(DISTINCT ?sa) AS ?n) WHERE {{
       ?pv a kcro:PrivilegedContainer ; gufo:inheresIn ?c . ?c gufo:isProperPartOf ?p .
       ?ia a kcro:IdentityAssignment ; gufo:mediates ?p, ?sa . ?sa a kcro:ServiceAccount .
       ?rb gufo:mediates ?sa, ?r .
       ?w a ?wk ; gufo:inheresIn ?r . {WILDCARD} }}"""),
 "CQ12": ("repositories that host a privileged container",
  """SELECT (COUNT(DISTINCT ?repo) AS ?n) WHERE {
       ?pv a kcro:PrivilegedContainer ; gufo:inheresIn ?c .
       ?c prov:wasDerivedFrom ?repo . }"""),
 "CQ13": ("custom resources whose CRD is in the same repository",
  """SELECT (COUNT(DISTINCT ?cr) AS ?n) WHERE {
       ?crd kcro:definesType ?t . ?cr a ?t .
       FILTER EXISTS { ?crd prov:wasDerivedFrom ?repo . ?cr prov:wasDerivedFrom ?repo } }"""),
 "CQ14": ("distinct sources that delivery resources pull from",
  """SELECT (COUNT(DISTINCT ?src) AS ?n) WHERE {
       ?r a kcro:SourceReference ; gufo:mediates ?src . ?src a ?t .
       VALUES ?t { kcro:GitRepository kcro:OCIRepository kcro:HelmRepository kcro:HelmChart } }"""),
}


def run(store, q):
    sols = list(store.query(PREFIXES + q))
    return int(sols[0]["n"].value)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--abox", required=True)
    ap.add_argument("--compare", help="cq_runner.py JSON output to check the answers against")
    ap.add_argument("--out")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--print-queries", action="store_true")
    a = ap.parse_args()

    if a.print_queries:
        for k, (d, q) in CQS.items():
            print(f"# {k}: {d}\n{q}\n")
        return

    fmt = RdfFormat.N_TRIPLES if a.abox.endswith((".nt", ".ntriples")) else RdfFormat.TURTLE
    store = Store()
    t = time.time()
    store.bulk_load(path=a.abox, format=fmt)
    load_s = time.time() - t
    n_triples = len(store)
    print(f"loaded {n_triples:,} triples in {load_s:.1f} s")

    expected = {}
    if a.compare:
        expected = json.load(open(a.compare)).get("answers", {})
        expected = {k: (v["count"] if isinstance(v, dict) else v) for k, v in expected.items()}

    rows, mismatches = {}, []
    for k, (desc, q) in CQS.items():
        n = run(store, q)                                   # warm-up
        times = []
        for _ in range(a.runs):
            s = time.perf_counter(); run(store, q); times.append(time.perf_counter() - s)
        ms = statistics.median(times) * 1000
        exp = expected.get(k)
        ok = "" if exp is None else ("ok" if exp == n else f"MISMATCH (indexed: {exp})")
        if exp is not None and exp != n:
            mismatches.append(k)
        rows[k] = {"question": desc, "count": n, "median_ms": round(ms, 1), "indexed": exp}
        print(f"  {k:5} {n:>8,}  {ms:9.1f} ms  {ok}")

    out = {"abox": a.abox, "store": "Oxigraph (pyoxigraph, in memory)", "triples": n_triples,
           "load_seconds": round(load_s, 1), "runs": a.runs, "answers": rows,
           "compared": bool(expected), "mismatches": mismatches}
    if not expected:
        # an empty mismatch list then means nothing was compared, not agreement
        print("no --compare file: answers were NOT checked against the indexed implementation")
    if a.out:
        Path(a.out).write_text(json.dumps(out, indent=2))
        print(f"wrote {a.out}")
    if mismatches:
        sys.exit(f"answers differ from the indexed implementation: {mismatches}")


if __name__ == "__main__":
    main()
