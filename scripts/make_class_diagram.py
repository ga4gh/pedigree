#!/usr/bin/env python3
"""Generate the class diagram of the Pedigree conceptual model.

Writes two files from the one model description below, so they cannot drift
apart:

- docs/source/images/classes.svg   the figure shown in the documentation
- docs/source/class-diagram.xml    the same diagram for diagrams.net (draw.io)

Usage:
    python scripts/make_class_diagram.py

The script needs only the Python standard library. When a field is added,
renamed or removed in the .proto files, change CLASSES below and run it again.
"""

import pathlib
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
SVG_PATH = ROOT / "docs" / "source" / "images" / "classes.svg"
DRAWIO_PATH = ROOT / "docs" / "source" / "class-diagram.xml"

TITLE = "GA4GH Pedigree Conceptual Model — v1"
HEADER_HEIGHT = 34
ROW_HEIGHT = 26

# name -> (x, y, width, [(field, type, multiplicity), ...])
CLASSES = {
    "Individual": (220, 130, 400, [
        ("id", "string", "1..1"),
        ("sex_assigned_at_birth", "SexAssignedAtBirth", "0..1"),
        ("gender_identity", "GenderIdentity", "0..1"),
        ("name", "string", "0..1"),
        ("date_of_birth", "string", "0..1"),
        ("age", "TimeElement", "0..1"),
        ("population_descriptors", "OntologyClass", "0..*"),
        ("life_status", "LifeStatus", "0..1"),
        ("egg_parent_individual_id", "string", "0..1"),
        ("sperm_parent_individual_id", "string", "0..1"),
        ("external_identifiers", "ExternalIdentifier", "0..*"),
        ("egg_parent_evidence", "RelationshipEvidence", "0..1"),
        ("sperm_parent_evidence", "RelationshipEvidence", "0..1"),
    ]),
    "Relationship": (760, 130, 380, [
        ("individual", "string", "1..1"),
        ("relative", "string", "1..1"),
        ("biological_relationship", "Coding", "0..*"),
        ("social_legal_relationship", "Coding", "0..*"),
        ("twin_group", "TwinType", "0..1"),
        ("consanguinity", "boolean", "0..1"),
        ("consanguinity_note", "string", "0..1"),
        ("biological_relationship_evidence", "RelationshipEvidence", "0..1"),
        ("social_legal_relationship_evidence", "RelationshipEvidence", "0..1"),
    ]),
    "Pedigree": (1280, 130, 340, [
        ("id", "string", "1..1"),
        ("index_patients", "string", "0..*"),
        ("individuals", "Individual", "0..*"),
        ("relationships", "Relationship", "0..*"),
        ("status", "PedigreeStatus", "0..1"),
        ("narrative", "string", "0..1"),
        ("date", "string", "0..1"),
    ]),
    "ExternalIdentifier": (220, 560, 400, [
        ("external_id", "string", "1..1"),
        ("external_id_system", "string", "1..1"),
        ("external_system_endpoint", "string", "0..1"),
    ]),
    "Coding": (760, 560, 380, [
        ("code", "string", "1..1"),
        ("label", "string", "0..1"),
        ("system", "string", "1..1"),
        ("version", "string", "1..1"),
    ]),
}

WIDTH, HEIGHT = 1700, 760
BLUE, GREEN, ORANGE, GREY = "#2b5c8a", "#2e7d4f", "#b8651b", "#5f6b7a"


def box_height(name):
    return HEADER_HEIGHT + ROW_HEIGHT * len(CLASSES[name][3])


def row_y(name, field):
    """Vertical centre of a field's row."""
    _, y, _, fields = CLASSES[name]
    index = [f[0] for f in fields].index(field)
    return y + HEADER_HEIGHT + ROW_HEIGHT * index + ROW_HEIGHT / 2


