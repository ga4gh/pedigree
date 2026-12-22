#!/usr/bin/env python3
"""Check that every example pedigree parses against the compiled v1 schema.

For each YAML file in docs/source/examples/ this script:

1. compiles the four .proto files with protoc (from grpcio-tools);
2. converts the YAML to JSON and parses it as an org.ga4gh.pedigree.v1.Pedigree
   with strict proto3 JSON rules (unknown fields and unknown enum values fail);
3. checks the rules of docs/source/validation.rst that need no ontology:
   required fields, unique ids, references that resolve, no parent cycle, no
   self-relationship, one Relationship per unordered pair, no repeated term,
   no absent reason beside a value;
4. with --kin-owl, checks every relationship term against that copy of the
   KIN ontology: the code exists, is not deprecated, has the label given, and
   is in the subset declared for its field.

Usage:
    pip install -r scripts/requirements.txt
    python scripts/check_examples.py [--kin-owl PATH/kin.owl] [--write-json DIR]

Exits with status 1 if any example fails.
"""

import argparse
import importlib
import json
import pathlib
import re
import sys
import tempfile

import yaml
from google.protobuf import json_format
from grpc_tools import protoc

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROTO_ROOT = ROOT / "src" / "main" / "proto"
PROTO_DIR = PROTO_ROOT / "ga4gh" / "pedigree" / "v1"
EXAMPLES_DIR = ROOT / "docs" / "source" / "examples"

SUBSET_FOR_FIELD = {
    "biological_relationship": "pedigree_biological_relationship",
    "social_legal_relationship": "pedigree_social_legal_relationship",
}


def compile_schema(out_dir):
    """Compile the .proto files into out_dir and return the pedigree_pb2 module."""
    import grpc_tools

    well_known = pathlib.Path(grpc_tools.__file__).parent / "_proto"
    protos = sorted(str(p.relative_to(PROTO_ROOT)) for p in PROTO_DIR.glob("*.proto"))
    args = ["protoc", f"--proto_path={PROTO_ROOT}", f"--proto_path={well_known}", f"--python_out={out_dir}"] + protos
    if protoc.main(args) != 0:
        sys.exit("protoc failed to compile the schema")
    sys.path.insert(0, str(out_dir))
    return importlib.import_module("ga4gh.pedigree.v1.pedigree_pb2")


def load_kin(path):
    """Read labels, deprecated terms and Pedigree subsets from kin.owl (functional syntax)."""
    text = pathlib.Path(path).read_text(encoding="utf-8")
    labels = dict(re.findall(r'AnnotationAssertion\(rdfs:label <[^>]*#KIN_(\d+)> "([^"]*)"', text))
    deprecated = set(re.findall(r"AnnotationAssertion\(owl:deprecated <[^>]*#KIN_(\d+)>", text))
    subsets = {}
    for number, subset in re.findall(r"AnnotationAssertion\(oboInOwl:inSubset <[^>]*#KIN_(\d+)> <[^>]*#(\w+)>\)", text):
        subsets.setdefault(subset, set()).add(number)
    version = re.search(r'Annotation\(owl:versionInfo "([^"]*)"', text)
    return {"labels": labels, "deprecated": deprecated, "subsets": subsets, "version": version.group(1) if version else None}


