#!/usr/bin/env bash
# Gate 0 probe P-7 (telemetry part): trace network connect() calls of an ONNX
# Runtime session in three configurations and count inet connection attempts.
# Usage: p7_telemetry_trace.sh PYTHON MODEL_ONNX OUT_DIR
set -u
py=$1; model=$2; out=$3; mkdir -p "$out"
code="import onnxruntime as ort, sys, time
if len(sys.argv) > 2 and sys.argv[2] == 'api': ort.disable_telemetry_events()
s = ort.InferenceSession(sys.argv[1], providers=['CPUExecutionProvider'])
print('SESSION_OK', len(s.get_inputs()), flush=True); time.sleep(8); print('DONE', flush=True)"
run() { # name, env assignment or empty, mode
  env $2 strace -f -qq -e trace=connect -o "$out/$1.strace" "$py" -I -c "$code" "$model" "$3" >"$out/$1.out" 2>"$out/$1.err"
  rc=$?
  n=$(grep -c 'sa_family=AF_INET' "$out/$1.strace")
  ok=$(grep -c '^SESSION_OK' "$out/$1.out"); done_=$(grep -c '^DONE' "$out/$1.out")
  echo "$1 env='$2' mode=$3 exit=$rc session_ok=$ok completed_8s_observation=$done_ inet_connect_attempts=$n"
}
run default "" none
run api_disable "" api
run env_disable "ORT_DISABLE_TELEMETRY=1" none
