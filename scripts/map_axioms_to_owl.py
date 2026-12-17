from __future__ import annotations

import argparse
import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, XSD


DEFAULT_PREFIXES = {
    "": "https://kastle-lab.org/polymodo/lod/ontology#",
    "owl": str(OWL),
    "rdf": str(RDF),
    "rdfs": str(RDFS),
    "xsd": str(XSD),
    "dcterms": "http://purl.org/dc/terms/",
    "polymodo-ont": "https://kastle-lab.org/polymodo/lod/ontology#",
}

DATATYPE_PREFIXES = {"xsd", "rdf", "rdfs"}
DATATYPE_TERMS = {"rdfs:Literal", "rdf:langString"}
SUBCLASS_PREDICATES = {"rdfs:subClassOf", "subClassOf", "subclassOf"}
SUBPROPERTY_PREDICATES = {
    "rdfs:subPropertyOf",
    "subPropertyOf",
    "subpropertyOf",
}
PROPERTY_TYPES = {"O", "D", "A"}
FUNCTIONALITY_TYPES = {"F", "I"}
CARDINALITY_PREDICATES = {
    OWL.minCardinality,
    OWL.maxCardinality,
    OWL.cardinality,
    OWL.minQualifiedCardinality,
    OWL.maxQualifiedCardinality,
    OWL.qualifiedCardinality,
}


@dataclass(frozen=True)
class AxiomRow:
    line_number: int
    pattern: str
    subject: str
    predicate: str
    object: str
    axiom_numbers: tuple[int, ...]
    rationale: str
    property_type: str
    symmetry: str
    transitivity: str
    reflexivity: str
    functionality: str


@dataclass
class OntologyContext:
    graph: Graph
    prefixes: dict[str, str]
    terms: dict[str, URIRef]
    classes: set[str]
    object_properties: set[str]
    datatype_properties: set[str]
    has_existing_graph: bool = False

    @property
    def default_entity_namespace(self) -> Namespace:
        if "aplo-ont" in self.prefixes:
            return Namespace(self.prefixes["aplo-ont"])
        if "" in self.prefixes:
            return Namespace(self.prefixes[""])
        return Namespace(next(iter(self.prefixes.values())))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Translate tabular axiom numbers into OWL/Turtle axioms with rdflib."
    )
    parser.add_argument(
        "--axioms",
        default="scripts/axioms.csv",
        type=Path,
        help="CSV file containing Subject, Predicate, Object, and Axioms applicable.",
    )
    parser.add_argument(
        "--existing",
        type=Path,
        help="Optional existing Turtle OWL file used for prefix/name matching.",
    )
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Path for the generated OWL/Turtle output.",
    )
    parser.add_argument(
        "--pattern",
        action="append",
        help=(
            "Optional pattern filter. May be repeated. Matches semicolon-separated "
            "Pattern cells case-insensitively."
        ),
    )
    parser.add_argument(
        "--property-characteristics",
        action="store_true",
        help=(
            "Also emit the Symmetry/Asymmetry, Transitivity, Reflexivity/"
            "irreflexivity, and Functional/Inverse Functional columns."
        ),
    )
    parser.add_argument(
        "--check-owl2-dl",
        action="store_true",
        help=(
            "Check OWL 2 DL simple-property restrictions before writing the "
            "generated ontology."
        ),
    )
    return parser.parse_args()


def parse_axiom_numbers(value: str) -> tuple[int, ...]:
    numbers = []
    for part in re.split(r"[,;\s]+", value.strip()):
        if not part:
            continue
        try:
            numbers.append(int(part))
        except ValueError as exc:
            raise ValueError(f"Invalid axiom number {part!r}") from exc
    return tuple(numbers)


def normalise_code(value: str) -> str:
    return value.strip().upper()


