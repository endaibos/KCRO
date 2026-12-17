#!/usr/bin/env python3
"""
Experiment 3: KCRO against two configuration scanners on the Bad Pods manifests.

    python experiments/exp3_scanners.py --badpods <clone> \
        [--checkov checkov] [--kube-linter kube-linter]

Uses the 128 Bad Pods manifests and their documented labels from Experiment 1
(five attributes: privileged, hostPID, hostNetwork, hostIPC, hostPath). Runs Checkov and
KubeLinter on the same files, maps each tool's checks to the five attributes, and
counts, per manifest and attribute, whether each tool reports the documented setting.
KCRO's outcomes are read from experiments/results/exp1-results.json, so run
exp1_labelled.py first.

Only checks for the five attributes are compared. The tools report many other checks
(probes, resource requests, seccomp, ...) that have no counterpart here, and KCRO
reports findings the tools name differently; neither is counted.
"""
import argparse, json, subprocess
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results"
ATTRS = ["privileged", "hostPID", "hostNetwork", "hostIPC", "hostPath"]

# tool check -> attribute. A tool without a check for an attribute is "no rule".
CHECKOV = {"CKV_K8S_16": "privileged", "CKV_K8S_17": "hostPID",
           "CKV_K8S_19": "hostNetwork", "CKV_K8S_18": "hostIPC"}
KUBE_LINTER = {"privileged-container": "privileged", "host-pid": "hostPID",
               "host-network": "hostNetwork", "host-ipc": "hostIPC",
               "sensitive-host-mounts": "hostPath"}


def version(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return (r.stdout or r.stderr).strip().splitlines()[-1]


def run_checkov(exe, root):
    r = subprocess.run([exe, "-d", str(root / "manifests"), "--framework", "kubernetes",
                        "-o", "json", "--quiet", "--compact"], capture_output=True, text=True)
    d = json.loads(r.stdout)
    d = d if isinstance(d, dict) else d[0]
    hits = defaultdict(set)
    for f in d["results"]["failed_checks"]:
        if f["check_id"] in CHECKOV:
            rel = ("manifests" + f["file_path"]).replace("//", "/")
            hits[rel].add(CHECKOV[f["check_id"]])
    return hits


def run_kube_linter(exe, root):
    r = subprocess.run([exe, "lint", "--add-all-built-in", "--format", "json",
                        str(root / "manifests")], capture_output=True, text=True)
    d = json.loads(r.stdout)
    hits = defaultdict(set)
    for rep in d.get("Reports") or []:
        if rep["Check"] in KUBE_LINTER:
            rel = Path(rep["Object"]["Metadata"]["FilePath"]).resolve().relative_to(root.resolve()).as_posix()
            hits[rel].add(KUBE_LINTER[rep["Check"]])
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--badpods", required=True)
    ap.add_argument("--checkov", default="checkov")
    ap.add_argument("--kube-linter", default="kube-linter")
    a = ap.parse_args()
    root = Path(a.badpods)
    e1 = json.loads((OUT / "exp1-results.json").read_text())
    cases = [c for c in e1["badpods_cases"]]
    tools = {
        "Checkov": (run_checkov(a.checkov, root), set(CHECKOV.values()),
                    version([a.checkov, "--version"])),
        "KubeLinter": (run_kube_linter(a.kube_linter, root), set(KUBE_LINTER.values()),
                       version([a.kube_linter, "version"])),
    }
    rows, totals = [], {t: Counter() for t in ["KCRO", *tools]}
    per_attr = {t: defaultdict(Counter) for t in totals}
    for c in cases:
        rel = c["manifest"].split("/", 1)[1]
        want = c["expected"]
        row = dict(manifest=rel, attribute=c["attribute"], expected=want, KCRO=c["outcome"])
        totals["KCRO"][c["outcome"]] += 1
        per_attr["KCRO"][c["attribute"]][c["outcome"]] += 1
        for t, (hits, covered, _) in tools.items():
            if c["attribute"] not in covered:
                o = "no rule" if want else "-"
            else:
                have = c["attribute"] in hits.get(rel, set())
                o = {(True, True): "TP", (True, False): "FN",
                     (False, True): "FP", (False, False): "TN"}[(want, have)]
            row[t] = o
            totals[t][o] += 1
            per_attr[t][c["attribute"]][o] += 1
        rows.append(row)
    fp_files = {t: sorted({r["manifest"] for r in rows if r[t] == "FP"}) for t in totals}
    agree = sum(1 for r in rows if len({r[t] for t in ["KCRO", "Checkov"]}) == 1)
    out = dict(
        inputs=dict(badpods=e1["inputs"]["badpods"], files=len({r["manifest"] for r in rows})),
        tools={t: v for t, (_, _, v) in tools.items()},
        mapping=dict(Checkov=CHECKOV, KubeLinter=KUBE_LINTER),
        totals={t: dict(v) for t, v in totals.items()},
        per_attribute={t: {k: dict(v) for k, v in d.items()} for t, d in per_attr.items()},
        false_positive_files=fp_files,
        cases=rows)
    (OUT / "exp3-results.json").write_text(json.dumps(out, indent=1) + "\n")
    for t in totals:
        print(f"{t:11s}", dict(totals[t]), "FP files:", fp_files[t])
    for t in totals:
        print(t, {k: dict(v) for k, v in per_attr[t].items()})


if __name__ == "__main__":
    main()
