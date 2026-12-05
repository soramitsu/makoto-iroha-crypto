"""Compare grouped frontier updates with the release Rust MerkleTree root."""
import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--kamotsu", type=Path, required=True)
parser.add_argument("--reference", type=Path, required=True)
args = parser.parse_args()
library = Path(__file__).resolve().parents[1]
cases = [(n, group, bad) for group in (1, 2, 8, 64, 128)
         for n, bad in [(group, -1), (group * 2, -1), (group * 3 + 1, -1),
                        (group + 2, 0), (group * 2, group * 2 - 1)]]
with tempfile.TemporaryDirectory() as tmp:
    pkg = Path(tmp).resolve()
    (pkg / "src").mkdir()
    (pkg / "Kamotsu.toml").write_text(
        '[package]\nname="compare_groups"\nversion="0.1.0"\nedition="2027"\n'
        '[toolchain]\nmakoto="0.1.0"\n[capabilities]\nio=true\n[dependencies]\n'
        f'iroha_crypto={{path={json.dumps(os.path.relpath(library, pkg))}}}\n')
    calls = []
    for i, (count, group, bad) in enumerate(cases):
        raw = bytearray((j * 73 + j // 127 + i * 19) % 256 for j in range(count * 32))
        for j in range(31, len(raw), 32):
            raw[j] |= 1
        if bad >= 0:
            raw[bad * 32 + 31] &= 254
        out = subprocess.check_output([args.reference.resolve()], input=raw).strip()
        assert (out == b"none") == (bad >= 0)
        expected = 'None' if bad >= 0 else 'Some([' + ','.join(str(b) + 'u8' for b in bytes.fromhex(out.decode())) + '])'
        calls.append(f'let r{i}=check({i},{count},{bad if bad >= 0 else count},'
                     f'&mut scratch_bytes({32*group}),&mut scratch_bytes({32*group}));'
                     f'if r{i}!={expected} {{return {i+1};}}')
    source = """
fn check(seed:usize, n:usize, bad:usize, group:&mut[u8], work:&mut[u8])->Option<[u8;32]> {
    let mut f=iroha_merkle::empty();
    let width=group.len()/32;
    let mut at=0usize;
    while at<n decreases n-at {
        let take=if n-at>=width {width} else {1usize};
        let mut d=[0u8;32];
        let mut j=0usize;
        while j<take*32 decreases take*32-j {
            let pos=at*32+j;
            let mut byte=(pos*73+pos/127+seed*19) as% u8;
            if j%32==31 {byte|=1;if pos/32==bad {byte&=254;}}
            group[j]=byte; d[j%32]=byte; j+=1;
        }
        let saved=f;
        let ok=if take==width {iroha_merkle::append_group(&mut f,&group,&mut work)}
               else {iroha_merkle::append(&mut f,&d)};
        if !ok {assert f==saved;return None;}
        at+=take;
    }
    iroha_merkle::root(&f)
}
fn main()->u8 uses io {
""" + "\n".join(calls) + "\n0\n}\n"
    (pkg / "src/main.mkt").write_text(source)
    subprocess.run([args.kamotsu.resolve(), "--package", pkg, "build"], check=True)
    subprocess.run([pkg / "target/debug/compare_groups"], check=True)
print("15 grouped roots and 10 unmarked-input rejections matched Rust.")
