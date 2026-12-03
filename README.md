# Iroha marked hashes and typed Merkle roots

Marked BLAKE2b-256 and incremental V1 typed Merkle roots. These primitives support development and interoperability testing. Production qualification remains open.

## Modules

- [iroha_hash](src/iroha_hash.spec.mkt) · [implementation](src/iroha_hash.mkt)
- [iroha_merkle](src/iroha_merkle.spec.mkt) · [implementation](src/iroha_merkle.mkt)

## Use with Kamotsu

This [Makoto](https://github.com/soramitsu/makoto) source library uses the package name `iroha_crypto`. With a matching Kamotsu toolchain on your path, run these commands from a directory for sibling checkouts.

```sh
git clone https://github.com/soramitsu/makoto-blake2.git blake2
git clone https://github.com/soramitsu/makoto-iroha-crypto.git iroha_crypto
kamotsu --package iroha_crypto check
kamotsu --package iroha_crypto test
```

A sibling application can import the package from its `Kamotsu.toml`.

```toml
[dependencies]
iroha_crypto = { path = "../iroha_crypto" }
```

## License

[Apache License 2.0](LICENSE).