def check_rules(pedigree, kin):
    """Return a list of rule violations for a parsed Pedigree message."""
    problems = []
    if not pedigree.id:
        problems.append("Pedigree.id is required")

    ids = [i.id for i in pedigree.individuals]
    known = set(ids)
    if any(not i for i in ids):
        problems.append("an Individual has no id")
    for duplicate in sorted({i for i in ids if ids.count(i) > 1}):
        problems.append(f"Individual.id {duplicate!r} is not unique")

    parents = {}
    for person in pedigree.individuals:
        parents[person.id] = [p for p in (person.egg_parent_individual_id, person.sperm_parent_individual_id) if p]
        for field in ("egg_parent_individual_id", "sperm_parent_individual_id"):
            value = getattr(person, field)
            if value and value not in known:
                problems.append(f"Individual {person.id!r}: {field} {value!r} does not resolve")
        for descriptor in person.population_descriptors:
            if not descriptor.id or not descriptor.label:
                problems.append(f"Individual {person.id!r}: a population descriptor needs both id and label")
        # The other absent reasons share a oneof with their value, so the parser
        # has already rejected a document that sets both.
        if person.population_descriptors and person.population_descriptors_absent_reason:
            problems.append(f"Individual {person.id!r}: population_descriptors has entries and an absent reason")
        # Evidence describes a parent link, so it needs the link (proposed, under review)
        for parent in ("egg_parent", "sperm_parent"):
            if getattr(person, parent + "_evidence") and not getattr(person, parent + "_individual_id"):
                problems.append(f"Individual {person.id!r}: {parent}_evidence is set and {parent}_individual_id is not")
        for identifier in person.external_identifiers:
            if not (identifier.external_id and identifier.external_id_system):
                problems.append(f"Individual {person.id!r}: an external identifier is missing a required field")
    for index_patient in pedigree.index_patients:
        if index_patient not in known:
            problems.append(f"index_patients entry {index_patient!r} does not resolve")

    for person_id in ids:
        seen, stack = set(), list(parents.get(person_id, []))
        while stack:
            ancestor = stack.pop()
            if ancestor == person_id:
                problems.append(f"Individual {person_id!r} is their own ancestor")
                break
            if ancestor not in seen:
                seen.add(ancestor)
                stack.extend(parents.get(ancestor, []))

    pairs = set()
    for rel in pedigree.relationships:
        name = f"Relationship {rel.individual!r} -> {rel.relative!r}"
        if not rel.individual or not rel.relative:
            problems.append(f"{name}: individual and relative are required")
        for end in (rel.individual, rel.relative):
            if end and end not in known:
                problems.append(f"{name}: {end!r} does not resolve")
        if rel.individual and rel.individual == rel.relative:
            problems.append(f"{name}: an individual cannot be related to themselves")
        pair = frozenset((rel.individual, rel.relative))
        if pair in pairs:
            problems.append(f"{name}: more than one Relationship for this pair")
        pairs.add(pair)
        # Evidence describes the terms of a field, so it needs at least one term (proposed, under review)
        for field in SUBSET_FOR_FIELD:
            if getattr(rel, field + "_evidence") and not getattr(rel, field):
                problems.append(f"{name}: {field}_evidence is set and {field} has no terms")
        evidence_values = rel.DESCRIPTOR.fields_by_name["social_legal_relationship_evidence"].enum_type.values_by_name
        if rel.social_legal_relationship_evidence == evidence_values["RELATIONSHIP_EVIDENCE_GENETICALLY_CONFIRMED"].number:
            problems.append(f"{name}: a social or legal relationship cannot be genetically confirmed")
        for field, subset in SUBSET_FOR_FIELD.items():
            codes = [term.code for term in getattr(rel, field)]
            for duplicate in sorted({c for c in codes if codes.count(c) > 1}):
                problems.append(f"{name}: {duplicate} is repeated in {field}")
            for term in getattr(rel, field):
                if not (term.code and term.system and term.version):
                    problems.append(f"{name}: a {field} term needs code, system and version")
                if kin is None or not term.code.startswith("KIN:"):
                    continue
                number = term.code[len("KIN:"):]
                if number not in kin["labels"]:
                    problems.append(f"{name}: {term.code} is not a KIN term")
                    continue
                if number in kin["deprecated"]:
                    problems.append(f"{name}: {term.code} is deprecated")
                if number not in kin["subsets"].get(subset, set()):
                    problems.append(f"{name}: {term.code} is not in the subset {subset}")
                if term.label and term.label != kin["labels"][number]:
                    problems.append(f"{name}: {term.code} has label {term.label!r}, KIN says {kin['labels'][number]!r}")
                if kin["version"] and term.version != kin["version"]:
                    problems.append(f"{name}: {term.code} cites KIN version {term.version!r}, the ontology given is {kin['version']!r}")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--kin-owl", help="path to kin.owl; enables the KIN term checks")
    parser.add_argument("--write-json", metavar="DIR", help="write each example as canonical proto3 JSON into DIR")
    args = parser.parse_args()

    kin = load_kin(args.kin_owl) if args.kin_owl else None
    examples = sorted(EXAMPLES_DIR.glob("*.yaml"))
    if not examples:
        sys.exit(f"No examples found in {EXAMPLES_DIR}")

    failed = 0
    with tempfile.TemporaryDirectory() as out_dir:
        pedigree_pb2 = compile_schema(out_dir)
        for path in examples:
            try:
                # YAML -> JSON text -> Pedigree, with strict proto3 JSON parsing
                document = yaml.safe_load(path.read_text(encoding="utf-8"))
                pedigree = json_format.Parse(json.dumps(document), pedigree_pb2.Pedigree())
                problems = check_rules(pedigree, kin)
            except (yaml.YAMLError, json_format.ParseError, TypeError) as error:
                problems = [f"does not parse: {error}"]
                pedigree = None
            if problems:
                failed += 1
                print(f"FAIL  {path.name}")
                for problem in problems:
                    print(f"        {problem}")
                continue
            print(f"ok    {path.name}")
            if args.write_json:
                target = pathlib.Path(args.write_json)
                target.mkdir(parents=True, exist_ok=True)
                (target / (path.stem + ".json")).write_text(json_format.MessageToJson(pedigree) + "\n", encoding="utf-8")

    checked = "schema, structural rules" + (" and KIN terms" if kin else "")
    print(f"{len(examples) - failed} of {len(examples)} examples pass ({checked}).")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