def load_axiom_rows(path: Path) -> list[AxiomRow]:
    rows: list[AxiomRow] = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = {
            "Pattern",
            "Subject",
            "Predicate",
            "Object",
            "Axioms applicable",
            "Property Type (O/D/A)",
            "Symmetry/Asymmetry (S/A)",
            "Transitivity (T/F)",
            "Reflexivity/irreflexivity (R/I)",
            "Functional/Inverse Functional (F/I)",
        }
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(
                f"{path} is missing required columns: {', '.join(sorted(missing))}")

        for index, row in enumerate(reader, start=2):
            rows.append(
                AxiomRow(
                    line_number=index,
                    pattern=(row.get("Pattern") or "").strip(),
                    subject=(row.get("Subject") or "").strip(),
                    predicate=(row.get("Predicate") or "").strip(),
                    object=(row.get("Object") or "").strip(),
                    axiom_numbers=parse_axiom_numbers(
                        row.get("Axioms applicable") or ""),
                    rationale=(row.get("Rationale") or "").strip(),
                    property_type=normalise_code(
                        row.get("Property Type (O/D/A)") or ""),
                    symmetry=(row.get("Symmetry/Asymmetry (S/A)")
                              or "").strip().upper(),
                    transitivity=(row.get("Transitivity (T/F)")
                                  or "").strip().upper(),
                    reflexivity=(
                        row.get("Reflexivity/irreflexivity (R/I)") or "").strip().upper(),
                    functionality=normalise_code(
                        row.get("Functional/Inverse Functional (F/I)") or ""),
                )
            )
    return rows


def validate_row(row: AxiomRow) -> None:
    """Validate CSV metadata that determines the OWL property kind."""
    if row.predicate in SUBCLASS_PREDICATES | SUBPROPERTY_PREDICATES:
        if any((
            row.property_type,
            row.symmetry,
            row.transitivity,
            row.reflexivity,
            row.functionality,
        )):
            raise ValueError(
                f"CSV line {row.line_number}: {row.predicate} is not a "
                "property declaration; leave its property metadata blank."
            )
        if any(number != 1 for number in row.axiom_numbers):
            raise ValueError(
                f"CSV line {row.line_number}: {row.predicate} supports only "
                "axiom number 1."
            )
        return

    if row.property_type not in PROPERTY_TYPES:
        raise ValueError(
            f"CSV line {row.line_number}: Property Type (O/D/A) must be "
            f"one of O, D, or A; got {row.property_type or 'blank'}."
        )
    if row.functionality and row.functionality not in FUNCTIONALITY_TYPES:
        raise ValueError(
            f"CSV line {row.line_number}: Functional/Inverse Functional "
            f"(F/I) must be F, I, or blank; got {row.functionality!r}."
        )
    allowed_characteristics = (
        ("Symmetry/Asymmetry (S/A)", row.symmetry, {"S", "A"}),
        ("Transitivity (T/F)", row.transitivity, {"T", "F"}),
        ("Reflexivity/irreflexivity (R/I)", row.reflexivity, {"R", "I"}),
    )
    for column, value, valid in allowed_characteristics:
        if value and value not in valid:
            raise ValueError(
                f"CSV line {row.line_number}: {column} must be one of "
                f"{', '.join(sorted(valid))}, or blank; got {value!r}."
            )
    if row.property_type == "D" and not is_datatype(row.object):
        raise ValueError(
            f"CSV line {row.line_number}: data property {row.predicate!r} "
            f"needs a datatype object, not {row.object!r}."
        )
    if row.property_type == "O" and is_datatype(row.object):
        raise ValueError(
            f"CSV line {row.line_number}: object property {row.predicate!r} "
            f"cannot use datatype {row.object!r} as its filler."
        )
    if row.property_type != "O" and row.functionality == "I":
        raise ValueError(
            f"CSV line {row.line_number}: inverse functionality is only "
            "available for object properties."
        )
    if row.property_type == "D" and set(row.axiom_numbers).intersection({8, 13, 14, 15, 16}):
        raise ValueError(
            f"CSV line {row.line_number}: inverse axioms require an object property."
        )
    if row.property_type != "O" and any(
        value for value in (row.symmetry, row.transitivity, row.reflexivity)
    ):
        raise ValueError(
            f"CSV line {row.line_number}: symmetry, transitivity, and "
            "reflexivity characteristics apply only to object properties."
        )
    if row.property_type == "A":
        unsupported = set(row.axiom_numbers).difference({3, 5})
        if unsupported:
            numbers = ", ".join(str(number) for number in sorted(unsupported))
            raise ValueError(
                f"CSV line {row.line_number}: annotation properties support "
                f"only domain/range axioms 3 and 5, not {numbers}."
            )


