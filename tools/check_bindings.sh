#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
out=${TMPDIR:-/tmp}/bloodg2p-bindings
mkdir -p "$out"
cd "$root"
blood build bloodg2p --emit cdylib --emit-header "$out/bloodg2p.h" -o "$out/libbloodg2p.so"
cc tools/c_abi_test.c -I"$out" -L"$out" -lbloodg2p -Wl,-rpath,"$out" -o "$out/c_abi_test"
"$out/c_abi_test"
BLOODG2P_LIB="$out/libbloodg2p.so" PYTHONPATH="$root/python" python3 -m unittest discover -s "$root/python/tests" -v
blood build examples/wasm_probe.blood --target wasm32-wasip1 -o "$out/bloodg2p.wasm"
blood build examples/wasm_probe.blood -o "$out/wasm_probe_native"
"$out/wasm_probe_native"
echo "bindings, WASM build and byte-backed probe OK"
