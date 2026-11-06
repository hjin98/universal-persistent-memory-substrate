#!/usr/bin/env bash
# Gate 0 probe P-7 (telemetry part): trace network connect() calls of an ONNX
# Runtime session in three configurations and count inet connection attempts.
# Usage: p7_telemetry_trace.sh PYTHON MODEL_ONNX OUT_DIR
set -u
py=$1; model=$2; out=$3; mkdir -p "$out"
code="import onnxruntime as ort, sys, time
if len(sys.argv) > 2 and sys.argv[2] == 'api': ort.disable_telemetry_events()
ort.InferenceSession(sys.argv[1], providers=['CPUExecutionProvider']); time.sleep(8)"
run() { # name, env assignment or empty, mode
  env $2 strace -f -qq -e trace=connect -o "$out/$1.strace" "$py" -I -c "$code" "$model" "$3" >/dev/null 2>&1
  n=$(grep -c 'sa_family=AF_INET' "$out/$1.strace")
  echo "$1 inet_connect_attempts=$n"
}
run default "" none
run api_disable "" api
run env_disable "ORT_DISABLE_TELEMETRY=1" none
