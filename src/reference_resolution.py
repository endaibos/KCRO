"""Share of original references that find a target, counted per reference.

The relator table counts relators. For everything except RBAC bindings, a relator
is created only when its target is found, so a reference whose target has no
manifest never enters that count. Since 0.5.2 such a reference is recorded as
kcro:unresolvedReference on the referring object. This script adds those back:

    resolved   = original relators that mediate at least two entities
    missed     = unresolvedReference values on objects that are not bindings
                 (binding misses are already counted as under-mediated relators),
                 excluding Flux source references (reported separately)
    rate       = resolved / (resolved + under-mediated bindings + missed)

Label selectors that match nothing are not recorded anywhere, so the rate is
still an upper bound on resolution among all references.

ImageReference and WorkloadManagement never need a second manifest: the image
individual is created from the image name and the pod template from its workload,
so they always resolve. lookup_rate leaves both out of numerator and denominator:

    lookup_rate = (resolved - single) / (relators + missed - single)

where single counts the relators of those two classes. It is a sensitivity
figure over the same graph units, not a count per source reference: one selector
can give several relators, and a selector that matches nothing gives none.

Usage: python src/reference_resolution.py [--version v053]  -> results/reference-resolution-<version>.json
"""
import json
import re
from collections import Counter
from pathlib import Path

from rdflib import Graph, Namespace, RDF

K = "https://w3id.org/kcro#"
KN = Namespace(K)
ROOT = Path(__file__).resolve().parent.parent
BINDINGS = {K + "RoleBinding", K + "ClusterRoleBinding"}
SINGLE_DECLARATION = ("ImageReference", "WorkloadManagement")
FLUX_SOURCES = {"GitRepository", "OCIRepository", "HelmRepository", "Bucket",
                "ExternalArtifact", "HelmChart"}
CORPORA = {
    "kubeobjects": "ontology/kcro-abox-kubeobjects-{v}.ttl",
    "rahman": "ontology/kcro-abox-rahman-{v}.ttl",
    "gitops": "ontology/kcro-abox-gitops-{v}.ttl",
    "stack": "ontology/kcro-abox-stack-{v}.nt",
}

NT = re.compile(r'^<([^>]*)> <([^>]*)> (<[^>]*>|"(?:[^"\\]|\\.)*")')


def facts_from_nt(path):
    """Binding subjects and (subject, target-kind) pairs, streamed from N-Triples."""
    bindings, unres = set(), []
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = NT.match(line)
            if not m:
                continue
            s, p, o = m.groups()
            if p == str(RDF.type) and o[1:-1] in BINDINGS:
                bindings.add(s)
            elif p == K + "unresolvedReference":
                unres.append((s, o[1:-1].split("/")[0]))
    return bindings, unres


def facts_from_ttl(path):
    g = Graph()
    g.parse(path)
    bindings = {str(s) for b in BINDINGS for s in g.subjects(RDF.type, KN[b[len(K):]])}
    unres = [(str(s), str(o).split("/")[0]) for s, o in g.subject_objects(KN.unresolvedReference)]
    return bindings, unres


def main():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--version", default="v053")
    v = ap.parse_args().version
    out = {}
    for corpus, rel in CORPORA.items():
        rel = rel.format(v=v)
        path = ROOT / rel
        port = json.load(open(ROOT / f"results/portability-{corpus}-{v}.json"))
        total, under = port["relators_total"], port["relators_under_mediated"]
        bindings, unres = (facts_from_nt if rel.endswith(".nt") else facts_from_ttl)(path)
        missed = Counter(k for s, k in unres if s not in bindings and k not in FLUX_SOURCES)
        n_missed = sum(missed.values())
        resolved = total - under
        refs = total + n_missed
        single = sum(port["relators_by_class"].get(c, 0) for c in SINGLE_DECLARATION)
        out[corpus] = {
            "original_relators": total,
            "resolved_relators": resolved,
            "under_mediated_bindings": under,
            "missed_references_not_relators": n_missed,
            "missed_by_target_kind": dict(missed.most_common()),
            "references": refs,
            "relator_rate": round(resolved / total, 4),
            "reference_rate": round(resolved / refs, 4),
            "single_declaration_relators": single,
            "lookup_rate": round((resolved - single) / (refs - single), 4),
        }
        print(f"{corpus:12} relators {total:>7} resolved {resolved:>7} "
              f"missed {n_missed:>6} -> relator rate {resolved/total:.1%}, "
              f"reference rate {resolved/refs:.1%}, lookup rate {(resolved-single)/(refs-single):.1%}  "
              f"{dict(missed.most_common())}")
    dest = ROOT / f"results/reference-resolution-{v}.json"
    dest.write_text(json.dumps(out, indent=2) + "\n")
    print("wrote", dest.relative_to(ROOT))


if __name__ == "__main__":
    main()
