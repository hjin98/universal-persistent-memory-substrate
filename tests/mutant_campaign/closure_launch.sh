#!/usr/bin/env bash
# closure_launch.sh: launcher template for two concurrent mutdriver_merged6.py campaigns (answers the
# launcher clause of F-S16CM6-09). Each child's own exit status is waited for and recorded; the DONE
# file is written only after both children have exited, names both statuses and the aggregate, and the
# launcher exits 0 only when both children published passing reports from this invocation and DONE was
# published. DONE names the private run directory containing the original reports and logs. Exits: 0 PASS,
# 1 FAIL, 2 invalid input, 3 the DONE file could not be published, 130 interrupted. Driver exits: 0 PASS,
# 1 FAIL, 2 invalid input, 3 driver error. Every variable below can be overridden from the environment
# (WRAP may be set empty). Run it directly: a wrapper that prints after it hides its status (F-S16CM7-09).
set -u

# ---- campaign parameters -------------------------------------------------------------------------
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd) || exit 2
R=${R:-$(dirname "$(git -C "$HERE" rev-parse --path-format=absolute --git-common-dir)")}   # the main checkout
E=${E:-$R/.dev/env}                                 # Python environment (and PostgreSQL in $E/bin)
L=${L:-$R/.dev/logs}                                # logs, per-campaign mutant logs and the DONE file
M=${M:-$R/.dev/wip/i16c/r9}                         # driver, selections and bindings
TREE=${TREE:-$R/.dev/wt16m}                         # the work tree under test (read once, into a snapshot)
DRIVER=${DRIVER:-$M/mutdriver_merged6.py}
CAMPAIGN=${CAMPAIGN:-closure7}                      # DONE file: $L/$CAMPAIGN.DONE
UPMS_EXPECT_HEAD=${UPMS_EXPECT_HEAD:-}              # commit under test (required unless ALLOW_NO_HEAD=1)
OUT_DIR=${OUT_DIR:-tests}                           # reports, relative to TREE
OUT_PREFIX=${OUT_PREFIX:-review_mutants_result_increment_16c_}
A_NAME=${A_NAME:-${CAMPAIGN}s}
A_SELECT=${A_SELECT:-$M/closure6_serving.txt}
A_EXPECT=${A_EXPECT:-$M/serving_expect6.json}
A_SITES=${A_SITES:-1}                               # UPMS_REQUIRE_SITES for child A
A_TITLE=${A_TITLE:-"Serving and contract mutants, driver v6"}
A_NOTE=${A_NOTE:-"serving and contract mutants bound a priori to class, assertion site and exception"}
B_NAME=${B_NAME:-${CAMPAIGN}t}
B_SELECT=${B_SELECT:-$M/closure6_tap.txt}
B_EXPECT=${B_EXPECT:-$M/tap_expect6.json}
B_SITES=${B_SITES:-1}
B_TITLE=${B_TITLE:-"Write tap mutants, driver v6"}
B_NOTE=${B_NOTE:-"write tap mutants bound to class, assertion site and exception"}
WRAP=${WRAP-systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 nice -n 19 ionice -c 3}
# ---------------------------------------------------------------------------------------------------

mkdir -p "$L" || exit 3
L=$(cd "$L" && pwd -P) || exit 3
DONE=$L/$CAMPAIGN.DONE
exec {publication_lock}>"$DONE.lock" || exit 3
flock -n "$publication_lock" || exit 3
rm -f -- "$DONE" || exit 3
publish() {   # publish <status> <line>...; exits with the status, or 3 if the DONE file is not in place
  local status=$1 temporary; shift
  if temporary=$(mktemp -- "$DONE.XXXXXXXX"); then
    printf '%s\n' "$@" > "$temporary" && mv -T -- "$temporary" "$DONE" && exit "$status"
    rm -f -- "$temporary"
  fi
  echo "cannot publish $CAMPAIGN.DONE (status was $status)" >&2
  exit 3
}
if [ -z "$UPMS_EXPECT_HEAD" ] && [ "${ALLOW_NO_HEAD:-0}" != 1 ]; then
  echo "UPMS_EXPECT_HEAD is empty (set it to the commit under test, or ALLOW_NO_HEAD=1 for a scratch tree)" >&2
  publish 2 "UPMS_EXPECT_HEAD unset" "aggregate FAIL"
