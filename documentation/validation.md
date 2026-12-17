# Ontology validation

Run from the repository root with `ROBOT_JAR` set to the path of the ROBOT JAR.

## Run all checks

```sh
python3 scripts/run_validation.py --robot-jar "$ROBOT_JAR"
```

Each run writes a timestamped directory under [evaluation_reports](evaluation_reports/).

## Run individually

```sh
mkdir -p documentation/evaluation_reports/manual

# ROBOT quality report
java -jar "$ROBOT_JAR" report --input output/polymodo.owl --input-format ttl --profile scripts/robot-profile.txt --output documentation/evaluation_reports/manual/robot-report.tsv

# OWL DL profile
java -jar "$ROBOT_JAR" validate-profile --profile DL --input output/polymodo.owl --input-format ttl --output documentation/evaluation_reports/manual/owl-dl.txt

# HermiT consistency and classification
java -jar "$ROBOT_JAR" reason --reasoner HermiT --input output/polymodo.owl --input-format ttl --output documentation/evaluation_reports/manual/hermit.owl
```

The automated report includes a summary, command logs, and the classified ontology.

## FOOPS! FAIR assessment

See the [Latest FOOPS! assessment](evaluation_reports/foops/20261217T071409748204Z/report.md) and [raw results](evaluation_reports/foops/20261217T071409748204Z/validation.json).
