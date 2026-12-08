"""Compare every native lane witness sibling with the stock Rust proof constructor."""
import argparse
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
LANE = b"iroha:sumeragi:lane-state:v1"


def fields(data, count):
    at, values = 0, []
    for _ in range(count):
        size = shift = 0
        while True:
            b = data[at]
            at += 1
            size |= (b & 127) << shift
            if b < 128:
                break
            shift += 7
        values.append(data[at:at + size])
        at += size
    assert at == len(data)
    return values


def reference(deps, executable):
    records = deps.parent / ".fingerprint"
    sample, = records.glob("*/example-makoto_certified_world_execution.json")
    linked = {name: fingerprint.to_bytes(8, "little").hex()
              for _, name, _, fingerprint in json.loads(sample.read_text())["deps"]}
    cmd = ["rustc", "--edition=2024", HERE / "reference.rs", "-L", f"dependency={deps}"]
    for name in ["iroha_allocation", "iroha_data_model", "norito"]:
        directory, = [p.parent for p in records.glob(f"{name}-*/lib-{name}")
                      if p.read_text().strip() == linked[name]]
        cmd.extend(["--extern", f"{name}={deps / ('lib' + directory.name + '.rlib')}"])
    subprocess.run([*cmd, "-o", executable], check=True)


def cases(folder, oracle):
    facts = json.loads((folder / "witness.json").read_bytes())
    original = [(bytes.fromhex(x["key"]), bytes.fromhex(x["value"])) for x in facts["writes"]]
    target = next(r for r in original if r[0] == LANE)
    other = next(r for r in original if r[0] != LANE)
    for name, writes in [
        ("original", original), ("reverse", original[::-1]), ("single", [target]),
        ("overwrite", original + [(other[0], bytes([1, 2, 3]))]),
        ("duplicate", original + [target]), ("absent", [x for x in original if x[0] != LANE]),
    ]:
        result = subprocess.check_output([oracle, folder / "witness.nrt", name])
        index = next((i for i, r in enumerate(writes) if r[0] == LANE), len(writes))
        payload = bytes([len(writes), index]) + b"".join(
            struct.pack("<HH", len(k), len(v)) + k + v for k, v in writes)
        if name in ("duplicate", "absent"):
            assert result == b""
            yield bytes([2]) + payload
            continue
        root, frame = result[:32], result[32:]
        assert frame[:4] == b"NRT0" and int.from_bytes(frame[23:31], "little") == len(frame) - 40
        commitment, buckets = fields(frame[40:], 2)
        assert commitment == target[1][40:]
        siblings = [sibling for group in fields(buckets, 8) for sibling in fields(group, 32)]
        assert len(siblings) == 256 and all(len(x) == 32 for x in siblings)
        if name in ("original", "reverse"):
            stock = json.loads((folder / "execution.json").read_bytes())
            assert root.hex() == stock["ordinary_writes_root"]
        yield bytes([1]) + payload + root + b"".join(siblings)
        yield bytes([3]) + payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kamotsu", required=True, type=Path)
    parser.add_argument("--deps", required=True, type=Path)
    parser.add_argument("--fixtures", required=True, type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="native-lane-path-") as tmp:
        pkg = Path(tmp).resolve()
        oracle = pkg / "rust"
        reference(args.deps.resolve(), oracle)
        (pkg / "src").mkdir()
        (pkg / "src/main.mkt").write_bytes((HERE / "driver.mkt").read_bytes())
        crypto = json.dumps(os.path.relpath(HERE.parents[1], pkg))
        (pkg / "Kamotsu.toml").write_text(
            '[package]\nname="lane_path"\nversion="0.1.0"\nedition="2027"\n'
            '[toolchain]\nmakoto="0.1.0"\n[capabilities]\nio=true\n'
            f'[dependencies]\niroha_crypto={{path={crypto}}}\n')
        subprocess.run([args.kamotsu.resolve(), "--package", pkg, "build"], check=True)
        checks = [c for folder in [args.fixtures, args.fixtures / "height-3"] for c in cases(folder, oracle)]
        subprocess.run([pkg / "target/debug/lane_path"], input=b"".join(checks) + b"\x00", check=True)


if __name__ == "__main__":
    main()
