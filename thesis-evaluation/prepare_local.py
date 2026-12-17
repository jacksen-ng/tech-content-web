"""Copy only allow-listed inputs from local research archives. Never fetch or commit data."""
import argparse
import os
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
RETRIEVAL = ROOT / "retrieval-experiment"
SURVEYS = ("experiment1.csv", "experiment2-theme1.csv", "experiment2-theme2.csv")
SNAPSHOT = ("publishers.json", "body_hashes.json", "google_0.json", "google_200.json",
            "openai_0.json", "anthropic_0.json", "anthropic_200.json", "anthropic_400.json")
AUDIT = ("blind_claims.csv", "blind_steps.csv", "blind_summary.csv", "sources.csv",
         "criteria.txt", "conditions.csv", "blind_lock.sha256")


def install(source, members):
    with ZipFile(source) as archive:
        pending = {}
        for member, dest in members.items():
            if archive.getinfo(member).file_size > 8_000_000:
                raise ValueError(f"Unexpected input size: {member}")
            if dest.is_symlink() or not dest.resolve().is_relative_to(ROOT):
                raise ValueError(f"Unsafe destination: {dest.name}")
            data = archive.read(member)
            if dest.exists():
                if dest.read_bytes() != data:
                    raise FileExistsError(f"Local input differs: {dest.name}")
                continue
            pending[dest] = data
        for dest, data in pending.items():
            dest.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            with dest.open("xb") as f:
                f.write(data)
        print(f"{len(members)} inputs checked, {len(pending)} installed.")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reader", type=Path, help="Private LaTeX v37 ZIP with evaluation/*.csv")
    parser.add_argument("--evidence", type=Path, help="Private Phase20_Evidence.zip")
    opts = parser.parse_args()
    if not (opts.reader or opts.evidence):
        parser.error("Specify --reader and/or --evidence")
    if opts.reader:
        install(opts.reader, {"evaluation/"+n: ROOT/"data"/n for n in SURVEYS})
    if opts.evidence:
        prefix = "Phase20_Evidence/20C/"
        files = {prefix+"implementation/snapshot/"+n: RETRIEVAL/"snapshot"/n for n in SNAPSHOT}
        files.update({prefix+"analysis/"+n: RETRIEVAL/"private"/n for n in AUDIT})
        files[prefix+"Phase20C_complete_20261217_092845_dcca05.zip"] = RETRIEVAL/"private/original.zip"
        install(opts.evidence, files)
