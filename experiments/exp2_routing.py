#!/usr/bin/env python3
"""
Experiment 2: declared ServiceRouting links against the routing a cluster creates.

    python experiments/exp2_routing.py --repo <microservices-demo clone> --commit <sha> \
        --context kind-kcro-exp

KCRO derives ServiceRouting by matching a Service's selector against pod templates in
the same repository and namespace. In a cluster, the endpoints controller lists the pods
a Service selects in its EndpointSlices. This script compares the two on Google's
Online Boutique (microservices-demo), applied to a local kind cluster from
release/kubernetes-manifests.yaml.

Comparisons, as sets of (Service, workload) pairs in the default namespace:
  (a) observed  vs KCRO on the deployed file alone          -> selector fidelity
  (b) observed  vs KCRO on the whole repository, as KCRO maps a corpus
      -> effect of assuming that a repository is applied as a whole
A pod is attributed to its workload through ownerReferences (Pod -> ReplicaSet ->
Deployment); a pod template to its workload through WorkloadManagement.
"""
import argparse, json, subprocess, sys
from pathlib import Path

from pyoxigraph import RdfFormat, Store

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results"
P = """PREFIX kcro: <https://w3id.org/kcro#> PREFIX gufo: <http://purl.org/nemo/gufo#>
PREFIX prov: <http://www.w3.org/ns/prov#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""


def kubectl(ctx, *args):
    r = subprocess.run(["kubectl", "--context", ctx, *args, "-o", "json"], check=True,
                       capture_output=True, text=True)
    return json.loads(r.stdout)


def observed(ctx, ns="default"):
    rs_owner = {i["metadata"]["name"]: (i["metadata"].get("ownerReferences") or [{}])[0].get("name")
                for i in kubectl(ctx, "get", "replicasets", "-n", ns)["items"]}
    pod_wl = {}
    for p in kubectl(ctx, "get", "pods", "-n", ns)["items"]:
        o = (p["metadata"].get("ownerReferences") or [{}])[0]
        wl = rs_owner.get(o.get("name")) if o.get("kind") == "ReplicaSet" else o.get("name")
        pod_wl[p["metadata"]["name"]] = wl or p["metadata"]["name"]
    pairs, ready = set(), {}
    for s in kubectl(ctx, "get", "endpointslices", "-n", ns)["items"]:
        svc = s["metadata"].get("labels", {}).get("kubernetes.io/service-name")
        for e in s.get("endpoints") or []:
            ref = e.get("targetRef") or {}
            if ref.get("kind") == "Pod":
                pair = (svc, pod_wl.get(ref["name"], ref["name"]))
                pairs.add(pair)
                ready[pair] = bool((e.get("conditions") or {}).get("ready"))
    services = {s["metadata"]["name"]: s["spec"].get("type") for s in kubectl(ctx, "get", "services", "-n", ns)["items"]}
    return pairs, ready, services


def declared(jsonl, ttl):
    subprocess.run([sys.executable, str(ROOT / "src/instantiate_kcro.py"), "--jsonl", str(jsonl),
                    "--out", str(ttl)], check=True, cwd=ROOT, capture_output=True)
    st = Store(); st.bulk_load(path=str(ttl), format=RdfFormat.TURTLE)
    q = P + """SELECT DISTINCT ?sl ?wl ?ns WHERE {
      ?sr a kcro:ServiceRouting ; gufo:mediates ?s, ?p . ?s a kcro:Service ; rdfs:label ?sl ; kcro:namespace ?ns .
      ?p a kcro:Pod .
      OPTIONAL { ?wm a kcro:WorkloadManagement ; gufo:mediates ?p, ?w . FILTER(?w != ?p) ?w rdfs:label ?wlab }
      OPTIONAL { ?p rdfs:label ?plab }
      BIND(COALESCE(?wlab, ?plab) AS ?wl) }"""
    pairs = set()
    for r in st.query(q):
        if r["ns"].value == "default":
            pairs.add((r["sl"].value.split("/", 1)[1], r["wl"].value.split("/", 1)[1]))
    return pairs


def write_jsonl(files, root, sha, dest, repo):
    with open(dest, "w") as fh:
        for f in files:
            rel = f.relative_to(root).as_posix()
            fh.write(json.dumps(dict(repo_full_name=repo, path=rel, commit=sha, corpus="exp2",
                                     host="github", content=f.read_text(errors="replace"))) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--commit", required=True)
    ap.add_argument("--context", default="kind-kcro-exp")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    root = Path(a.repo)
    obs, ready, services = observed(a.context)

    one = [root / "release/kubernetes-manifests.yaml"]
    allf = sorted(f for f in root.rglob("*") if f.suffix in (".yaml", ".yml") and ".git" not in f.parts)
    write_jsonl(one, root, a.commit, OUT / "exp2-file.jsonl", "microservices-demo")
    write_jsonl(allf, root, a.commit, OUT / "exp2-repo.jsonl", "microservices-demo")
    dec_file = declared(OUT / "exp2-file.jsonl", OUT / "exp2-file.ttl")
    dec_repo = declared(OUT / "exp2-repo.jsonl", OUT / "exp2-repo.ttl")

    def cmp(dec):
        tp, fp, fn = dec & obs, dec - obs, obs - dec
        return dict(declared=len(dec), observed=len(obs), both=len(tp),
                    declared_only=sorted(map(list, fp)), observed_only=sorted(map(list, fn)),
                    precision=round(len(tp) / len(dec), 4) if dec else None,
                    recall=round(len(tp) / len(obs), 4) if obs else None)

    out = dict(repo_commit=a.commit, files_in_repo=len(allf),
               services=services, observed_pairs=sorted(map(list, obs)),
               observed_not_ready=sorted([list(k) for k, v in ready.items() if not v]),
               a_deployed_file=cmp(dec_file), b_whole_repository=cmp(dec_repo))
    (OUT / "exp2-results.json").write_text(json.dumps(out, indent=1) + "\n")
    for k in ("a_deployed_file", "b_whole_repository"):
        r = out[k]
        print(k, {x: r[x] for x in ("declared", "observed", "both", "precision", "recall")})
        print("   declared only:", r["declared_only"][:12], "| observed only:", r["observed_only"])


if __name__ == "__main__":
    main()