fi
cd "$TREE" || publish 2 "no work tree" "aggregate FAIL"
if [ "$A_NAME" = "$B_NAME" ]; then
  publish 2 "child report names must be distinct" "aggregate FAIL"
fi
RUN=$(mktemp -d -- "$L/$CAMPAIGN.run.XXXXXXXX") || publish 3 "cannot create run directory" "aggregate FAIL"
A_REPORT=$OUT_PREFIX${A_NAME}_0.md
B_REPORT=$OUT_PREFIX${B_NAME}_0.md
export UPMS_E5_DIR=${UPMS_E5_DIR:-$R/.dev/downloads/multilingual-e5-small-614241f/onnx} ORT_DISABLE_TELEMETRY=1 \
  UPMS_TOKENIZER_DIR=${UPMS_TOKENIZER_DIR:-$R/.dev/downloads/tokdir} UPMS_PG_BIN=${UPMS_PG_BIN:-$E/bin} \
  PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} UPMS_MUTANT_TIMEOUT=${UPMS_MUTANT_TIMEOUT:-2400} \
  UPMS_REQUIRE_BINDINGS=1 UPMS_EXPECT_HEAD UPMS_TREE="$TREE" UPMS_SHARD=0 UPMS_SHARDS=1 \
  UPMS_CONTROL_REF="matched controls run by the driver per module set from the pinned snapshot (control_N.log)"
unset PYTHONPATH                                    # the driver puts the snapshot, not the tree, on its path

child() {   # child <name> <report> <selection> <bindings> <require sites> <title> <note>
  UPMS_SELECT=$3 UPMS_EXPECT=$4 UPMS_REQUIRE_SITES=$5 UPMS_RUN_TITLE=$6 UPMS_SELECT_NOTE=$7 UPMS_MUT_LOGS=$RUN/$1 \
    $WRAP "$E/bin/python" "$DRIVER" "$RUN/$2" > "$RUN/${1}_0.log" 2>&1
}

child "$A_NAME" "$A_REPORT" "$A_SELECT" "$A_EXPECT" "$A_SITES" "$A_TITLE" "$A_NOTE" & PA=$!
child "$B_NAME" "$B_REPORT" "$B_SELECT" "$B_EXPECT" "$B_SITES" "$B_TITLE" "$B_NOTE" & PB=$!
trap 'kill $PA $PB 2>/dev/null; wait $PA $PB 2>/dev/null; publish 130 "interrupted" "run $RUN" "aggregate FAIL"' INT TERM
wait "$PA"; RA=$?
wait "$PB"; RB=$?
trap - INT TERM
echo "exit $RA" >> "$RUN/${A_NAME}_0.log"
echo "exit $RB" >> "$RUN/${B_NAME}_0.log"
SA=$(head -1 -- "$RUN/$A_REPORT.status" 2>/dev/null || echo missing)
SB=$(head -1 -- "$RUN/$B_REPORT.status" 2>/dev/null || echo missing)
if [ "$RA" -eq 0 ] && [ "$RB" -eq 0 ] && [ "$SA" = PASS ] && [ "$SB" = PASS ] &&
   [ -s "$RUN/$A_REPORT" ] && [ -s "$RUN/$B_REPORT" ]; then
  AGG=PASS; RC=0
else
  AGG=FAIL; RC=1
fi
# Preserve the report paths used by callers. Only the per-run outputs determine the aggregate.
# Wait for both drivers before changing files in their worktree snapshot scope.
for report in "$A_REPORT" "$B_REPORT"; do
  for artifact in "$report" "$report.status"; do
    if [ -f "$RUN/$artifact" ]; then
      temporary=$(mktemp -- "$OUT_DIR/$artifact.XXXXXXXX") &&
        cp -- "$RUN/$artifact" "$temporary" && mv -T -- "$temporary" "$OUT_DIR/$artifact" && continue
      [ -z "$temporary" ] || rm -f -- "$temporary"
      publish 3 "cannot copy $artifact" "run $RUN" "aggregate FAIL"
    fi
  done
done
publish "$RC" "$A_NAME exit $RA status $SA" "$B_NAME exit $RB status $SB" "run $RUN" "aggregate $AGG"
