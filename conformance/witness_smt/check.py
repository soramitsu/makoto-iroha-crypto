"""Compare native Makoto roots with the Rust makoto_certified_world_execution example."""
import argparse
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOTS = ("parent_state_root", "post_state_root", "ordinary_writes_root")


def encode(case, mode=1):
    reads, writes = case["reads"], case["writes"]
    buf = bytearray(struct.pack("<BBB", mode, len(reads), len(writes)))
    for r in reads + writes:
        key, value = (bytes.fromhex(r[f]) for f in ("key", "value"))
        buf.extend(struct.pack("<HH", len(key), len(value)) + key + value)
    buf.extend(b"".join(bytes.fromhex(case[field]) for field in ROOTS))
    return buf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", required=True, type=Path)
    parser.add_argument("--kamotsu", required=True, type=Path)
    args = parser.parse_args()
    fixtures = args.fixtures
    cases = json.loads((fixtures / "witness-cases.json").read_bytes())
    for folder in (fixtures, fixtures / "height-3"):
        cases.append(json.loads((folder / "witness.json").read_bytes())
                     | json.loads((folder / "execution.json").read_bytes()))
    payload = bytearray()
    for case in cases:
        payload.extend(encode(case))
        if len(case["writes"]) > 0:
            payload.extend(encode(case, 2))
            payload.extend(encode(case, 3))
        if len({r["key"] for r in case["writes"]}) == len(case["writes"]):
            payload.extend(encode(case | {"writes": list(reversed(case["writes"]))}))
    payload.append(0)
    with tempfile.TemporaryDirectory(prefix="witness-smt-") as tmp:
        pkg = Path(tmp).resolve()
        (pkg / "src").mkdir()
        (pkg / "src/main.mkt").write_bytes((HERE / "driver.mkt").read_bytes())
        dependency = json.dumps(os.path.relpath(HERE.parents[1], pkg))
        (pkg / "Kamotsu.toml").write_text(
            '[package]\nname="witness_check"\nversion="0.1.0"\nedition="2027"\n'
            '[toolchain]\nmakoto="0.1.0"\n[capabilities]\nio=true\n[dependencies]\n'
            f'iroha_crypto={{path={dependency}}}\n')
        subprocess.run([args.kamotsu.resolve(), "--package", pkg, "build"], check=True)
        subprocess.run([pkg / "target/debug/witness_check"], input=payload, check=True)


if __name__ == "__main__":
    main()
