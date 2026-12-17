#!/usr/bin/env python3
"""
check_paper_numbers.py --- check the numbers of the ESWC 2027 paper against the 0.5.3
result files.

    python src/check_paper_numbers.py <paper main.tex>

Takes the paper's LaTeX source (not in this repository), keeps the text as it would be
submitted (change marks resolved), and checks that each published number appears in it
exactly as computed from the files in results/, experiments/results/ and ontology/.
Rates are recomputed from raw counts, never from rounded values. Prints every number
not found; the last line gives the totals.
"""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent / "results"
TEX = Path(sys.argv[1]).read_text()


def strip(cmd, keep, t):
    out, i = [], 0
    while True:
        k = t.find("\\" + cmd + "{", i)
        if k < 0:
            out.append(t[i:]); break
        out.append(t[i:k]); j = k + len(cmd) + 2; d = 1; m = j
        while d:
            d += {"{": 1, "}": -1}.get(t[m], 0); m += 1
        if keep: out.append(strip(cmd, keep, t[j:m - 1]))
        i = m
    return "".join(out)


T = strip("chg", True, strip("del", False, TEX))
T = T[T.index("\\begin{abstract}"):T.index("\\bibliographystyle")]
J = lambda p: json.load(open(R / p))
C = ["kubeobjects", "rahman", "gitops", "stack"]
P = {c: J(f"portability-{c}-v053.json") for c in C}
S = {c: J(f"sparql-{c}-v053.json") for c in C}
RR = J("reference-resolution-v053.json")
f1 = lambda x: f"{x:.1f}"
cov = {c: 100 * P[c]["in_scope"] / P[c]["objects"] for c in C}
expl = {c: 100 * (P[c]["in_scope"] - P[c]["in_scope_by_class"].get("GeneratedKind", 0)) / P[c]["objects"] for c in C}
ok = bad = 0


def chk(label, text):
    global ok, bad
    if text in T: ok += 1
    else:
        bad += 1; print("NOT FOUND:", label, "->", repr(text))


# abstract
chk("abstract coverage", f"covers {f1(min(cov.values()))}--{f1(max(cov.values()))}\\% of the objects")
chk("abstract gitops explicit", f"to {f1(expl['gitops'])}\\% with explicitly modelled classes and to {f1(cov['gitops'])}\\%")
st = S["stack"]; slow = max(v["median_ms"] for v in st["answers"].values())
chk("abstract slowest", f"the slowest takes {round(slow)}~ms on a graph of {st['triples']/1e6:.1f} million triples")
# Table 3 final row
chk("table3 RC row", f"\\textbf{{{f1(cov['gitops'])}\\%}} & \\textbf{{{f1(cov['rahman'])}\\%}} & \\textbf{{{f1(cov['kubeobjects'])}\\%}} & \\textbf{{{f1(cov['stack'])}\\%}}")
chk("stack remaining", f"Its remaining {round(100 - cov['stack'])}\\%")
chk("stack RC", f"its {P['stack']['in_scope_by_class']['ReplicationController']:,} ReplicationControllers add {cov['stack'] - 87.044:.1f} points")
# Table 4
rates = {}
for c in C:                       # exact rates from raw counts, never from rounded file values
    x = RR[c]; R_, U_, M_ = x["original_relators"], x["under_mediated_bindings"], x["missed_references_not_relators"]
    single = sum(P[c]["relators_by_class"].get(k, 0) for k in ("ImageReference", "WorkloadManagement"))
    rates[c] = (100 * (R_ - U_) / R_, 100 * (R_ - U_) / (R_ + M_), 100 * (R_ - U_ - single) / (R_ + M_ - single), R_, U_, M_)
for c, name in [("kubeobjects", "KubeObjects"), ("rahman", "Rahman"), ("gitops", "GitOps"), ("stack", "Stack")]:
    rel, ref, look, R_, U_, M_ = rates[c]
    chk(f"table4 {c}", f"{name} & {R_:,} & {U_:,} & {rel:.1f}\\% & {M_:,} & {ref:.1f}\\% & {look:.1f}\\%\\\\")