def build_graph() -> Graph:
    graph = Graph()
    for prefix, namespace in DEFAULT_PREFIXES.items():
        graph.bind(prefix, Namespace(namespace), replace=True)
    return graph


def local_name(term: str | URIRef) -> str:
    value = str(term)
    if value.startswith("<") and value.endswith(">"):
        value = value[1:-1]
    if "#" in value:
        return value.rsplit("#", 1)[1]
    if "/" in value:
        return value.rstrip("/").rsplit("/", 1)[1]
    if ":" in value:
        return value.split(":", 1)[1]
    return value


def namespace_prefixes(graph: Graph) -> dict[str, str]:
    prefixes = dict(DEFAULT_PREFIXES)
    for prefix, namespace in graph.namespaces():
        prefixes[prefix or ""] = str(namespace)
    return prefixes


def is_prefixed(term: str) -> bool:
    return bool(re.match(r"^[A-Za-z][\w-]*:[^\s]+$", term))


def is_datatype(term: str) -> bool:
    if term in DATATYPE_TERMS:
        return True
    if is_prefixed(term):
        return term.split(":", 1)[0] in DATATYPE_PREFIXES and term != "rdfs:Class"
    return False


def uri_for_prefixed(term: str, prefixes: dict[str, str]) -> URIRef:
    prefix, name = term.split(":", 1)
    if prefix not in prefixes:
        raise ValueError(f"Unknown prefix {prefix!r} in term {term!r}")
    return URIRef(prefixes[prefix] + name)


def resolve(term: str, ctx: OntologyContext) -> URIRef:
    term = term.strip()
    if not term:
        raise ValueError("Cannot resolve an empty term")
    if term.startswith("<") and term.endswith(">"):
        return URIRef(term[1:-1])
    if is_prefixed(term):
        return uri_for_prefixed(term, ctx.prefixes)
    if term in ctx.terms:
        return ctx.terms[term]
    return URIRef(str(ctx.default_entity_namespace) + term)


def collect_terms(graph: Graph) -> tuple[dict[str, URIRef], set[str], set[str], set[str]]:
    terms: dict[str, URIRef] = {}
    classes: set[str] = set()
    object_properties: set[str] = set()
    datatype_properties: set[str] = set()

    for subject in set(graph.subjects()) | set(graph.objects()):
        if isinstance(subject, URIRef):
            terms.setdefault(local_name(subject), subject)

    for subject, _, kind in graph.triples((None, RDF.type, None)):
        if not isinstance(subject, URIRef):
            continue
        name = local_name(subject)
        terms[name] = subject
        if kind == OWL.Class:
            classes.add(name)
        elif kind == OWL.ObjectProperty:
            object_properties.add(name)
        elif kind == OWL.DatatypeProperty:
            datatype_properties.add(name)

    for subject, label in graph.subject_objects(RDFS.label):
        if isinstance(subject, URIRef) and isinstance(label, Literal):
            label_text = str(label)
            if re.fullmatch(r"[A-Za-z_][\w.-]*", label_text):
                terms.setdefault(label_text, subject)

    return terms, classes, object_properties, datatype_properties


