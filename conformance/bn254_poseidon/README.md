# BN254 Poseidon byte hashing

The H.2 width-three profile packs the original bytes into little-endian u64 words, appends the byte delimiter, then absorbs a one field element and zero padding to a two-element boundary. The digest uses the canonical field representative. Iroha's marked Hash is applied separately by callers that require it.

Run the byte comparison against the selected Rust build from the node directory.

```sh
python3 libraries/iroha_crypto/conformance/bn254_poseidon/check.py \
  --kamotsu .toolchain/target-observer/release/kamotsu \
  --rust-lib .toolchain/rust-ivm/debug/deps/libiroha_zkp_poseidon-073cf8de87ec16a5.rlib
```

The Rust reference derives the expected bytes for fifteen input lengths, including empty input, complete and partial words, and data spanning multiple permutations. The package test also rejects an extent beyond the input. Regenerate the Montgomery constants from the SHA-256-pinned protocol table with the following command.

```sh
python3 libraries/iroha_crypto/conformance/bn254_poseidon/generate.py \
  ../iroha/fixtures/poseidon/bn254-w3-rp57.hex
```

Saniwa replays the three overflow obligations for the radix-2³² multiply-add on bounded limbs with `kamotsu --package libraries/iroha_crypto prove --item bn254_poseidon::multiply_add`.