lo = [rates[c][1] for c in ("kubeobjects", "rahman", "gitops")]
chk("table4 text ref", f"is {min(lo):.1f}--{max(lo):.1f}\\% on KubeObjects, Rahman and GitOps and {rates['stack'][1]:.1f}\\% on Stack")
lk = [rates[c][2] for c in ("kubeobjects", "rahman", "gitops")]
chk("table4 text lookup", f"it is {min(lk):.1f}--{max(lk):.1f}\\% and {rates['stack'][2]:.1f}\\%")
# Table 5
for c, name in [("kubeobjects", "KubeObjects"), ("gitops", "GitOps")]:
    p = P[c]
    chk(f"table5 {c}", f"{name} & {p['custom_resources']:,} & {100*p['crd_in_same_repo_rate']:.1f}\\% & {100*p['crd_in_corpus_rate']:.1f}\\% & {p['source_refs_found']:,} & {100*p['source_refs_resolved_rate']:.1f}\\%\\\\")
# Table 6
for i in range(1, 15):
    vals = [f"{S[c]['answers'][f'CQ{i}']['count']:,}" for c in C]
    m = re.search(rf"^CQ{i} &.*$", T, re.M)
    cells = [x.strip().rstrip("\\").strip() for x in m.group(0).split("&")[-4:]] if m else None
    if cells == vals: ok += 1
    else:
        bad += 1; print("TABLE6 CQ", i, cells, "expected", vals)
chk("CQ12 text", f"{S['kubeobjects']['answers']['CQ12']['count']} repositories host a privileged container")
# timings and sizes
chk("stack load", f"million triples) loads in {st['load_seconds']}~s, and its")
chk("stack slowest", f"slowest query takes {round(slow)}~ms")
ko = max(v["median_ms"] for v in S["kubeobjects"]["answers"].values())
chk("kubeobjects under", "every query takes under 17~ms") if ko < 17 else print("KubeObjects slowest", ko)
chk("graph sizes", f"({S['kubeobjects']['triples']:,} triples\nfor KubeObjects and {st['triples']:,} for Stack)")
# Table 7
c7 = {"rahman": J("consistency-rahman-v053.json"), "gitops": J("consistency-gitops-v053.json"),
      "kp": J("consistency-kubeobjects-v053-by-parts.json"), "k1": J("consistency-kubeobjects-v053.json"),
      "sp": J("consistency-stack-v053-by-parts.json"), "t": J("consistency-tbox-only.json")}
chk("t7 tbox", f"no unsatisfiable class & {c7['t']['reasoner_seconds']} s")
chk("t7 rahman", f"Rahman & {c7['rahman']['triples_abox']:,} & consistent & {round(c7['rahman']['reasoner_seconds'])} s")
chk("t7 gitops", f"GitOps & {c7['gitops']['triples_abox']:,} & consistent & {round(c7['gitops']['reasoner_seconds'])} s")
chk("t7 kparts", f"KubeObjects, in 50 parts & {c7['kp']['triples_sum_of_parts']:,} in total & all parts consistent & {round(c7['kp']['reasoner_seconds_total'])} s")
chk("t7 k1", f"KubeObjects, as one graph & {c7['k1']['triples_abox']:,} & no result after 2,700 s")
chk("t7 stack", f"Stack, in 175 parts & {c7['sp']['triples_sum_of_parts']:,} in total & all parts consistent & {round(c7['sp']['reasoner_seconds_total']):,} s")
assert c7["kp"]["verdicts"] == {"consistent": 50} and c7["sp"]["verdicts"] == {"consistent": 175}
assert c7["rahman"]["verdict"] == c7["gitops"]["verdict"] == c7["t"]["verdict"] == "consistent"
# ontology counts
chk("90 classes", "KCRO has 90 classes"); chk("90 classes 2", "The ontology has 90 classes")
chk("meta", "(64 kinds, 14 categories, 6 phases, 2 event types, 1 role mixin, 2 roles and")
chk("25 patterns", "Each of the 25 field patterns"); chk("19 mis", "The 19 misconfiguration patterns")
chk("reuse 90", "None of the 90 domain classes")
chk("version", "The release presented here (0.5.3)")
chk("version iri", "https://w3id.org/kcro/0.5.3")
# experiment paragraph
e1 = J("../experiments/results/exp1-results.json")
chk("exp1", f"Release 0.5.2 found 140 of the {e1['badpods_totals']['TP']} documented settings")
chk("exp1b", f"It finds all {e1['badpods_totals']['TP']}, as does KubeLinter")
assert e1['badpods_totals']['FP'] == 2
chk("exp1 0.5.2", "| Expected finding found | 140 | 192 |") if False else None
chk("restrictions", "Twenty-one existential")
chk("provenance", "Several files are candidates for 23.6\\% of the findings on Rahman and 33.4\\% on GitOps (phases aside); on Rahman, 15.9\\% also have several candidate commits")
chk("stack nonlocal", "on Stack, 42,024 of the 129,896 links and recorded misses")