def parse_existing_ontology(path: Path | None) -> OntologyContext:
    graph = build_graph()
    has_existing_graph = path is not None
    if path is not None:
        graph.parse(path, format="turtle")

    prefixes = namespace_prefixes(graph)
    for prefix, namespace in prefixes.items():
        graph.bind(prefix, Namespace(namespace), replace=True)
    terms, classes, object_properties, datatype_properties = collect_terms(
        graph)
    return OntologyContext(
        graph=graph,
        prefixes=prefixes,
        terms=terms,
        classes=classes,
        object_properties=object_properties,
        datatype_properties=datatype_properties,
        has_existing_graph=has_existing_graph,
    )


def pattern_matches(row: AxiomRow, filters: Iterable[str] | None) -> bool:
    if not filters:
        return True
    wanted = {item.strip().casefold() for item in filters}
    row_patterns = {item.strip().casefold() for item in row.pattern.split(";")}
    return bool(wanted.intersection(row_patterns))


def add_restriction(
    graph: Graph,
    property_: URIRef | BNode,
    predicate: URIRef,
    value: URIRef | Literal,
    filler: URIRef | None = None,
) -> BNode:
    restriction = BNode()
    graph.add((restriction, RDF.type, OWL.Restriction))
    graph.add((restriction, OWL.onProperty, property_))
    graph.add((restriction, predicate, value))
    if filler is not None:
        graph.add((restriction, OWL.onDataRange if is_datatype_iri(
            filler) else OWL.onClass, filler))
    return restriction


def inverse_property_node(graph: Graph, property_: URIRef) -> BNode:
    node = BNode()
    graph.add((node, OWL.inverseOf, property_))
    return node


def cardinality(value: int) -> Literal:
    return Literal(value, datatype=XSD.nonNegativeInteger)


def is_datatype_iri(iri: URIRef) -> bool:
    value = str(iri)
    return (
        value.startswith(str(XSD))
        or value in {str(RDFS.Literal), str(RDF.langString)}
    )


