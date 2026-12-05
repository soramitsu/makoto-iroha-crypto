# Iroha hashes, Merkle roots and signature verification

The SM4-GCM and SM4-CCM open paths compare the complete selected tag with the [Makoto subtle library](https://github.com/soramitsu/makoto-subtle).

Marked BLAKE2b-256 and V1 typed Merkle roots from streaming or contiguous digests. These primitives support development and interoperability testing. Production qualification remains open.

The `iroha_secp256k1` module verifies compact low-S ECDSA signatures using the compressed Iroha key and SHA-256 of the supplied message. [Makoto k256](https://github.com/soramitsu/makoto-k256)

The SM4-CCM implementation uses the independent [SM4 block cipher](https://github.com/soramitsu/makoto-sm4).

## Modules

- [bls_pop](src/bls_pop.spec.mkt) verifies the key-bound BLS-normal proof used for Iroha validator admission. The signed message is the marked hash of `iroha:bls:pop:v1` followed by the compressed key. The w3f BLS-normal augmentation and one-byte domain apply to this proof. Run the checked native [Rust-generated fixture](conformance/src/main.mkt) for positive, wrong-key and changed-proof cases.
- [iroha_hash](src/iroha_hash.spec.mkt) hashes complete byte slices, initialized prefixes and checked subranges with the Iroha nonzero marker. [Implementation](src/iroha_hash.mkt)
- [iroha_merkle](src/iroha_merkle.spec.mkt) computes the V1 root with a fixed frontier. When all marked digests are contiguous, `root_from_marked` uses caller-owned scratch of the same byte length. Its disjoint subtrees can be hashed concurrently at each level. [Implementation](src/iroha_merkle.mkt)

The `sm4_ccm` module implements Iroha's SM4-CCM counter and authentication operation over caller-owned buffers. Its invocation binds the nonce, tag width and both message lengths. `tag` can authenticate ciphertext without releasing plaintext. `verify_tag` checks all selected tag bytes before the IVM applies the counter stream. Its test uses Iroha's RFC 8998 Appendix A.2 vector.

The `sm4_gcm` module implements RFC 8998 SM4-GCM with a 12-byte nonce and a 16-byte tag. It composes the independent Kamotsu SM4, GHASH and CTR libraries. The implementation checks the original counter and bit-length bounds and hashes the two independently padded fields and their lengths. The RFC 8998 Appendix A.1 test covers the ciphertext and full tag.

## Use with Kamotsu

This [Makoto](https://github.com/soramitsu/makoto) source library uses the package name `iroha_crypto`. With a matching Kamotsu toolchain on your path, run these commands from a directory for sibling checkouts.

```sh
git clone https://github.com/soramitsu/makoto-blake2.git blake2
git clone https://github.com/soramitsu/makoto-blst.git blst
git clone https://github.com/soramitsu/makoto-k256.git k256
git clone https://github.com/soramitsu/makoto-sha2.git sha2
git clone https://github.com/soramitsu/makoto-iroha-crypto.git iroha_crypto
kamotsu --package iroha_crypto check
kamotsu --package iroha_crypto test
kamotsu --package iroha_crypto/conformance build
iroha_crypto/conformance/target/debug/iroha_pop_vector
```

A sibling application can import the package from its `Kamotsu.toml`.

```toml
[dependencies]
iroha_crypto = { path = "../iroha_crypto" }
```

## License

[Apache License 2.0](LICENSE).
