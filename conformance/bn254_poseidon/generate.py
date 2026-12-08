"""Generate the Montgomery table from the protocol's canonical H.2 field bytes."""
import argparse
from hashlib import sha256
from pathlib import Path

P = 21888242871839275222246405745257275088548364400416034343698204186575808495617
DIGEST = "e4b7f120fccdc21a73dd32fb210837a733555cb831173a0210d606f1a7705975"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path, help="fixtures/poseidon/bn254-w3-rp57.hex from Rust")
    args = parser.parse_args()
    rows = [bytes.fromhex(line) for line in args.table.read_text().splitlines()]
    assert len(rows) == 204 and all(len(row) == 32 for row in rows)
    assert sha256(b"".join(rows)).hexdigest() == DIGEST
    print("// Generated from the H.2 width-three BN254 profile by conformance/bn254_poseidon/generate.py.")
    print("// 195 round constants followed by nine row-major MDS entries in Montgomery form.")
    print("const TABLE: [u64; 816] = [")
    for row in rows:
        n = int.from_bytes(row, "little")
        assert n < P
        residue = (n << 256) % P
        for i in range(4):
            print(f"    0x{residue >> (64*i) & (2**64-1):016x},")
    print("];")
    print("""
pub fn limbs(index: usize) -> [u64; 8] {
    let mut out = [0u64; 8];
    let mut i: usize = 0;
    while i < 4
        decreases 4 - i
    {
        let pair = TABLE[index * 4 + i];
        out[i * 2] = pair & 0xffffffff;
        out[i * 2 + 1] = pair >> 32;
        i += 1;
    }
    out
}""")
