#!/usr/bin/env python3
"""Run ROBOT, OWL DL profile validation, and HermiT on PolyMoDO."""
import argparse
import csv
import hashlib
import json
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--robot-jar", required=True, type=Path)
    parser.add_argument("--input", type=Path, default=Path("output/polymodo.owl"))
    parser.add_argument("--profile", type=Path, default=Path(__file__).with_name("robot-profile.txt"))
    parser.add_argument("--reports", type=Path, default=Path("documentation/evaluation_reports"))
    args = parser.parse_args()
    jar, source, profile = args.robot_jar.resolve(), args.input.resolve(), args.profile.resolve()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out = (args.reports / stamp).resolve()
    out.mkdir(parents=True)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    base = ["java", "-Xmx4G", "-jar", str(jar)]
    src = ["--input", str(source), "--input-format", "ttl"]

    def run(name, command):
        with (out / (name + ".log")).open("w") as log:
            log.write("Command: " + json.dumps(command) + "\n\n")
            log.flush()
            try:
                code = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, timeout=600).returncode
            except subprocess.TimeoutExpired:
                log.write("\nTimed out after 600 seconds.\n")
                code = 124
        print(name, "exit", code, flush=True)
        return code

    results = []
    rc = run("robot-report", base + ["report", *src, "--profile", str(profile),
                                     "--output", str(out / "robot-report.tsv")])
    report = out / "robot-report.tsv"
    findings = []
    if report.exists():
        with report.open() as f:
            findings = list(csv.DictReader(f, delimiter="\t"))
    results.append({"check": "ROBOT report", "exit": rc, "findings": len(findings),
                    "levels": dict(Counter(r["Level"] for r in findings))})

    rc = run("owl-dl", base + ["validate-profile", "--profile", "DL", *src,
                               "--output", str(out / "owl-dl.txt")])
    results.append({"check": "OWL DL profile", "exit": rc})

    rc = run("hermit", base + ["reason", *src, "--reasoner", "HermiT",
                              "--output", str(out / "hermit.owl")])
    results.append({"check": "HermiT", "exit": rc})

    unchanged = hashlib.sha256(source.read_bytes()).hexdigest() == digest
    record = {"source": str(source), "sha256": digest, "source_unchanged": unchanged,
              "robot_profile": str(profile), "checks": results}
    (out / "results.json").write_text(json.dumps(record, indent=2) + "\n")
    lines = ["# PolyMoDO validation", "", f"Source SHA-256: `{digest}`",
             f"Source unchanged: {unchanged}", f"ROBOT profile: `{profile}`",
             "", "| Check | Result |", "| --- | --- |"]
    for result in results:
        passed = result["exit"] == 0 and result.get("findings", 0) == 0
        detail = "Pass" if passed else f"Review (exit {result['exit']})"
        if "findings" in result:
            detail += f"; {result['findings']} findings"
        lines.append(f"| {result['check']} | {detail} |")
    lines += ["", "See the individual logs and reports for details."]
    (out / "report.md").write_text("\n".join(lines) + "\n")
    print("Report:", out / "report.md", flush=True)
    return 0 if unchanged and all(r["exit"] == 0 and r.get("findings", 0) == 0 for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
