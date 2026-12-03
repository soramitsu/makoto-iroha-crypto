//! Print and verify a public BLS proof-of-possession fixture.
use iroha_crypto::{Algorithm, KeyPair, bls_normal_pop_prove, bls_normal_pop_verify};

fn main() {
    let pair = KeyPair::try_from_seed(b"makoto:public-pop-fixture".to_vec(), Algorithm::BlsNormal)
        .unwrap();
    let proof = bls_normal_pop_prove(pair.private_key()).unwrap();
    assert!(bls_normal_pop_verify(pair.public_key(), &proof).is_ok());
    for value in [pair.public_key().to_bytes().1, proof.as_slice()] {
        println!(
            "{}",
            value
                .iter()
                .map(|byte| format!("{byte:02x}"))
                .collect::<String>()
        );
    }
}
