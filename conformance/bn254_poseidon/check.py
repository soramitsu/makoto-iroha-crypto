"""Compare the selected Iroha variable-length BN254 Poseidon byte digest with stock Rust."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kamotsu", type=Path, required=True)
    parser.add_argument("--rust-lib", type=Path, required=True, help="stock libiroha_zkp_poseidon rlib")
    args = parser.parse_args()
    lib = args.rust_lib.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="bn254-") as tmp:
        pkg = Path(tmp).resolve()
        subprocess.run(["rustc", "--edition=2024", str(HERE / "reference.rs"), "--extern",
                        f"iroha_zkp_poseidon={lib}", "-L", f"dependency={lib.parent}", "-o",
                        pkg / "reference"], check=True)
        (pkg / "src").mkdir()
        (pkg / "src/main.mkt").write_bytes((HERE / "driver.mkt").read_bytes())
        crypto = json.dumps(os.path.relpath(HERE.parents[1], pkg))
        (pkg / "Kamotsu.toml").write_text(
            '[package]\nname="bn254_compare"\nversion="0.1.0"\nedition="2027"\n'
            '[toolchain]\nmakoto="0.1.0"\n[capabilities]\nio=true\n'
            f'[dependencies]\niroha_crypto={{path={crypto}}}\n')
        subprocess.run([args.kamotsu.resolve(), "--package", pkg, "build"], check=True)
        subprocess.run([pkg / "target/debug/bn254_compare"],
                       input=subprocess.check_output([pkg / "reference"]), check=True)