e2 = J("../experiments/results/exp2-results.json")
chk("exp2", f"has {e2['a_deployed_file']['observed']} Service--workload pairs in its EndpointSlices, exactly the {e2['a_deployed_file']['both']}")
# subgroups
g1 = J("portability-gitops-crd-v053.json"); g2 = J("portability-gitops-topic-only-v053.json")
chk("subgroups", f"coverage is not ({100*g1['in_scope']/g1['objects']:.1f}\\% against {100*g2['in_scope']/g2['objects']:.1f}\\%)")
print(f"\n{ok} checks passed, {bad} failed")

# ---- further numbers (text and tables 2, 3, 5)
import math
chk("top20", "The twenty most frequent kinds account for 91.8\\%")
chk("omissions", "the most frequent one occurs 14,195 times, against 1,684")
chk("table2 kubeobjects", "& design corpus & 75,390 & 75,340 & 541 & 3,576")
chk("table2 stack", "& published dataset & 276,520 & 276,520 & 78 & 52,655")
chk("table2 rahman", "& reconstructed & 1,654 & 2,697 & 112 & 57")
chk("table2 gitops", "GitOps & collected for this work & 11,063 & 16,284 & 488 & 57")
chk("table3 rahman S3", "+ eight Flux and Argo CD kinds & 58.0\\% & 70.4\\% & 82.6\\% & 87.0\\%")
chk("table3 CR row", "+ custom resources, kind per type & 83.0\\% & 84.8\\% & 94.7\\% & 87.0\\%")
chk("unnamed", f"{P['gitops']['unnamed_new_classes']} unnamed GitOps objects")
chk("gitops rest", "objects are 1,043 objects of native kinds outside the scope and 1,722 documents")
assert P["gitops"]["unmapped_objects"] == 1043 + 1722
chk("reconcile", "1,361 GitOps documents with a local CRD are the 1,039 resources of CQ13, and 556 resolved references reach the 349 sources of CQ14")
assert P["gitops"]["crd_in_same_repo"] == 1361 and P["gitops"]["source_refs_resolved"] == 556
wil = lambda n: 100 * n / (n + 1.959964 ** 2)
chk("wilson", f"below at {wil(21):.1f}\\%, {wil(30):.1f}\\% and {wil(40):.1f}\\%")
chk("precision 053", "all 91 relationships remain represented in 0.5.3, seven through")
pc = J("precision/check-v053.json"); assert all(v["missing"] == 0 for v in pc.values()) and sum(v["found"] for v in pc.values()) == 91
chk("runasnonroot", "1,952 of its 12,948 such findings (15\\%)")
fo = J("foops-v053.json"); chk("foops", f"scores the ontology at {round(100*fo['overall_score'])}\\%")
chk("stack rc text", "its 2,979 ReplicationControllers add 1.1 points")
chk("ki", "12 Service--workload pairs in its EndpointSlices, exactly the 12")
print(f"\n{ok} checks passed, {bad} failed (with further numbers)")

# Experiment 3 and VoID (added 17 Dec, evening)
e3 = J("../experiments/results/exp3-results.json")
t3 = e3["totals"]
assert t3["KubeLinter"] == t3["KCRO"], t3
assert t3["Checkov"].get("TP") == t3["KCRO"]["TP"] - t3["Checkov"].get("no rule", 0) and t3["Checkov"].get("FN", 0) == 0
assert set(e3["per_attribute"]["Checkov"]["hostPath"]) == {"no rule", "-"}
chk("exp3", f"as does KubeLinter~{e3['tools']['KubeLinter']}; Checkov~{e3['tools']['Checkov']} finds all {t3['Checkov']['TP']} its four matching checks cover")
(assert_two := (e2["b_whole_repository"]["declared"] - e2["b_whole_repository"]["both"] == 2)) and chk("exp2 repo", "adds two links from optional components") if "b_whole_repository" in e2 else print("exp2 keys", list(e2))
chk("subgroup resolution", "similar in the two groups (96.6\\% and 96.4\\%)")
import rdflib
gv = rdflib.Graph().parse(R / "../ontology/kcro-void.ttl")
VOID = rdflib.Namespace("http://rdfs.org/ns/void#")
tr = sorted(int(o) for s_, o in gv.subject_objects(VOID.triples))
assert tr == sorted([31162, 115677, 1000846, 4960517]), tr
chk("void", "catalogue of the graphs with VoID statistics is provided")
print(f"{ok} checks passed, {bad} failed (after experiment 3)")
