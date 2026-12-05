"""Compare the batch Merkle API against Iroha's production root and marked-byte parser."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--kamotsu", type=Path, required=True)
parser.add_argument("--reference", type=Path, required=True)
parser.add_argument("--library", type=Path, default=Path(__file__).resolve().parents[1])
args = parser.parse_args()
reference, kamotsu, library = (path.resolve() for path in (args.reference, args.kamotsu, args.library))
cases = [(32 * n, -1) for n in
         (1, 2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 31, 63, 129, 255, 257, 999, 1000, 1001,
          4095, 4096, 4097, 8193, 100000)]
cases += [(size, -1) for size in (0, 1, 31, 33, 63, 65)]
cases += [(32*n, bad) for n in (1, 3, 5, 257, 4097) for bad in sorted({0, n//2, n-1})]

with tempfile.TemporaryDirectory(prefix="makoto-typed-merkle-") as tmp:
    package = Path(tmp).resolve()
    (package / "src").mkdir()
    dependency = json.dumps(os.path.relpath(library, package))
    (package / "Kamotsu.toml").write_text(
        '[package]\nname="merkle_compare"\nversion="0.1.0"\nedition="2027"\n'
        '[toolchain]\nmakoto="0.1.0"\n[capabilities]\nio=true\n[dependencies]\n'
        f'iroha_crypto={{path={dependency}}}\n')
    calls = []
    accepted = 0
    for number, (size, bad) in enumerate(cases):
        payload = bytearray((j * 73 + j // 127 + number * 19) % 256 for j in range(size))
        for j in range(31, size, 32):
            payload[j] |= 1
        if bad >= 0:
            payload[32 * bad + 31] &= 254
        root = subprocess.check_output([reference], input=payload).strip()
        if root == b"none":
            expected = "None"
        else:
            digest = ", ".join(f"{v}u8" for v in bytes.fromhex(root.decode()))
            expected = f"Some([{digest}])"
            accepted += 1
        buffers = f"&mut scratch_bytes({size}), &mut scratch_bytes({size})" if size else "&mut empty1, &mut empty2"
        calls.append(f"let v{number}=one({number}, {size if bad<0 else bad*32+31}, {expected}, {buffers}); "
                     f"if !v{number} {{return {number+1};}}")
    source = """fn one(seed:usize, invalid:usize, expected:Option<[u8;32]>, data:&mut[u8], work:&mut[u8])->bool {
        let mut i:usize=0;
        while i<data.len() decreases data.len()-i {
            let mut byte=(i*73+i/127+seed*19) as% u8;
            if i%32==31 {byte|=1;} if i==invalid {byte&=254;}
            data[i]=byte;i+=1;
        }
        let actual=iroha_merkle::root_from_marked(&data,&mut work);
        actual==expected
    }
    fn main()->u8 uses io { let mut empty1=[0u8;0]; let mut empty2=[0u8;0];
    """ + "\n".join(calls) + "\n0\n}\n"
    (package / "src/main.mkt").write_text(source)
    subprocess.run([kamotsu, "--package", package, "build"], check=True)
    subprocess.run([package / "target/debug/merkle_compare"], check=True)
print(f"{accepted} roots and {len(cases)-accepted} rejected inputs agree with Rust.")
