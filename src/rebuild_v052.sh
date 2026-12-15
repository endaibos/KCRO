#!/bin/bash
# rebuild_v052.sh --- rebuild every 0.5.2 graph and result file, in order.
#
#     bash src/rebuild_v052.sh            # core steps, then the two long reasoner runs
#     bash src/rebuild_v052.sh core       # core steps only
#
# Needs the three JSONL corpora (see CHANGELOG-CORPORA.md, section 8), the KubeObjects
# Arrow dataset, and a Java runtime for HermiT. Each step logs its outcome and the run
# continues after a failed step, so one failure does not hide the others. The released
# 0.3.0 graph ontology/kcro-abox.ttl is never written.
set -u
cd "$(dirname "$0")/.."
PY=${PY:-.venv/bin/python}
ONT=ontology; RES=results
STATUS=$RES/rebuild-v052-status.txt
: > "$STATUS"

step() {                       # step <label> <command...>
    local label=$1; shift
    local t0=$(date +%s)
    echo "=== $(date '+%H:%M:%S') $label"
    if "$@"; then r=ok; else r="FAILED ($?)"; fi
    echo "$(date '+%H:%M:%S') $label: $r, $(( $(date +%s) - t0 )) s" | tee -a "$STATUS"
}

J_RAHMAN=rahman/corpora/rahman.jsonl
J_GITOPS=gitops/corpora/gitops.jsonl
J_CRD=gitops/corpora/gitops-crd.jsonl
J_TOPIC=gitops/corpora/gitops-topic-only.jsonl
J_STACK=stack/corpora/stack.jsonl
ARROW=data/k8s_dataset

# ---- 1. graphs
step "build rahman"       $PY src/instantiate_kcro.py --jsonl $J_RAHMAN --out $ONT/kcro-abox-rahman-v052.ttl
step "build gitops"       $PY src/instantiate_kcro.py --jsonl $J_GITOPS --out $ONT/kcro-abox-gitops-v052.ttl
step "build gitops-crd"   $PY src/instantiate_kcro.py --jsonl $J_CRD --out $ONT/kcro-abox-gitops-crd-v052.ttl
step "build gitops-topic" $PY src/instantiate_kcro.py --jsonl $J_TOPIC --out $ONT/kcro-abox-gitops-topic-only-v052.ttl
step "build kubeobjects"  $PY src/instantiate_kcro.py --arrow $ARROW --out $ONT/kcro-abox-kubeobjects-v052.ttl
step "build stack"        $PY src/build_abox_partitioned.py --jsonl $J_STACK --out $ONT/kcro-abox-stack-v052.nt \
                              --census-out $RES/census-stack-v052.json

# ---- 2. coverage and relators
step "report rahman"      $PY src/portability_report.py --corpus rahman --jsonl $J_RAHMAN --abox $ONT/kcro-abox-rahman-v052.ttl --out $RES/portability-rahman-v052.json
step "report gitops"      $PY src/portability_report.py --corpus gitops --jsonl $J_GITOPS --abox $ONT/kcro-abox-gitops-v052.ttl --out $RES/portability-gitops-v052.json
step "report gitops-crd"  $PY src/portability_report.py --corpus gitops-crd --jsonl $J_CRD --abox $ONT/kcro-abox-gitops-crd-v052.ttl --out $RES/portability-gitops-crd-v052.json
step "report gitops-topic" $PY src/portability_report.py --corpus gitops-topic-only --jsonl $J_TOPIC --abox $ONT/kcro-abox-gitops-topic-only-v052.ttl --out $RES/portability-gitops-topic-only-v052.json
step "report kubeobjects" $PY src/portability_report.py --corpus kubeobjects --arrow $ARROW --abox $ONT/kcro-abox-kubeobjects-v052.ttl --out $RES/portability-kubeobjects-v052.json
step "report stack"       $PY src/portability_report.py --corpus stack --jsonl $J_STACK --abox $ONT/kcro-abox-stack-v052.nt --out $RES/portability-stack-v052.json

# ---- 3. competency questions: indexed, SPARQL, and the per-file cross-check
for c in rahman gitops kubeobjects; do
    step "cqs $c"         $PY src/cq_runner.py --cqs --abox $ONT/kcro-abox-$c-v052.ttl --out $RES/cqs-$c-v052.json
    step "sparql $c"      $PY src/sparql_cqs.py --abox $ONT/kcro-abox-$c-v052.ttl --compare $RES/cqs-$c-v052.json --out $RES/sparql-$c-v052.json
done
# the indexed implementation needs about 7 GB for the Stack graph (added 2026-12-15;
# before that the Stack SPARQL answers had no comparison)
step "cqs stack"          $PY src/cq_runner.py --cqs --abox $ONT/kcro-abox-stack-v052.nt --out $RES/cqs-stack-v052.json
step "sparql stack"       $PY src/sparql_cqs.py --abox $ONT/kcro-abox-stack-v052.nt --compare $RES/cqs-stack-v052.json --out $RES/sparql-stack-v052.json
step "crosscheck rahman"  $PY src/crosscheck_cqs.py --jsonl $J_RAHMAN --compare $RES/cqs-rahman-v052.json --out $RES/crosscheck-rahman-v052.json
step "crosscheck gitops"  $PY src/crosscheck_cqs.py --jsonl $J_GITOPS --compare $RES/cqs-gitops-v052.json --out $RES/crosscheck-gitops-v052.json
step "crosscheck kubeobjects" $PY src/crosscheck_cqs.py --arrow $ARROW --compare $RES/cqs-kubeobjects-v052.json --out $RES/crosscheck-kubeobjects-v052.json

# ---- 4. consistency (HermiT): ontology alone, the smaller graphs, KubeObjects by parts
EMPTY=$(mktemp -t empty).nt; : > "$EMPTY"
step "hermit tbox"        $PY src/consistency_check.py --abox "$EMPTY" --corpus tbox-only --timeout 600
step "hermit rahman"      $PY src/consistency_check.py --abox $ONT/kcro-abox-rahman-v052.ttl --corpus rahman-v052 --timeout 1800
step "hermit gitops"      $PY src/consistency_check.py --abox $ONT/kcro-abox-gitops-v052.ttl --corpus gitops-v052 --timeout 1800
step "hermit gitops-crd"  $PY src/consistency_check.py --abox $ONT/kcro-abox-gitops-crd-v052.ttl --corpus gitops-crd-v052 --timeout 1800
step "hermit gitops-topic" $PY src/consistency_check.py --abox $ONT/kcro-abox-gitops-topic-only-v052.ttl --corpus gitops-topic-only-v052 --timeout 1800
step "hermit kubeobjects by parts" $PY src/consistency_by_parts.py --arrow $ARROW --corpus kubeobjects-v052

# ---- 5. relator samples: judged on the 0.5.0 graphs (results/precision/). They are not
# redrawn, which would replace the judged items; check_precision_v052.py confirms that
# every judged relator is still in the 0.5.2 graphs, unchanged.
step "precision items"    $PY src/check_precision_v052.py

[ "${1:-all}" = core ] && { echo "core steps done"; exit 0; }

# ---- 6. long runs: Stack by parts, and KubeObjects as one graph (expected to time out)
step "hermit stack by parts" $PY src/consistency_by_parts.py --jsonl $J_STACK --corpus stack-v052
step "hermit kubeobjects one graph" $PY src/consistency_check.py --abox $ONT/kcro-abox-kubeobjects-v052.ttl \
                              --corpus kubeobjects-v052 --timeout 2700
echo "all steps done"
