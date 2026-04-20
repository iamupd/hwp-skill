"""HWPX ZIP/XML I/O utilities.

HWPX = ZIP + OWPML XML. Two rules the Hangul viewer is strict about:
  1. `mimetype` entry must be STORED (no compression) and the first entry.
  2. Every XML part must declare the full hwpml namespace set or the viewer
     silently renders a blank page.
"""

from __future__ import annotations

import os
import zipfile
from pathlib import Path

from lxml import etree

MIMETYPE = b"application/hwp+zip"

# KS X 6101 / OWPML namespace set. Keep prefix -> URI mapping in a single place.
NS: dict[str, str] = {
    "ha":           "http://www.hancom.co.kr/hwpml/2011/app",
    "hp":           "http://www.hancom.co.kr/hwpml/2011/paragraph",
    "hp10":         "http://www.hancom.co.kr/hwpml/2016/paragraph",
    "hs":           "http://www.hancom.co.kr/hwpml/2011/section",
    "hc":           "http://www.hancom.co.kr/hwpml/2011/core",
    "hh":           "http://www.hancom.co.kr/hwpml/2011/head",
    "hhs":          "http://www.hancom.co.kr/hwpml/2011/history",
    "hm":           "http://www.hancom.co.kr/hwpml/2011/master-page",
    "hpf":          "http://www.hancom.co.kr/schema/2011/hpf",
    "dc":           "http://purl.org/dc/elements/1.1/",
    "opf":          "http://www.idpf.org/2007/opf/",
    "ooxmlchart":   "http://www.hancom.co.kr/hwpml/2016/ooxmlchart",
    "hwpunitchar":  "http://www.hancom.co.kr/hwpml/2016/HwpUnitChar",
    "epub":         "http://www.idpf.org/2007/ops",
    "config":       "urn:oasis:names:tc:opendocument:xmlns:config:1.0",
    "ocf":          "urn:oasis:names:tc:opendocument:xmlns:container",
    "odf":          "urn:oasis:names:tc:opendocument:xmlns:manifest:1.0",
    "hv":           "http://www.hancom.co.kr/hwpml/2011/version",
    "rdf":          "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "pkg":          "http://www.hancom.co.kr/hwpml/2016/meta/pkg#",
}

XML_DECL = b'<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>'


def read_hwpx(path: str | Path) -> dict[str, bytes]:
    """Return every entry in the HWPX archive as {path: bytes}."""
    out: dict[str, bytes] = {}
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            out[name] = z.read(name)
    return out


def write_hwpx(path: str | Path, files: dict[str, bytes]) -> None:
    """Write HWPX archive. `mimetype` is forced STORED and first."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    mimetype = files.get("mimetype", MIMETYPE)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        mi = zipfile.ZipInfo("mimetype")
        mi.compress_type = zipfile.ZIP_STORED
        z.writestr(mi, mimetype)
        for name, data in files.items():
            if name == "mimetype":
                continue
            z.writestr(name, data)


def parse_xml(xml_bytes: bytes) -> etree._Element:
    parser = etree.XMLParser(remove_blank_text=False, huge_tree=True)
    return etree.fromstring(xml_bytes, parser)


def serialize_xml(root: etree._Element) -> bytes:
    body = etree.tostring(root, xml_declaration=False, encoding="UTF-8")
    return XML_DECL + body


def xpath(root: etree._Element, expr: str) -> list:
    """XPath helper bound to the standard HWPX namespace map."""
    return root.xpath(expr, namespaces=NS)


def fix_namespaces(xml_bytes: bytes, required: list[str] | None = None) -> bytes:
    """Ensure the root element declares every namespace the Hangul viewer expects.

    If a prefix from `required` is missing, re-serialize with it added.
    Default required set covers the three parts (head/section/content.hpf).
    """
    if required is None:
        required = [
            "ha", "hp", "hp10", "hs", "hc", "hh", "hhs", "hm", "hpf",
            "dc", "opf", "ooxmlchart", "hwpunitchar", "epub", "config",
        ]
    root = parse_xml(xml_bytes)
    nsmap = dict(root.nsmap or {})
    missing = [p for p in required if p not in nsmap]
    if not missing:
        return xml_bytes
    nsmap.update({p: NS[p] for p in missing})
    new_root = etree.Element(root.tag, nsmap=nsmap)
    new_root.attrib.update(root.attrib)
    for child in root:
        new_root.append(child)
    new_root.text = root.text
    return serialize_xml(new_root)