def add_axiom(graph: Graph, row: AxiomRow, number: int, ctx: OntologyContext) -> bool:
    subject = resolve(row.subject, ctx)
    predicate = resolve(row.predicate, ctx)
    obj = resolve(row.object, ctx)

    if number == 1 and row.predicate in SUBPROPERTY_PREDICATES:
        graph.add((subject, RDFS.subPropertyOf, obj))
    elif number == 1:
        graph.add((subject, RDFS.subClassOf, obj))
    elif number == 2:
        graph.add((subject, OWL.disjointWith, obj))
    elif number == 3:
        if row.property_type == "A":
            # Annotation properties cannot appear in OWL DL restrictions.
            graph.add((predicate, RDFS.domain, subject))
        else:
            top = RDFS.Literal if row.property_type == "D" else OWL.Thing
            restriction = add_restriction(graph, predicate, OWL.someValuesFrom, top)
            graph.add((restriction, RDFS.subClassOf, subject))
    elif number == 4:
        restriction = add_restriction(
            graph, predicate, OWL.someValuesFrom, obj)
        graph.add((restriction, RDFS.subClassOf, subject))
    elif number == 5:
        if row.property_type == "A":
            graph.add((predicate, RDFS.range, obj))
        else:
            restriction = add_restriction(graph, predicate, OWL.allValuesFrom, obj)
            graph.add((OWL.Thing, RDFS.subClassOf, restriction))
    elif number == 6:
        restriction = add_restriction(graph, predicate, OWL.allValuesFrom, obj)
        graph.add((subject, RDFS.subClassOf, restriction))
    elif number == 7:
        restriction = add_restriction(
            graph, predicate, OWL.someValuesFrom, obj)
        graph.add((subject, RDFS.subClassOf, restriction))
    elif number == 8:
        if is_datatype(row.object):
            return False
        restriction = add_restriction(graph, inverse_property_node(
            graph, predicate), OWL.someValuesFrom, subject)
        graph.add((obj, RDFS.subClassOf, restriction))
    elif number == 9:
        restriction = add_restriction(graph, predicate, OWL.maxCardinality, cardinality(1))
        graph.add((OWL.Thing, RDFS.subClassOf, restriction))
    elif number == 10:
        restriction = add_restriction(
            graph,
            predicate,
            OWL.maxQualifiedCardinality,
            cardinality(1),
            obj,
        )
        graph.add((OWL.Thing, RDFS.subClassOf, restriction))
    elif number == 11:
        restriction = add_restriction(
            graph, predicate, OWL.maxCardinality, cardinality(1))
        graph.add((subject, RDFS.subClassOf, restriction))
    elif number == 12:
        restriction = add_restriction(
            graph,
            predicate,
            OWL.maxQualifiedCardinality,
            cardinality(1),
            obj,
        )
        graph.add((subject, RDFS.subClassOf, restriction))
    elif number == 13:
        if row.property_type != "O":
            raise ValueError(f"CSV line {row.line_number}: axiom 13 requires an object property.")
        restriction = add_restriction(
            graph, inverse_property_node(graph, predicate), OWL.maxCardinality, cardinality(1)
        )
        graph.add((OWL.Thing, RDFS.subClassOf, restriction))
    elif number == 14:
        if is_datatype(row.subject):
            return False
        restriction = add_restriction(
            graph,
            inverse_property_node(graph, predicate),
            OWL.maxQualifiedCardinality,
            cardinality(1),
            subject,
        )
        graph.add((OWL.Thing, RDFS.subClassOf, restriction))
    elif number == 15:
        if is_datatype(row.object):
            return False
        restriction = add_restriction(
            graph,
            inverse_property_node(graph, predicate),
            OWL.maxCardinality,
            cardinality(1),
        )
        graph.add((obj, RDFS.subClassOf, restriction))
    elif number == 16:
        if is_datatype(row.object) or is_datatype(row.subject):
            return False
        restriction = add_restriction(
            graph,
            inverse_property_node(graph, predicate),
            OWL.maxQualifiedCardinality,
            cardinality(1),
            subject,
        )
        graph.add((obj, RDFS.subClassOf, restriction))
    elif number == 17:
        restriction = add_restriction(
            graph,
            predicate,
            OWL.minQualifiedCardinality,
            cardinality(0),
            obj,
        )
        graph.add((subject, RDFS.subClassOf, restriction))
    else:
        raise ValueError(
            f"Unsupported axiom number {number} on CSV line {row.line_number}")
    return True


def declaration_plan(rows: list[AxiomRow], ctx: OntologyContext) -> dict[str, set[URIRef]]:
    plan: dict[str, set[URIRef]] = {
        "classes": set(),
        "object_properties": set(),
        "datatype_properties": set(),
        "annotation_properties": set(),
    }
    for row in rows:
        subject = resolve(row.subject, ctx)
        obj = resolve(row.object, ctx)
        if row.predicate in SUBPROPERTY_PREDICATES:
            continue
        if row.predicate in SUBCLASS_PREDICATES or row.property_type != "A":
            if not is_datatype(row.subject) and local_name(subject) not in ctx.classes:
                plan["classes"].add(subject)
            if not is_datatype(row.object) and local_name(obj) not in ctx.classes:
                plan["classes"].add(obj)

        if row.predicate in SUBCLASS_PREDICATES:
            continue
        predicate = resolve(row.predicate, ctx)
        if row.property_type == "O" and local_name(predicate) not in ctx.object_properties:
            plan["object_properties"].add(predicate)
        elif row.property_type == "D" and local_name(predicate) not in ctx.datatype_properties:
            plan["datatype_properties"].add(predicate)
        elif row.property_type == "A":
            plan["annotation_properties"].add(predicate)
    return plan


