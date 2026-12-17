#!/usr/bin/env python3
"""
Experiment 1: KCRO findings against independently labelled manifests.

    python experiments/exp1_labelled.py --badpods <clone> --goat <clone> \
        --badpods-commit <sha> --goat-commit <sha>

Inputs are two public, deliberately vulnerable manifest sets whose authors document
what each manifest does:

- Bishop Fox, Bad Pods: eight pod configurations (everything allowed; privileged and
  hostPID; privileged; hostPath; hostPID; hostNetwork; hostIPC; nothing allowed), each
  as eight resource types (Pod, Deployment, StatefulSet, DaemonSet, ReplicaSet,
  ReplicationController, Job, CronJob) and two commands. The label of a manifest is the
  configuration named by its directory and documented in the README.
- Kubernetes Goat: five scenarios whose guide states a configuration fact. Where the
  guide does not name the manifest, the match is inferred from the scenario and is
  marked so.

Each manifest is mapped as its own repository, so no reference crosses manifests. The
labels are fixed below from the documentation, before looking at KCRO's output.
"""
import argparse, json, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

from pyoxigraph import RdfFormat, Store

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results"

# documented attribute -> KCRO finding class (None: KCRO has no rule for it)
ATTR_CLASS = {
    "privileged": "PrivilegedContainer",
    "hostPID": "HostPIDPod",
    "hostNetwork": "HostNetworkPod",
    "hostIPC": "HostIPCPod",
    "hostPath": "HostPathVolume",   # rule added in 0.5.3 after this check found the gap
}
BADPODS = {   # README "The Bad Pods line-up"
    "everything-allowed": {"privileged", "hostPID", "hostNetwork", "hostIPC", "hostPath"},
    "priv-and-hostpid": {"privileged", "hostPID"},
    "priv": {"privileged"},
    "hostpath": {"hostPath"},
    "hostpid": {"hostPID"},
    "hostnetwork": {"hostNetwork"},
    "hostipc": {"hostIPC"},
    "nothing-allowed": set(),
}
# Kubernetes Goat: manifest -> (scenario, quoted statement, expected KCRO classes or
# attributes with no rule, how the manifest was matched)
GOAT = {
    "scenarios/hunger-check/deployment.yaml": (
        "13 DoS the Memory/CPU resources",
        "This deployment pod has not set any resource limits in the Kubernetes manifests.",
        {"AbsentResourceLimit"}, "named in the guide"),
    "scenarios/system-monitor/deployment.yaml": (
        "4 Container escape to the host system",
        "a pod with extra capabilities and privileges including HostPath",
        {"PrivilegedContainer", "HostPathVolume"}, "inferred from the scenario"),
    "scenarios/internal-proxy/deployment.yaml": (
        "8 NodePort exposed services",
        "Misconfigured NodePort Service configured in Kubernetes Cluster",
        {"NodePortExposure"}, "inferred: the only NodePort Service in the scenarios"),
    "scenarios/health-check/deployment.yaml": (
        "2 DIND (docker-in-docker) exploitation",
        "the containerd.sock mounted in the file system ... from the host system",
        {"HostPathVolume"}, "inferred from the scenario"),
    "scenarios/hunger-check/deployment.yaml#rbac": (
        "16 RBAC least privileges misconfiguration",
        "This deployment has a custom ServiceAccount mapped with an overly permissive policy/privilege.",
        {"overly permissive role"}, "inferred: the only custom ServiceAccount bound to a Role"),
}
NO_RULE = {"overly permissive role"}

