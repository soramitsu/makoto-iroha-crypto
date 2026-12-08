# Sparse execution witness conformance

From the Rust Iroha checkout containing the Makoto interop examples, export a certified two-block chain and the supplemental witness projections.

```sh
cargo run -p iroha_core --features dev-tools,iroha-core-tests --example makoto_certified_world_execution -- /tmp/certified-world
```

From the Makoto node checkout, run the native comparator with the local checked toolchain and its BLST prefix.

```sh
python3 libraries/iroha_crypto/conformance/witness_smt/check.py --fixtures /tmp/certified-world --kamotsu .toolchain/target-observer/release/kamotsu
```

Each expected parent, post and ordinary-write root comes from the stock Rust execution commitment. The corpus includes a read-only block, duplicate keys, shared hash prefixes, binary and empty values, keys read outside the write set, input permutations and the real H2/H3 witness records. The comparator also checks invalid byte ranges and exhausted caller workspace.