def edges():
    """The connectors: (points, colour, dashed, label, label position, anchor)."""
    ix, iy, iw, _ = CLASSES["Individual"]
    rx, ry, rw, _ = CLASSES["Relationship"]
    px, py, pw, _ = CLASSES["Pedigree"]
    ex, ey, ew, _ = CLASSES["ExternalIdentifier"]
    cx, cy, cw, _ = CLASSES["Coding"]
    return [
        # Pedigree contains Individuals (routed over the top of Relationship)
        ([(px, row_y("Pedigree", "individuals")), (px - 50, row_y("Pedigree", "individuals")), (px - 50, 90),
          (ix + iw / 2, 90), (ix + iw / 2, iy)], BLUE, False, "individuals 0..*", (rx + rw / 2, 82), "middle"),
        # Pedigree contains Relationships
        ([(px, row_y("Pedigree", "relationships")), (rx + rw, row_y("Pedigree", "relationships"))], BLUE, False,
         "relationships 0..*", ((px + rx + rw) / 2, row_y("Pedigree", "relationships") + 18), "middle"),
        # Relationship refers to two Individuals by id
        ([(rx, row_y("Relationship", "individual") - 4), (ix + iw, row_y("Individual", "id") - 4)], GREY, True,
         "individual, relative → id", ((rx + ix + iw) / 2, row_y("Relationship", "individual") - 9), "middle"),
        ([(rx, row_y("Relationship", "relative")), (rx - 60, row_y("Relationship", "relative")),
          (rx - 60, row_y("Individual", "id") + 8), (ix + iw, row_y("Individual", "id") + 8)], GREY, True,
         "", (0, 0), "middle"),
        # Individual refers to its egg parent and sperm parent by id
        ([(ix, row_y("Individual", "egg_parent_individual_id")), (ix - 40, row_y("Individual", "egg_parent_individual_id")),
          (ix - 40, row_y("Individual", "id") + 4), (ix, row_y("Individual", "id") + 4)], ORANGE, True,
         "egg parent → id", (ix - 82, row_y("Individual", "egg_parent_individual_id") + 4), "end"),
        ([(ix, row_y("Individual", "sperm_parent_individual_id")), (ix - 70, row_y("Individual", "sperm_parent_individual_id")),
          (ix - 70, row_y("Individual", "id") - 6), (ix, row_y("Individual", "id") - 6)], ORANGE, True,
         "sperm parent → id", (ix - 82, row_y("Individual", "sperm_parent_individual_id") + 4), "end"),
        # Individual contains ExternalIdentifiers
        ([(ix + iw / 2, iy + box_height("Individual")), (ex + ew / 2, ey)], GREEN, False,
         "external_identifiers 0..*", (ix + iw / 2 + 10, (iy + box_height("Individual") + ey) / 2 + 4), "start"),
        # Relationship terms are Codings
        ([(rx + rw / 2, ry + box_height("Relationship")), (cx + cw / 2, cy)], GREEN, False,
         "biological_relationship, social_legal_relationship 0..*",
         (rx + rw / 2 + 10, (ry + box_height("Relationship") + cy) / 2 + 4), "start"),
    ]


