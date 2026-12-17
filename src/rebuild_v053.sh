#!/bin/bash
# rebuild_v053.sh --- rebuild every 0.5.3 graph and result file, with independent steps
# run in parallel (the same steps as rebuild_v052.sh; about 1 hour on 16 cores, 64 GB).
#
#     bash src/rebuild_v053.sh
#
# Order: the two by-parts consistency runs start at once (they build their own parts
# from the corpora); the graphs are built in parallel; then reports, indexed CQs,
# cross-checks and the reasoner runs in parallel; the SPARQL runs come last and alone,
# so that their timings are taken on an otherwise idle machine. Each step logs its
# outcome; a failed step does not stop the others, but makes the script exit with 1. ontology/kcro-abox.ttl is never written.
set -u
cd "$(dirname "$0")/.."
PY=${PY:-.venv/bin/python}
ONT=ontology; RES=results; V=v053
LOG=$RES/rebuild-$V-logs; mkdir -p $LOG
STATUS=$RES/rebuild-$V-status.txt
: > "$STATUS"

step() {                       # step <label> <command...>; output to its own log file
    local label=$1; shift
    local t0=$(date +%s) f=$LOG/$(echo "$label" | tr ' /' '__').log
    if "$@" > "$f" 2>&1; then r=ok; else r="FAILED ($?)"; fi
    echo "$(date '+%H:%M:%S') $label: $r, $(( $(date +%s) - t0 )) s" | tee -a "$STATUS"
}

J_RAHMAN=rahman/corpora/rahman.jsonl
J_GITOPS=gitops/corpora/gitops.jsonl
J_CRD=gitops/corpora/gitops-crd.jsonl
J_TOPIC=gitops/corpora/gitops-topic-only.jsonl
J_STACK=stack/corpora/stack.jsonl
ARROW=data/k8s_dataset
echo "$(date '+%H:%M:%S') start" | tee -a "$STATUS"

# ---- long reasoner runs that need no prebuilt graph
step "hermit stack by parts"       $PY src/consistency_by_parts.py --jsonl $J_STACK --corpus stack-$V &
step "hermit kubeobjects by parts" $PY src/consistency_by_parts.py --arrow $ARROW --corpus kubeobjects-$V &

# ---- 1. graphs, in parallel
step "build rahman"       $PY src/instantiate_kcro.py --jsonl $J_RAHMAN --out $ONT/kcro-abox-rahman-$V.ttl &
step "build gitops"       $PY src/instantiate_kcro.py --jsonl $J_GITOPS --out $ONT/kcro-abox-gitops-$V.ttl &
step "build gitops-crd"   $PY src/instantiate_kcro.py --jsonl $J_CRD --out $ONT/kcro-abox-gitops-crd-$V.ttl &
step "build gitops-topic" $PY src/instantiate_kcro.py --jsonl $J_TOPIC --out $ONT/kcro-abox-gitops-topic-only-$V.ttl &
step "build kubeobjects"  $PY src/instantiate_kcro.py --arrow $ARROW --out $ONT/kcro-abox-kubeobjects-$V.ttl &
step "build stack"        $PY src/build_abox_partitioned.py --jsonl $J_STACK --out $ONT/kcro-abox-stack-$V.nt \
                              --census-out $RES/census-stack-$V.json &
B=$(jobs -p | tail -6); for p in $B; do wait $p; done

