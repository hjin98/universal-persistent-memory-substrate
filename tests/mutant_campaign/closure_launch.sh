#!/usr/bin/env bash
# closure_launch.sh: launcher template for two concurrent mutdriver_merged6.py campaigns (answers the
# launcher clause of F-S16CM6-09). Each child's own exit status is waited for and recorded; the DONE
# file is written only after both children have exited, names both statuses and the aggregate, and the
# launcher exits 0 only when both children exited 0 (PASS) and the DONE file was published. Exits: 0 PASS,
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

DONE=$L/$CAMPAIGN.DONE
mkdir -p "$L" || exit 3
rm -f "$DONE" "$DONE.tmp" || exit 3
publish() {   # publish <status> <line>...; exits with the status, or 3 if the DONE file is not in place
  local status=$1; shift
  printf '%s\n' "$@" > "$DONE.tmp" && mv "$DONE.tmp" "$DONE" && exit "$status"
  echo "cannot publish $CAMPAIGN.DONE (status was $status)" >&2
  exit 3
}
if [ -z "$UPMS_EXPECT_HEAD" ] && [ "${ALLOW_NO_HEAD:-0}" != 1 ]; then
  echo "UPMS_EXPECT_HEAD is empty (set it to the commit under test, or ALLOW_NO_HEAD=1 for a scratch tree)" >&2
  publish 2 "UPMS_EXPECT_HEAD unset" "aggregate FAIL"
fi
cd "$TREE" || publish 2 "no work tree" "aggregate FAIL"
export UPMS_E5_DIR=${UPMS_E5_DIR:-$R/.dev/downloads/multilingual-e5-small-614241f/onnx} ORT_DISABLE_TELEMETRY=1 \
  UPMS_TOKENIZER_DIR=${UPMS_TOKENIZER_DIR:-$R/.dev/downloads/tokdir} UPMS_PG_BIN=${UPMS_PG_BIN:-$E/bin} \
  PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} UPMS_MUTANT_TIMEOUT=${UPMS_MUTANT_TIMEOUT:-2400} \
  UPMS_REQUIRE_BINDINGS=1 UPMS_EXPECT_HEAD UPMS_TREE="$TREE" UPMS_SHARD=0 UPMS_SHARDS=1 \
  UPMS_CONTROL_REF="matched controls run by the driver per module set from the pinned snapshot (control_N.log)"
unset PYTHONPATH                                    # the driver puts the snapshot, not the tree, on its path

child() {   # child <name> <selection> <bindings> <require sites> <title> <note>; returns the driver's status
  UPMS_SELECT=$2 UPMS_EXPECT=$3 UPMS_REQUIRE_SITES=$4 UPMS_RUN_TITLE=$5 UPMS_SELECT_NOTE=$6 UPMS_MUT_LOGS=$L/$1 \
    $WRAP "$E/bin/python" "$DRIVER" "$OUT_DIR/$OUT_PREFIX${1}_0.md" > "$L/${1}_0.log" 2>&1
}

child "$A_NAME" "$A_SELECT" "$A_EXPECT" "$A_SITES" "$A_TITLE" "$A_NOTE" & PA=$!
child "$B_NAME" "$B_SELECT" "$B_EXPECT" "$B_SITES" "$B_TITLE" "$B_NOTE" & PB=$!
trap 'kill $PA $PB 2>/dev/null; wait $PA $PB 2>/dev/null; publish 130 "interrupted" "aggregate FAIL"' INT TERM
wait "$PA"; RA=$?
wait "$PB"; RB=$?
trap - INT TERM
echo "exit $RA" >> "$L/${A_NAME}_0.log"
echo "exit $RB" >> "$L/${B_NAME}_0.log"
SA=$(head -1 "$OUT_DIR/$OUT_PREFIX${A_NAME}_0.md.status" 2>/dev/null || echo missing)
SB=$(head -1 "$OUT_DIR/$OUT_PREFIX${B_NAME}_0.md.status" 2>/dev/null || echo missing)
if [ "$RA" -eq 0 ] && [ "$RB" -eq 0 ] && [ "$SA" = PASS ] && [ "$SB" = PASS ]; then AGG=PASS; RC=0; else AGG=FAIL; RC=1; fi
publish "$RC" "$A_NAME exit $RA status $SA" "$B_NAME exit $RB status $SB" "aggregate $AGG"
