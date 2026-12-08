#!/bin/bash
# rebuild_v050.sh --- rebuild every 0.5.0 graph and result file, in order.
#
#     bash src/rebuild_v050.sh            # core steps, then the two long reasoner runs
#     bash src/rebuild_v050.sh core       # core steps only
#
# Needs the three JSONL corpora (see CHANGELOG-CORPORA.md, section 8), the KubeObjects
# Arrow dataset, and a Java runtime for HermiT. Each step logs its outcome and the run
# continues after a failed step, so one failure does not hide the others. The released
# 0.3.0 graph ontology/kcro-abox.ttl is never written.
set -u
cd "$(dirname "$0")/.."
PY=${PY:-.venv/bin/python}
ONT=ontology; RES=results
STATUS=$RES/rebuild-v050-status.txt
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
step "build rahman"       $PY src/instantiate_kcro.py --jsonl $J_RAHMAN --out $ONT/kcro-abox-rahman-v050.ttl
step "build gitops"       $PY src/instantiate_kcro.py --jsonl $J_GITOPS --out $ONT/kcro-abox-gitops-v050.ttl
step "build gitops-crd"   $PY src/instantiate_kcro.py --jsonl $J_CRD --out $ONT/kcro-abox-gitops-crd-v050.ttl
step "build gitops-topic" $PY src/instantiate_kcro.py --jsonl $J_TOPIC --out $ONT/kcro-abox-gitops-topic-only-v050.ttl
step "build kubeobjects"  $PY src/instantiate_kcro.py --arrow $ARROW --out $ONT/kcro-abox-kubeobjects-v050.ttl
step "build stack"        $PY src/build_abox_partitioned.py --jsonl $J_STACK --out $ONT/kcro-abox-stack-v050.nt \
                              --census-out $RES/census-stack-v050.json

# ---- 2. coverage and relators
step "report rahman"      $PY src/portability_report.py --corpus rahman --jsonl $J_RAHMAN --abox $ONT/kcro-abox-rahman-v050.ttl --out $RES/portability-rahman-v050.json
step "report gitops"      $PY src/portability_report.py --corpus gitops --jsonl $J_GITOPS --abox $ONT/kcro-abox-gitops-v050.ttl --out $RES/portability-gitops-v050.json
step "report gitops-crd"  $PY src/portability_report.py --corpus gitops-crd --jsonl $J_CRD --abox $ONT/kcro-abox-gitops-crd-v050.ttl --out $RES/portability-gitops-crd-v050.json
step "report gitops-topic" $PY src/portability_report.py --corpus gitops-topic-only --jsonl $J_TOPIC --abox $ONT/kcro-abox-gitops-topic-only-v050.ttl --out $RES/portability-gitops-topic-only-v050.json
step "report kubeobjects" $PY src/portability_report.py --corpus kubeobjects --arrow $ARROW --abox $ONT/kcro-abox-kubeobjects-v050.ttl --out $RES/portability-kubeobjects-v050.json
step "report stack"       $PY src/portability_report.py --corpus stack --jsonl $J_STACK --abox $ONT/kcro-abox-stack-v050.nt --out $RES/portability-stack-v050.json

# ---- 3. competency questions: indexed, SPARQL, and the per-file cross-check
for c in rahman gitops kubeobjects; do
    step "cqs $c"         $PY src/cq_runner.py --cqs --abox $ONT/kcro-abox-$c-v050.ttl --out $RES/cqs-$c-v050.json
    step "sparql $c"      $PY src/sparql_cqs.py --abox $ONT/kcro-abox-$c-v050.ttl --compare $RES/cqs-$c-v050.json --out $RES/sparql-$c-v050.json
done
step "sparql stack"       $PY src/sparql_cqs.py --abox $ONT/kcro-abox-stack-v050.nt --out $RES/sparql-stack-v050.json
step "crosscheck rahman"  $PY src/crosscheck_cqs.py --jsonl $J_RAHMAN --compare $RES/cqs-rahman-v050.json --out $RES/crosscheck-rahman-v050.json
step "crosscheck gitops"  $PY src/crosscheck_cqs.py --jsonl $J_GITOPS --compare $RES/cqs-gitops-v050.json --out $RES/crosscheck-gitops-v050.json
step "crosscheck kubeobjects" $PY src/crosscheck_cqs.py --arrow $ARROW --compare $RES/cqs-kubeobjects-v050.json --out $RES/crosscheck-kubeobjects-v050.json

# ---- 4. consistency (HermiT): ontology alone, the smaller graphs, KubeObjects by parts
EMPTY=$(mktemp -t empty).nt; : > "$EMPTY"
step "hermit tbox"        $PY src/consistency_check.py --abox "$EMPTY" --corpus tbox-only --timeout 600
step "hermit rahman"      $PY src/consistency_check.py --abox $ONT/kcro-abox-rahman-v050.ttl --corpus rahman-v050 --timeout 1800
step "hermit gitops"      $PY src/consistency_check.py --abox $ONT/kcro-abox-gitops-v050.ttl --corpus gitops-v050 --timeout 1800
step "hermit gitops-crd"  $PY src/consistency_check.py --abox $ONT/kcro-abox-gitops-crd-v050.ttl --corpus gitops-crd-v050 --timeout 1800
step "hermit gitops-topic" $PY src/consistency_check.py --abox $ONT/kcro-abox-gitops-topic-only-v050.ttl --corpus gitops-topic-only-v050 --timeout 1800
step "hermit kubeobjects by parts" $PY src/consistency_by_parts.py --arrow $ARROW --corpus kubeobjects-v050

# ---- 5. relator samples for the manual precision check (fixed seed)
step "sample rahman"      $PY src/sample_relators.py --corpus rahman --jsonl $J_RAHMAN --per-class 3 --out $RES/precision/relators-rahman.md
step "sample gitops"      $PY src/sample_relators.py --corpus gitops --jsonl $J_GITOPS --per-class 3 --out $RES/precision/relators-gitops.md
step "sample kubeobjects" $PY src/sample_relators.py --corpus kubeobjects --arrow $ARROW --per-class 4 --out $RES/precision/relators-kubeobjects.md

[ "${1:-all}" = core ] && { echo "core steps done"; exit 0; }

# ---- 6. long runs: Stack by parts, and KubeObjects as one graph (expected to time out)
step "hermit stack by parts" $PY src/consistency_by_parts.py --jsonl $J_STACK --corpus stack-v050
step "hermit kubeobjects one graph" $PY src/consistency_check.py --abox $ONT/kcro-abox-kubeobjects-v050.ttl \
                              --corpus kubeobjects-v050 --timeout 2700
echo "all steps done"