P = """PREFIX kcro: <https://w3id.org/kcro#> PREFIX gufo: <http://purl.org/nemo/gufo#>
PREFIX prov: <http://www.w3.org/ns/prov#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""


def corpus(badpods, goat, bp_sha, goat_sha, dest):
    rows = []
    for f in sorted(Path(badpods, "manifests").rglob("*.yaml")):
        rel = f.relative_to(badpods).as_posix()
        rows.append(dict(repo_full_name="badpods/" + rel, path=rel, commit=bp_sha,
                         corpus="badpods", host="github", content=f.read_text()))
    for f in sorted(Path(goat, "scenarios").rglob("*.yaml")):
        rel = f.relative_to(goat).as_posix()
        if "metadata-db" in rel:          # a Helm chart: templates are not rendered
            continue
        rows.append(dict(repo_full_name="goat/" + rel, path=rel, commit=goat_sha,
                         corpus="goat", host="github", content=f.read_text()))
    with open(dest, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    return len(rows)


def findings_by_repo(store):
    """repo label -> {finding classes}, {typed KCRO classes of declared objects}"""
    fnd, typed = defaultdict(set), defaultdict(set)
    q = P + """SELECT ?repo ?cls WHERE {
      ?f gufo:inheresIn ?b ; a ?cls . FILTER(STRSTARTS(STR(?cls), STR(kcro:)))
      { ?b prov:wasDerivedFrom ?r } UNION
      { ?b gufo:isProperPartOf ?p . ?p prov:wasDerivedFrom ?r } UNION
      { ?wm a kcro:WorkloadManagement ; gufo:mediates ?b, ?w . ?w prov:wasDerivedFrom ?r .
        FILTER(?w != ?b) }
      ?r rdfs:label ?repo }"""
    for row in store.query(q):
        fnd[row["repo"].value].add(row["cls"].value.split("#")[1])
    q2 = P + """SELECT ?repo ?cls WHERE { ?o prov:wasDerivedFrom ?r ; a ?cls ; kcro:sourcePath ?p .
      ?r rdfs:label ?repo }"""
    for row in store.query(q2):
        c = row["cls"].value
        typed[row["repo"].value].add(c.split("#")[1] if "#" in c else c)
    return fnd, typed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--badpods", required=True); ap.add_argument("--goat", required=True)
    ap.add_argument("--badpods-commit", required=True); ap.add_argument("--goat-commit", required=True)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    jsonl, ttl = OUT / "exp1-corpus.jsonl", OUT / "exp1-graph.ttl"
    n = corpus(a.badpods, a.goat, a.badpods_commit, a.goat_commit, jsonl)
    print(f"{n} manifest files")
    subprocess.run([sys.executable, str(ROOT / "src/instantiate_kcro.py"), "--jsonl", str(jsonl),
                    "--out", str(ttl)], check=True, cwd=ROOT)
    store = Store(); store.bulk_load(path=str(ttl), format=RdfFormat.TURTLE)
    fnd, typed = findings_by_repo(store)

    # ---- Bad Pods: per manifest and attribute
    cases, cells = [], Counter()
    for row in map(json.loads, open(jsonl)):
        if row["corpus"] != "badpods":
            continue
        repo = row["repo_full_name"]
        cat, kind = repo.split("/")[2], repo.split("/")[3]
        exp = BADPODS[cat]
        got = fnd.get(repo, set())
        is_typed = bool(typed.get(repo))
        for attr, cls in ATTR_CLASS.items():
            want = attr in exp
            if cls is None:
                outcome = "no rule (expected miss)" if want else "-"
            elif not is_typed:
                outcome = "kind not modelled" if want else "-"
            else:
                have = cls in got
                outcome = {(True, True): "TP", (True, False): "FN",
                           (False, True): "FP", (False, False): "TN"}[(want, have)]
            cells[(kind, outcome)] += 1
            cases.append(dict(manifest=repo, kind=kind, configuration=cat, attribute=attr,
                              expected=want, outcome=outcome, kcro_findings=sorted(got)))
    tot = Counter(c["outcome"] for c in cases)
    other = Counter(f for r, fs in fnd.items() if r.startswith("badpods/") for f in fs
                    if f not in ATTR_CLASS.values())

    # ---- Kubernetes Goat
    goat = []
    for key, (scen, quote, want, how) in GOAT.items():
        path = key.split("#")[0]
        repo = "goat/" + path
        got = fnd.get(repo, set())
        res = {}
        for w in sorted(want):
            if w in NO_RULE:
                res[w] = "no rule (expected miss)"
            else:
                res[w] = "found" if w in got else "missed"
        rbac = sorted(f for f in got if f.startswith("Wildcard") or f == "ClusterAdminBinding")
        goat.append(dict(manifest=path, scenario=scen, statement=quote, match=how,
                         expected=res, related_kcro_findings=rbac if "rbac" in key else None,
                         all_kcro_findings=sorted(got)))

    out = dict(inputs={"badpods": a.badpods_commit, "goat": a.goat_commit, "files": n},
               badpods_totals=dict(tot), badpods_by_kind={f"{k}|{o}": v for (k, o), v in sorted(cells.items())},
               badpods_other_findings=dict(other.most_common()), badpods_cases=cases, goat=goat)
    (OUT / "exp1-results.json").write_text(json.dumps(out, indent=1) + "\n")
    print("Bad Pods outcomes:", dict(tot))
    for g in goat:
        print("Goat", g["scenario"], g["expected"], g["related_kcro_findings"] or "")


if __name__ == "__main__":
    main()
