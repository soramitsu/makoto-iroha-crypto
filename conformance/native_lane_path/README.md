# Native lane path

Compare each of the 256 bottom-up siblings and the ordinary-write root with Rust's NativeLaneStateProof constructor on both certified blocks. The cases cover reversed observations, replacing a non-target write, a single-leaf tree, a duplicate lane key, a missing lane key and a caller buffer one byte short.

```sh
RUSTUP_TOOLCHAIN=1.99.1 python3 libraries/iroha_crypto/conformance/native_lane_path/check.py \
  --kamotsu .toolchain/target-observer/release/kamotsu \
  --deps .toolchain/rust-ivm/debug/deps --fixtures .toolchain/certified-world-execution
```

Build the makoto_certified_world_execution Rust example before running the comparison. The test links its exact three dependency artifacts by Cargo fingerprint.