# ---- 2. reports, indexed CQs, cross-checks, reasoner, in parallel
step "report rahman"       $PY src/portability_report.py --corpus rahman --jsonl $J_RAHMAN --abox $ONT/kcro-abox-rahman-$V.ttl --out $RES/portability-rahman-$V.json &
step "report gitops"       $PY src/portability_report.py --corpus gitops --jsonl $J_GITOPS --abox $ONT/kcro-abox-gitops-$V.ttl --out $RES/portability-gitops-$V.json &
step "report gitops-crd"   $PY src/portability_report.py --corpus gitops-crd --jsonl $J_CRD --abox $ONT/kcro-abox-gitops-crd-$V.ttl --out $RES/portability-gitops-crd-$V.json &
step "report gitops-topic" $PY src/portability_report.py --corpus gitops-topic-only --jsonl $J_TOPIC --abox $ONT/kcro-abox-gitops-topic-only-$V.ttl --out $RES/portability-gitops-topic-only-$V.json &
step "report kubeobjects"  $PY src/portability_report.py --corpus kubeobjects --arrow $ARROW --abox $ONT/kcro-abox-kubeobjects-$V.ttl --out $RES/portability-kubeobjects-$V.json &
step "report stack"        $PY src/portability_report.py --corpus stack --jsonl $J_STACK --abox $ONT/kcro-abox-stack-$V.nt --out $RES/portability-stack-$V.json &
J_kubeobjects="--arrow $ARROW"; J_rahman="--jsonl $J_RAHMAN"; J_gitops="--jsonl $J_GITOPS"
for c in rahman gitops kubeobjects; do       # each cross-check starts when its own CQ run has finished
    eval "src_in=\$J_$c"
    ( rm -f $RES/cqs-$c-$V.json
      step "cqs $c"        $PY src/cq_runner.py --cqs --abox $ONT/kcro-abox-$c-$V.ttl --out $RES/cqs-$c-$V.json
      if [ -s $RES/cqs-$c-$V.json ]; then
          step "crosscheck $c" $PY src/crosscheck_cqs.py $src_in --compare $RES/cqs-$c-$V.json --out $RES/crosscheck-$c-$V.json
      fi ) &
done
rm -f $RES/cqs-stack-$V.json; step "cqs stack" $PY src/cq_runner.py --cqs --abox $ONT/kcro-abox-stack-$V.nt --out $RES/cqs-stack-$V.json &
EMPTY=$(mktemp -t empty).nt; : > "$EMPTY"
step "hermit tbox"         $PY src/consistency_check.py --abox "$EMPTY" --corpus tbox-only --timeout 600 &
step "hermit rahman"       $PY src/consistency_check.py --abox $ONT/kcro-abox-rahman-$V.ttl --corpus rahman-$V --timeout 1800 &
step "hermit gitops"       $PY src/consistency_check.py --abox $ONT/kcro-abox-gitops-$V.ttl --corpus gitops-$V --timeout 1800 &
step "hermit gitops-crd"   $PY src/consistency_check.py --abox $ONT/kcro-abox-gitops-crd-$V.ttl --corpus gitops-crd-$V --timeout 1800 &
step "hermit gitops-topic" $PY src/consistency_check.py --abox $ONT/kcro-abox-gitops-topic-only-$V.ttl --corpus gitops-topic-only-$V --timeout 1800 &
onegraph() {                   # expected to time out (paper, Table 7); only that outcome is accepted
    local f=$RES/consistency-kubeobjects-$V.json; rm -f "$f"
    $PY src/consistency_check.py --abox $ONT/kcro-abox-kubeobjects-$V.ttl --corpus kubeobjects-$V --timeout 2700
    local rc=$?
    if [ $rc -ne 0 ] && grep -q '"verdict": "timeout"' "$f" 2>/dev/null; then echo "expected timeout"; return 0; fi
    return $rc
}
step "hermit kubeobjects one graph" onegraph &
step "precision items"     $PY src/check_precision_v053.py &
wait

# ---- 3. SPARQL, alone, for clean timings (compared with the indexed answers)
for c in rahman gitops kubeobjects; do
    step "sparql $c"       $PY src/sparql_cqs.py --abox $ONT/kcro-abox-$c-$V.ttl --compare $RES/cqs-$c-$V.json --out $RES/sparql-$c-$V.json
done
step "sparql stack"        $PY src/sparql_cqs.py --abox $ONT/kcro-abox-stack-$V.nt --compare $RES/cqs-stack-$V.json --out $RES/sparql-stack-$V.json
step "void description" env GIT="${GIT:-git}" $PY src/make_void.py --version $V --out $ONT/kcro-void.ttl
echo "$(date '+%H:%M:%S') all steps done" | tee -a "$STATUS"
# Any failed step makes the script exit with status 1. The reasoner run on the whole
# KubeObjects graph counts as successful only if it ended in the expected timeout.
n=$(grep -c FAILED "$STATUS")
if [ "$n" -gt 0 ]; then echo "$n step(s) failed; see $LOG" | tee -a "$STATUS"; exit 1; fi
