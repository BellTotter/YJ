from pathlib import Path
from zipfile import ZipFile
import re
import xml.etree.ElementTree as ET


NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def col_to_index(col_ref: str) -> int:
    index = 0
    for char in re.sub(r"\d+", "", col_ref):
        index = index * 26 + (ord(char.upper()) - 64)
    return index - 1


def load_shared_strings(book: ZipFile) -> list[str]:
    try:
        root = ET.fromstring(book.read("xl/sharedStrings.xml"))
    except KeyError:
        return []

    values = []
    for item in root.findall("x:si", NS):
        text = "".join(node.text or "" for node in item.findall(".//x:t", NS))
        values.append(text)
    return values


def load_sheet_names(book: ZipFile) -> list[tuple[str, str]]:
    workbook = ET.fromstring(book.read("xl/workbook.xml"))
    rels = ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))
    rel_map = {
        rel.attrib["Id"]: rel.attrib["Target"]
        for rel in rels.findall("{http://schemas.openxmlformats.org/package/2006/relationships}Relationship")
    }
    sheets = []
    for sheet in workbook.findall("x:sheets/x:sheet", NS):
        rel_id = sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
        sheets.append((sheet.attrib["name"], "xl/" + rel_map[rel_id]))
    return sheets


def cell_text(cell: ET.Element, shared_strings: list[str]) -> str:
    cell_type = cell.attrib.get("t")
    value_node = cell.find("x:v", NS)
    if cell_type == "inlineStr":
        return "".join(node.text or "" for node in cell.findall(".//x:t", NS))
    if value_node is None:
        return ""
    raw = value_node.text or ""
    if cell_type == "s":
        return shared_strings[int(raw)]
    return raw


def read_sheet(book: ZipFile, target: str, shared_strings: list[str]) -> list[list[str]]:
    root = ET.fromstring(book.read(target))
    rows = []
    for row in root.findall("x:sheetData/x:row", NS):
        row_values: list[str] = []
        current_index = 0
        for cell in row.findall("x:c", NS):
            cell_index = col_to_index(cell.attrib.get("r", "A1"))
            while current_index < cell_index:
                row_values.append("")
                current_index += 1
            row_values.append(cell_text(cell, shared_strings).strip())
            current_index += 1
        rows.append(row_values)
    return rows


def main() -> None:
    source = Path("/mnt/d/YJ/南京乡村旅游点.xlsx")
    output = Path("/mnt/d/YJ/.codex_extract/南京乡村旅游点.txt")

    with ZipFile(source) as book:
        shared_strings = load_shared_strings(book)
        sheets = load_sheet_names(book)

        lines: list[str] = []
        for sheet_name, target in sheets:
            lines.append(f"## 工作表：{sheet_name}")
            for row in read_sheet(book, target, shared_strings):
                if any(value for value in row):
                    lines.append("\t".join(row).rstrip())
            lines.append("")

    output.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
