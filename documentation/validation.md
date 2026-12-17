# Ontology validation

The checks are ROBOT quality reporting, OWL 2 DL conformance, HermiT reasoning and FOOPS! FAIR assessment.

## Run all checks

From the repository root, set `ROBOT_JAR` and `FOOPS_JAR` to the installed JAR paths, then run

```sh
python3 scripts/run_validation.py --robot-jar "$ROBOT_JAR" --foops-jar "$FOOPS_JAR"
```

Java, Python 3 and RDFLib are required. FOOPS! starts a temporary localhost server. Omitting `--foops-jar` runs the three ROBOT-based checks only.

Each tool writes to its own timestamped directory under `documentation/evaluation_reports/` using `robot/`, `owl-dl/`, `hermit/` and `foops/`. The `runs/` directory contains summaries linking the reports. All checks use `schema/polymodo.owl` by default.

## Run individual ROBOT checks

```sh
mkdir -p documentation/evaluation_reports/manual

java -jar "$ROBOT_JAR" report --input schema/polymodo.owl --input-format ttl --profile scripts/robot-profile.txt --output documentation/evaluation_reports/manual/robot-report.tsv

java -jar "$ROBOT_JAR" validate-profile --profile DL --input schema/polymodo.owl --input-format ttl --output documentation/evaluation_reports/manual/owl-dl.txt

java -jar "$ROBOT_JAR" reason --reasoner HermiT --input schema/polymodo.owl --input-format ttl --output documentation/evaluation_reports/manual/hermit.owl
```

FOOPS! assesses a temporary RDF/XML serialization. Its local score does not verify that placeholder metadata is valid or that the published ontology URL resolves.