def add_declarations(graph: Graph, rows: list[AxiomRow], ctx: OntologyContext) -> dict[str, set[URIRef]]:
    plan = declaration_plan(rows, ctx)
    for class_ in plan["classes"]:
        graph.add((class_, RDF.type, OWL.Class))
    for property_ in plan["object_properties"]:
        graph.add((property_, RDF.type, OWL.ObjectProperty))
    for property_ in plan["datatype_properties"]:
        graph.add((property_, RDF.type, OWL.DatatypeProperty))
    for property_ in plan["annotation_properties"]:
        graph.add((property_, RDF.type, OWL.AnnotationProperty))
    return plan


def graph_term(graph: Graph, term: URIRef) -> str:
    try:
        return graph.qname(term)
    except Exception:
        return str(term)


def print_declaration_log(ctx: OntologyContext, plan: dict[str, set[URIRef]]) -> None:
    if not ctx.has_existing_graph or not any(plan.values()):
        return

    labels = {
        "classes": "classes",
        "object_properties": "object properties",
        "datatype_properties": "datatype properties",
        "annotation_properties": "annotation properties",
    }
    print("Declared missing CSV terms in existing ontology:")
    for key in (
        "classes",
        "object_properties",
        "datatype_properties",
        "annotation_properties",
    ):
        values = sorted(graph_term(ctx.graph, term) for term in plan[key])
        if values:
            print(f"  {labels[key]}: {', '.join(values)}")


def add_characteristics(graph: Graph, row: AxiomRow, ctx: OntologyContext) -> None:
    if row.predicate in SUBCLASS_PREDICATES | SUBPROPERTY_PREDICATES:
        return
    predicate = resolve(row.predicate, ctx)
    if row.functionality == "F":
        graph.add((predicate, RDF.type, OWL.FunctionalProperty))
    elif row.functionality == "I":
        graph.add((predicate, RDF.type, OWL.InverseFunctionalProperty))

    if row.property_type != "O":
        return
    if row.symmetry == "S":
        graph.add((predicate, RDF.type, OWL.SymmetricProperty))
    elif row.symmetry == "A":
        graph.add((predicate, RDF.type, OWL.AsymmetricProperty))
    if row.transitivity == "T":
        graph.add((predicate, RDF.type, OWL.TransitiveProperty))
    if row.reflexivity == "R":
        graph.add((predicate, RDF.type, OWL.ReflexiveProperty))
    elif row.reflexivity == "I":
        graph.add((predicate, RDF.type, OWL.IrreflexiveProperty))


def select_rows(rows: list[AxiomRow], ctx: OntologyContext, args: argparse.Namespace) -> list[AxiomRow]:
    selected = []
    property_kinds: dict[URIRef, tuple[str, int]] = {}
    for row in rows:
        validate_row(row)
        if not pattern_matches(row, args.pattern):
            continue
        if row.predicate not in SUBCLASS_PREDICATES | SUBPROPERTY_PREDICATES:
            predicate = resolve(row.predicate, ctx)
            previous = property_kinds.get(predicate)
            if previous and previous[0] != row.property_type:
                raise ValueError(
                    f"CSV lines {previous[1]} and {row.line_number}: "
                    f"property {row.predicate!r} is declared as both "
                    f"{previous[0]} and {row.property_type}."
                )
            property_kinds[predicate] = (row.property_type, row.line_number)
        selected.append(row)
    return selected


def add_rows_to_graph(
    rows: list[AxiomRow],
    ctx: OntologyContext,
    include_declarations: bool,
    include_characteristics: bool,
) -> int:
    graph = ctx.graph
    if include_declarations:
        add_declarations(graph, rows, ctx)

    emitted_count = 0
    for row in rows:
        # Hierarchy rows already specify their axiom in the predicate column.
        hierarchy = SUBCLASS_PREDICATES | SUBPROPERTY_PREDICATES
        numbers = row.axiom_numbers or ((1,) if row.predicate in hierarchy else ())
        for number in numbers:
            if add_axiom(graph, row, number, ctx):
                emitted_count += 1
        if include_characteristics:
            add_characteristics(graph, row, ctx)
    return emitted_count


