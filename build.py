"""Reproduce the local BWV 847.2 facsimile edition from the two input sources."""
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree as ET

import pymupdf
import verovio
from camat.pdf_facsimile import (
    apply_page_layout, build_measure_alignment, check_page_layout,
    draw_alignment_overlays, integrate_pdf_facsimile, number_single_mdiv,
    parse_page_layout, write_page_breaks,
)
from camat.mei_version import rewrite_mei_version
from camat.web_edition import build_site
from lxml import etree

ROOT = Path(__file__).resolve().parent
INPUTS = ROOT / "inputs"
EDITION = ROOT / "edition"
PAGES = EDITION / "pages"
NS = "http://www.music-encoding.org/ns/mei"
LAYOUT = """1 | 8 | 1-3, 4-6, 7-9, 10-12, 13-15
2 | 9 | 16-18, 19-21, 22-24, 25-27, 28-31"""
# Barline x coordinates read from the rendered scan in inter-staff gaps.
# Vertical bounds enclose the notation and adjacent ledger lines.
SYSTEMS = [
    [(124, 224, [71, 276, 430, 619]), (263, 362, [44, 243, 429, 618]),
     (403, 503, [43, 238, 401, 618]), (546, 652, [42, 283, 455, 619]),
     (675, 789, [41, 259, 451, 621])],
    [(75, 193, [46, 242, 426, 615]), (231, 353, [47, 281, 451, 615]),
     (387, 489, [46, 257, 431, 616]), (530, 638, [46, 261, 465, 617]),
     (684, 800, [44, 227, 383, 520, 616])],
]
SOURCES = {
    "Humdrum/Kern, David Huron, mit Bearbeitungen von Craig Stuart Sapp; elektronische Ableitungsrechte vorbehalten":
        "https://raw.githubusercontent.com/humdrum-tools/bach-wtc-fugues/master/kern/wtc1f02.krn",
    "Bach-Gesellschaft Ausgabe, Band 14, hrsg. Franz Kroll, Leipzig, Breitkopf und Härtel 1866, S. 8–9, IMSLP 02207 (Public Domain laut IMSLP)":
        "https://imslp.org/wiki/Special:ImagefromIndex/02207",
    "Bach digital, Werkdatensatz BWV 847.2":
        "https://www.bach-digital.de/receive/BachDigitalWork_work_00000988",
    "CAMAT-Seminar, Lecture 3 (Methodik)":
        "https://egorpol.github.io/camat_lectures/",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def convert():
    toolkit = verovio.toolkit()
    score = INPUTS / "wtc1f02.krn"
    if not toolkit.loadFile(str(score)):
        raise ValueError(f"Verovio konnte {score} nicht laden")
    raw = toolkit.getMEI()
    candidate = rewrite_mei_version(raw)
    if candidate.text is None or candidate.unrewritable or candidate.remaining_errors:
        raise ValueError(candidate.to_dict())
    root = etree.fromstring(candidate.text.encode())
    metadata = root.find(f".//{{{NS}}}sourceDesc")
    for title, url in SOURCES.items():
        source = etree.SubElement(metadata, f"{{{NS}}}source")
        bibl = etree.SubElement(source, f"{{{NS}}}bibl")
        etree.SubElement(bibl, f"{{{NS}}}ref", target=url).text = title
    output = INPUTS / "bwv847-fugue.mei"
    output.write_bytes(etree.tostring(root, encoding="UTF-8", xml_declaration=True, pretty_print=True))
    return output


def prepare_pages():
    PAGES.mkdir(parents=True, exist_ok=True)
    excerpt = ROOT / "sources/bwv847-fugue.pdf"
    volume_path = ROOT / "sources/imslp-02207-bga.pdf"
    settings_path = INPUTS / "settings.json"
    if volume_path.is_file():
        with pymupdf.open(volume_path) as volume, pymupdf.open() as pdf:
            pdf.insert_pdf(volume, from_page=2, to_page=3)
            pdf.save(excerpt, no_new_id=True)
        volume_sha256 = digest(volume_path)
    else:
        settings = json.loads(settings_path.read_text())
        if digest(excerpt) != settings["excerpt_sha256"]:
            raise ValueError(f"Unerwartete Prüfsumme für {excerpt}")
        volume_sha256 = settings["volume_sha256"]
    with pymupdf.open(excerpt) as pdf:
        pages = []
        for i, page in enumerate(pdf, 1):
            image = PAGES / f"page-{i:04d}.png"
            pixmap = page.get_pixmap(matrix=pymupdf.Matrix(.95, .95))
            pixmap.save(image)
            pid = f"bwv847-fugue-p{i:04d}"
            pages.append(dict(page_id=pid, pdf_page_number=i, image=image.name,
                              width=pixmap.width, height=pixmap.height, sha256=digest(image)))
            boxes = [dict(ulx=a, uly=top, lrx=b, lry=bottom)
                     for top, bottom, edges in SYSTEMS[i-1]
                     for a, b in zip(edges, edges[1:])]
            write_json(INPUTS / f"boxes/{pid}.json", {"measures": boxes})
            write_json(PAGES / f"boxes/{pid}.json", {"measures": boxes})
    manifest = PAGES / "pages.json"
    write_json(manifest, dict(schema_version=1, source_id=excerpt.stem,
                              pdf="../../sources/bwv847-fugue.pdf", pdf_sha256=digest(excerpt),
                              page_count=2, dpi=68.4, renderer=f"PyMuPDF {pymupdf.VersionBind}",
                              coordinate_system="image pixels; origin top-left; x right, y down", pages=pages))
    write_json(INPUTS / "sources.json", SOURCES)
    write_json(INPUTS / "settings.json", {
        "mei": "bwv847-fugue.mei", "layout": LAYOUT.splitlines(),
        "volume_pdf_pages": [3, 4], "printed_pages": [8, 9], "render_scale": .95,
        "kern_sha256": digest(INPUTS / "wtc1f02.krn"),
        "volume_sha256": volume_sha256, "excerpt_sha256": digest(excerpt),
    })
    return manifest


def add_editorial_notes(work):
    """Anchor the documented print/encoding differences in the viewer."""
    ns = f"{{{NS}}}"
    xml_id = "{http://www.w3.org/XML/1998/namespace}id"
    document = etree.parse(str(work))
    measures = {measure.get("n"): measure for measure in document.iter(ns + "measure")}
    notes = [
        ("takt-und-tempo", "Taktzeichen und Tempo", ("1",),
         "Der Druck zeigt das C-Taktzeichen und am Anfang keine Tempoangabe. "
         "Der digitale Satz zeigt 4/4 und enthält die MIDI-Tempoangabe 72 aus dem Kern-Datensatz."),
        ("stimmverteilung", "Stimmverteilung im Druck", ("13", "14"),
         "Der Druck notiert hier beide Unterstimmen im Basssystem. Die digitale Fassung "
         "verteilt die drei Stimmen auf drei Systeme. Vergleiche die Achtel der beiden Unterstimmen."),
    ]
    for note_id, label, labels, text in notes:
        bars = [measures[number] for number in labels]
        annotation = etree.SubElement(
            bars[0], ns + "annot", label=label,
            plist=" ".join("#" + bar.get(xml_id) for bar in bars),
        )
        annotation.set(xml_id, note_id)
        etree.SubElement(annotation, ns + "p").text = text
    document.write(str(work), encoding="UTF-8", xml_declaration=True)



def link(source, manifest):
    work = EDITION / "mei/work.mei"
    work.parent.mkdir(parents=True, exist_ok=True)
    work.write_text(number_single_mdiv(source.read_text()))
    layout = parse_page_layout(LAYOUT, page_count=2)
    check_page_layout(layout, work)
    apply_page_layout(manifest, layout)
    alignment = build_measure_alignment(manifest, output=EDITION / "alignment.json")
    draw_alignment_overlays(alignment, EDITION / "overlays")
    report = integrate_pdf_facsimile(work, manifest, alignment, work)
    breaks = write_page_breaks(work, manifest, work)
    measures = ET.parse(work).findall(f".//{{{NS}}}measure")
    assert [int(measure.attrib["n"]) for measure in measures] == list(range(1, 32))
    assert len({measure.attrib["facs"] for measure in measures}) == 31
    add_editorial_notes(work)
    print(report, breaks)


if __name__ == "__main__":
    link(convert(), prepare_pages())
    print(build_site(EDITION / "site.json", ROOT / "_site"))