def make_svg():
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" '
        f'role="img" aria-label="{escape(TITLE)}" font-family="Helvetica, Arial, sans-serif">',
        "<defs>",
    ]
    for colour in (BLUE, GREEN, ORANGE, GREY):
        out.append(f'<marker id="arrow{colour[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" '
                   f'markerHeight="9" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{colour}"/></marker>')
    out.append("</defs>")
    out.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="#ffffff"/>')
    out.append(f'<text x="{WIDTH / 2}" y="44" text-anchor="middle" font-size="22" font-weight="bold" fill="#1f3b57">'
               f"{escape(TITLE)}</text>")

    for points, colour, dashed, label, (lx, ly), anchor in edges():
        path = " ".join(f"{x:.0f},{y:.0f}" for x, y in points)
        dash = ' stroke-dasharray="7 5"' if dashed else ""
        out.append(f'<polyline points="{path}" fill="none" stroke="{colour}" stroke-width="1.8"{dash} '
                   f'marker-end="url(#arrow{colour[1:]})"/>')
        if label:
            out.append(f'<text x="{lx:.0f}" y="{ly:.0f}" text-anchor="{anchor}" font-size="12.5" fill="{colour}">'
                       f"{escape(label)}</text>")

    for name, (x, y, w, fields) in CLASSES.items():
        height = box_height(name)
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{height}" fill="#ffffff" stroke="{BLUE}" stroke-width="1.5"/>')
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{HEADER_HEIGHT}" fill="{BLUE}"/>')
        out.append(f'<text x="{x + w / 2}" y="{y + 23}" text-anchor="middle" font-size="15" font-weight="bold" '
                   f'fill="#ffffff">{escape(name)}</text>')
        for index, (field, kind, multiplicity) in enumerate(fields):
            top = y + HEADER_HEIGHT + ROW_HEIGHT * index
            if index % 2:
                out.append(f'<rect x="{x + 1}" y="{top}" width="{w - 2}" height="{ROW_HEIGHT}" fill="#f1f5f9"/>')
            base = top + 18
            out.append(f'<text x="{x + 12}" y="{base}" font-size="13" font-family="Menlo, Consolas, monospace" '
                       f'fill="#1f2933">{escape(field)}</text>')
            out.append(f'<text x="{x + w - 52}" y="{base}" text-anchor="end" font-size="12" fill="#52606d">'
                       f"{escape(kind)}</text>")
            out.append(f'<text x="{x + w - 12}" y="{base}" text-anchor="end" font-size="12" fill="#7b8794">'
                       f"{escape(multiplicity)}</text>")

    legend_x, legend_y = 1280, 560
    out.append(f'<text x="{legend_x}" y="{legend_y}" font-size="13" font-weight="bold" fill="#1f2933">Legend</text>')
    legend = [
        (BLUE, False, "contains"),
        (GREEN, False, "embedded type"),
        (GREY, True, "reference to an Individual by id"),
        (ORANGE, True, "parent reference (the biological tree)"),
    ]
    for index, (colour, dashed, text) in enumerate(legend):
        y = legend_y + 26 + index * 24
        dash = ' stroke-dasharray="7 5"' if dashed else ""
        out.append(f'<line x1="{legend_x}" y1="{y - 4}" x2="{legend_x + 48}" y2="{y - 4}" stroke="{colour}" '
                   f'stroke-width="1.8"{dash} marker-end="url(#arrow{colour[1:]})"/>')
        out.append(f'<text x="{legend_x + 60}" y="{y}" font-size="12.5" fill="#3e4c59">{escape(text)}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def make_drawio():
    """The same classes and connectors as an uncompressed diagrams.net file."""
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    swimlane = ("swimlane;fontStyle=1;align=center;verticalAlign=top;childLayout=stackLayout;horizontal=1;"
                f"startSize={HEADER_HEIGHT};horizontalStack=0;resizeParent=1;resizeLast=0;collapsible=0;marginBottom=0;"
                f"fillColor={BLUE};fontColor=#ffffff;strokeColor={BLUE};swimlaneFillColor=#ffffff;")
    row = ("text;strokeColor=none;fillColor=none;align=left;verticalAlign=top;spacingLeft=4;spacingRight=4;"
           "overflow=hidden;rotatable=0;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;")
    for name, (x, y, w, fields) in CLASSES.items():
        cells.append(f'<mxCell id="{name}" value="{escape(name)}" style="{swimlane}" parent="1" vertex="1">'
                     f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{box_height(name)}" as="geometry"/></mxCell>')
        for index, (field, kind, multiplicity) in enumerate(fields):
            value = escape(f"+ {field} : {kind} [{multiplicity}]")
            cells.append(f'<mxCell id="{name}.{field}" value="{value}" style="{row}" parent="{name}" vertex="1">'
                         f'<mxGeometry y="{HEADER_HEIGHT + ROW_HEIGHT * index}" width="{w}" height="{ROW_HEIGHT}" '
                         f'as="geometry"/></mxCell>')
    connectors = [
        ("Pedigree.individuals", "Individual", "individuals 0..*", BLUE, False),
        ("Pedigree.relationships", "Relationship", "relationships 0..*", BLUE, False),
        ("Relationship.individual", "Individual.id", "individual → id", GREY, True),
        ("Relationship.relative", "Individual.id", "relative → id", GREY, True),
        ("Individual.egg_parent_individual_id", "Individual.id", "egg parent → id", ORANGE, True),
        ("Individual.sperm_parent_individual_id", "Individual.id", "sperm parent → id", ORANGE, True),
        ("Individual.external_identifiers", "ExternalIdentifier", "external_identifiers 0..*", GREEN, False),
        ("Relationship.biological_relationship", "Coding", "biological_relationship 0..*", GREEN, False),
        ("Relationship.social_legal_relationship", "Coding", "social_legal_relationship 0..*", GREEN, False),
    ]
    for index, (source, target, label, colour, dashed) in enumerate(connectors):
        style = (f"edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;endArrow=block;endFill=1;strokeColor={colour};"
                 f"fontColor={colour};fontSize=11;" + ("dashed=1;" if dashed else ""))
        cells.append(f'<mxCell id="edge{index}" value="{escape(label)}" style="{style}" parent="1" source="{source}" '
                     f'target="{target}" edge="1"><mxGeometry relative="1" as="geometry"/></mxCell>')
    body = "".join(cells)
    return ('<mxfile host="app.diagrams.net" type="device">'
            '<diagram id="pedigree-conceptual-model-v1" name="Pedigree conceptual model v1">'
            f'<mxGraphModel dx="1000" dy="600" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
            f'fold="1" page="1" pageScale="1" pageWidth="{WIDTH}" pageHeight="{HEIGHT}" math="0" shadow="0">'
            f"<root>{body}</root></mxGraphModel></diagram></mxfile>\n")


def main():
    SVG_PATH.write_text(make_svg(), encoding="utf-8")
    DRAWIO_PATH.write_text(make_drawio(), encoding="utf-8")
    print(f"wrote {SVG_PATH.relative_to(ROOT)}")
    print(f"wrote {DRAWIO_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