def property_base(graph: Graph, expression: URIRef | BNode) -> URIRef | None:
    """Return the named property behind an RDF-encoded inverse expression."""
    if isinstance(expression, URIRef):
        return expression
    inverse = next(graph.objects(expression, OWL.inverseOf), None)
    return inverse if isinstance(inverse, URIRef) else None


def owl_list_members(graph: Graph, head: URIRef | BNode) -> list[URIRef | BNode]:
    """Read an RDF collection without failing validation on a malformed list."""
    members: list[URIRef | BNode] = []
    current: URIRef | BNode = head
    visited: set[URIRef | BNode] = set()
    while current != RDF.nil:
        if current in visited:
            return []
        visited.add(current)
        first = next(graph.objects(current, RDF.first), None)
        rest = next(graph.objects(current, RDF.rest), None)
        if first is None or rest is None or not isinstance(rest, (URIRef, BNode)):
            return []
        if isinstance(first, (URIRef, BNode)):
            members.append(first)
        current = rest
    return members


def object_properties_in_graph(graph: Graph) -> set[URIRef]:
    """Collect named object properties, including ones implied by OWL syntax."""
    properties = {
        property_
        for property_ in graph.subjects(RDF.type, OWL.ObjectProperty)
        if isinstance(property_, URIRef)
    }
    characteristic_types = {
        OWL.TransitiveProperty,
        OWL.SymmetricProperty,
        OWL.AsymmetricProperty,
        OWL.ReflexiveProperty,
        OWL.IrreflexiveProperty,
        OWL.InverseFunctionalProperty,
    }
    for characteristic in characteristic_types:
        properties.update(
            property_
            for property_ in graph.subjects(RDF.type, characteristic)
            if isinstance(property_, URIRef)
        )
    for property_, chain in graph.subject_objects(OWL.propertyChainAxiom):
        if isinstance(property_, URIRef):
            properties.add(property_)
        for member in owl_list_members(graph, chain):
            base = property_base(graph, member)
            if base is not None:
                properties.add(base)
    for restriction in graph.subjects(RDF.type, OWL.Restriction):
        if any(graph.objects(restriction, OWL.onClass)) or any(
            graph.objects(restriction, OWL.hasSelf)
        ):
            for expression in graph.objects(restriction, OWL.onProperty):
                base = property_base(graph, expression)
                if base is not None:
                    properties.add(base)
    return properties


