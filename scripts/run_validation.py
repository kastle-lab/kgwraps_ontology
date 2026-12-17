#!/usr/bin/env python3
"""Run PolyMoDO validation checks and save separate reports per tool."""
import argparse
import csv
import hashlib
import json
import socket
import subprocess
import tempfile
import time
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--robot-jar", required=True, type=Path)
    parser.add_argument("--foops-jar", type=Path, help="Run FOOPS! using this server JAR")
    parser.add_argument("--input", type=Path, default=Path("schema/polymodo.owl"))
    parser.add_argument("--profile", type=Path, default=Path(__file__).with_name("robot-profile.txt"))
    parser.add_argument("--reports", type=Path, default=Path("documentation/evaluation_reports"))
    args = parser.parse_args()
    source, jar, profile = args.input.resolve(), args.robot_jar.resolve(), args.profile.resolve()
    for path in (source, jar, profile, *([args.foops_jar] if args.foops_jar else [])):
        if not path.is_file():
            parser.error(f"File not found: {path}")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    base = ["java", "-Xmx4G", "-jar", str(jar)]
    src = ["--input", str(source), "--input-format", "ttl"]
    results = []

    def directory(tool):
        path = (args.reports / tool / stamp).resolve()
        path.mkdir(parents=True)
        return path

    def record(tool, path, result):
        result["tool"] = tool
        result["source_sha256"] = digest
        (path / "results.json").write_text(json.dumps(result, indent=2) + "\n")
        (path / "report.md").write_text(
            f"# {tool} assessment\n\nSource SHA-256: `{digest}`\n\n"
            f"Status: **{result['status']}**\n\n"
            + "\n".join(f"- {k}: {v}" for k, v in result.items()
                        if k not in ("tool", "source_sha256", "status")) + "\n"
        )
        results.append((tool, path, result["status"]))
        print(tool, result["status"], path, flush=True)

    def run(tool, make_command, output):
        path = directory(tool)
        command = make_command(path)
        with (path / "command.log").open("w") as log:
            log.write("Command: " + json.dumps(command) + "\n\n")
            log.flush()
            try:
                rc = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, timeout=600).returncode
            except subprocess.TimeoutExpired:
                rc = 124
                log.write("\nTimed out after 600 seconds.\n")
        result = {"exit": rc, "status": "pass" if rc == 0 and (path / output).exists() else "review"}
        if tool == "robot" and (path / output).exists():
            with (path / output).open() as f:
                rows = list(csv.DictReader(f, delimiter="\t"))
            result["findings"] = len(rows)
            result["levels"] = dict(Counter(r["Level"] for r in rows))
            if rows:
                result["status"] = "review"
        if tool == "owl-dl" and (path / output).exists():
            content = (path / output).read_text()
            if "not in profile" in content.lower() or "violation" in content.lower():
                result["status"] = "review"
        result["output"] = output
        record(tool, path, result)

    run("robot", lambda p: base + ["report", *src, "--profile", str(profile),
                                    "--output", str(p / "robot-report.tsv")], "robot-report.tsv")
    run("owl-dl", lambda p: base + ["validate-profile", "--profile", "DL", *src,
                                     "--output", str(p / "owl-dl.txt")], "owl-dl.txt")
    run("hermit", lambda p: base + ["reason", *src, "--reasoner", "HermiT",
                                     "--output", str(p / "hermit.owl")], "hermit.owl")

    if args.foops_jar:
        path = directory("foops")
        proc = None
        try:
            from rdflib import Graph
            with tempfile.TemporaryDirectory() as tmp:
                rdf = Path(tmp) / "polymodo.owl"
                Graph().parse(source, format="turtle").serialize(destination=rdf, format="xml")
                with socket.socket() as sock:
                    sock.bind(("127.0.0.1", 0))
                    port = sock.getsockname()[1]
                with (path / "foops.log").open("w") as log:
                    proc = subprocess.Popen(
                        ["java", "-jar", str(args.foops_jar.resolve()),
                         f"--server.port={port}", "--server.address=127.0.0.1"],
                        stdout=log, stderr=subprocess.STDOUT)
                    try:
                        for _ in range(120):
                            if proc.poll() is not None:
                                raise RuntimeError("FOOPS server exited")
                            try:
                                with socket.create_connection(("127.0.0.1", port), timeout=1):
                                    break
                            except OSError:
                                time.sleep(1)
                        else:
                            raise TimeoutError("FOOPS startup timed out")
                        boundary = "PolyMoDOValidationBoundary"
                        body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="polymodo.owl"\r\n'
                                'Content-Type: application/rdf+xml\r\n\r\n').encode()
                        body += rdf.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
                        req = urllib.request.Request(
                            f"http://127.0.0.1:{port}/assessOntologyFile", data=body,
                            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
                        with urllib.request.urlopen(req, timeout=600) as response:
                            data = json.load(response)
                    finally:
                        proc.terminate()
                        try:
                            proc.wait(timeout=15)
                        except subprocess.TimeoutExpired:
                            proc.kill()
                            proc.wait()
            (path / "validation.json").write_text(json.dumps(data, indent=2) + "\n")
            findings = [c["abbreviation"] for c in data["checks"] if c["status"] != "ok"]
            record("foops", path, {"status": "assessed", "score": f"{data['overall_score']:.2%}",
                                   "remaining": findings, "output": "validation.json"})
        except Exception as exc:
            record("foops", path, {"status": "error", "error": str(exc)})
    unchanged = hashlib.sha256(source.read_bytes()).hexdigest() == digest
    summary = directory("runs")
    lines = ["# PolyMoDO validation", "", f"Source SHA-256: `{digest}`",
             f"Source unchanged: {unchanged}", "", "| Check | Status | Report |",
             "| --- | --- | --- |"]
    for tool, path, status in results:
        import os
        link = os.path.relpath(path / "report.md", summary)
        lines.append(f"| {tool} | {status} | [Report]({link}) |")
    (summary / "report.md").write_text("\n".join(lines) + "\n")
    print("Summary:", summary / "report.md", flush=True)
    return 0 if unchanged and all(status in ("pass", "assessed") for _, _, status in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
