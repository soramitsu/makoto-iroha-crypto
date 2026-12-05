//! Read concatenated marked digest bytes and print the production typed Merkle root.
use iroha_crypto::{Hash, HashOf, MerkleTree};
use std::io::{self, Read};

fn main() {
    let mut bytes = Vec::new();
    io::stdin().read_to_end(&mut bytes).unwrap();
    let mut chunks = bytes.chunks_exact(32);
    let valid = chunks.remainder().is_empty();
    let leaves = chunks
        .by_ref()
        .map(|d| {
            Hash::from_marked_bytes(d.try_into().unwrap()).map(HashOf::<()>::from_untyped_unchecked)
        })
        .collect::<Option<Vec<_>>>();
    let root = valid
        .then_some(leaves)
        .flatten()
        .and_then(MerkleTree::<()>::root_from_typed_leaves);
    if let Some(root) = root {
        for byte in root.as_ref() {
            print!("{byte:02x}");
        }
        println!();
    } else {
        println!("none");
    }
}