def check_owl2_simple_properties(graph: Graph) -> list[str]:
    """Return OWL 2 DL violations of the simple-object-property restriction.

    This deliberately focused checker implements the simple-role portion of
    OWL 2 DL's global restrictions. It is not a replacement for a complete
    OWL 2 DL parser or reasoner.
    """
    object_properties = object_properties_in_graph(graph)
    composite: set[URIRef] = {OWL.topObjectProperty, OWL.bottomObjectProperty}
    object_properties.update(composite)
    edges: dict[URIRef, set[URIRef]] = {}

    def add_edge(child: URIRef | None, parent: URIRef | None) -> None:
        if child is None or parent is None:
            return
        object_properties.update({child, parent})
        edges.setdefault(child, set()).add(parent)

    for property_ in graph.subjects(RDF.type, OWL.TransitiveProperty):
        base = property_base(graph, property_)
        if base is not None:
            object_properties.add(base)
            composite.add(base)
    for target, chain in graph.subject_objects(OWL.propertyChainAxiom):
        base = property_base(graph, target)
        if base is not None and len(owl_list_members(graph, chain)) > 1:
            object_properties.add(base)
            composite.add(base)
    for child, parent in graph.subject_objects(RDFS.subPropertyOf):
        child_base = property_base(graph, child)
        parent_base = property_base(graph, parent)
        if child_base in object_properties or parent_base in object_properties:
            add_edge(child_base, parent_base)
    for left, right in graph.subject_objects(OWL.equivalentProperty):
        left_base = property_base(graph, left)
        right_base = property_base(graph, right)
        if left_base in object_properties or right_base in object_properties:
            add_edge(left_base, right_base)
            add_edge(right_base, left_base)
    for left, right in graph.subject_objects(OWL.inverseOf):
        left_base = property_base(graph, left)
        right_base = property_base(graph, right)
        if left_base in object_properties or right_base in object_properties:
            add_edge(left_base, right_base)
            add_edge(right_base, left_base)

    # A property is non-simple when it is composite or has a composite
    # (direct or indirect) subproperty. Propagate each composite property up
    # the object-property hierarchy.
    non_simple = set(composite)
    pending = list(composite)
    while pending:
        child = pending.pop()
        for parent in edges.get(child, set()):
            if parent not in non_simple:
                non_simple.add(parent)
                pending.append(parent)

    violations: set[tuple[str, URIRef]] = set()

    def require_simple(context: str, expression: URIRef | BNode) -> None:
        property_ = property_base(graph, expression)
        if property_ in non_simple:
            violations.add((context, property_))

    characteristic_labels = {
        OWL.FunctionalProperty: "FunctionalObjectProperty",
        OWL.InverseFunctionalProperty: "InverseFunctionalObjectProperty",
        OWL.IrreflexiveProperty: "IrreflexiveObjectProperty",
        OWL.AsymmetricProperty: "AsymmetricObjectProperty",
    }
    for characteristic, label in characteristic_labels.items():
        for property_ in graph.subjects(RDF.type, characteristic):
            base = property_base(graph, property_)
            if base in object_properties:
                require_simple(label, property_)

    for left, right in graph.subject_objects(OWL.propertyDisjointWith):
        require_simple("DisjointObjectProperties", left)
        require_simple("DisjointObjectProperties", right)
    for node in graph.subjects(RDF.type, OWL.AllDisjointProperties):
        for head in graph.objects(node, OWL.members):
            for member in owl_list_members(graph, head):
                require_simple("DisjointObjectProperties", member)

    for restriction in graph.subjects(RDF.type, OWL.Restriction):
        properties = list(graph.objects(restriction, OWL.onProperty))
        if any(graph.objects(restriction, OWL.hasSelf)):
            for property_ in properties:
                require_simple("ObjectHasSelf", property_)
        if any(graph.objects(restriction, predicate) for predicate in CARDINALITY_PREDICATES):
            for property_ in properties:
                base = property_base(graph, property_)
                if base in object_properties:
                    require_simple("ObjectCardinalityRestriction", property_)

    return [
        f"{context} uses non-simple object property {graph_term(graph, property_)}"
        for context, property_ in sorted(violations, key=lambda item: (item[0], str(item[1])))
    ]


def main() -> int:
    args = parse_args()
    rows = load_axiom_rows(args.axioms)
    ctx = parse_existing_ontology(args.existing)
    selected = select_rows(rows, ctx, args)
    if not selected:
        raise SystemExit(
            "No axiom rows matched the selected filters/existing ontology.")

    include_declarations = True
    plan = declaration_plan(selected, ctx)
    print_declaration_log(ctx, plan)
    emitted = add_rows_to_graph(
        selected,
        ctx,
        include_declarations=include_declarations,
        include_characteristics=args.property_characteristics,
    )

    if args.check_owl2_dl:
        violations = check_owl2_simple_properties(ctx.graph)
        if violations:
            detail = "\n".join(f"  - {violation}" for violation in violations)
            raise SystemExit(
                "OWL 2 DL simple-property check failed:\n" + detail)
        print("OWL 2 DL simple-property check: passed")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    ctx.graph.serialize(destination=args.output, format="turtle")

    print(f"Wrote {args.output}")
    print(f"Rows translated: {len(selected)}")
    print(f"Axioms emitted: {emitted}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
