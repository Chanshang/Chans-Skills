"""Measure package size and convert explicitly selected PPTX photos to JPEG."""

import argparse
import posixpath
import subprocess
from pathlib import Path, PurePosixPath
from urllib.parse import unquote
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


TYPES = "{http://schemas.openxmlformats.org/package/2006/content-types}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
CT_PART = "[Content_Types].xml"
PRESENTATION = "ppt/presentation.xml"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def parse(data):
    return etree.fromstring(data, parser=etree.XMLParser(resolve_entities=False))


def xml_bytes(root):
    return etree.tostring(root, encoding="UTF-8", xml_declaration=True, standalone=True)


def rels_path(part):
    path = PurePosixPath(part)
    return str(path.parent / "_rels" / (path.name + ".rels"))


def resolve_target(rels, relation):
    target = unquote(relation.get("Target", ""))
    if not target or relation.get("TargetMode") == "External":
        return None
    if target.startswith("/"):
        return posixpath.normpath(target).lstrip("/")
    owner_folder = PurePosixPath(rels).parent.parent
    return posixpath.normpath(str(owner_folder / target))


def inspect_pptx(path):
    with ZipFile(path) as archive:
        sizes = {part.filename: part.compress_size for part in archive.infolist()}
        relations = rels_path(PRESENTATION)
        slide_targets = {
            relation.get("Id"): resolve_target(relations, relation)
            for relation in parse(archive.read(relations))
            if relation.get("Type", "").endswith("/slide")
        }
        presentation = parse(archive.read(PRESENTATION))
        slides = [slide_targets[slide.get(R + "id")] for slide in presentation.iter(P + "sldId")]
        hidden = [
            part for part in slides
            if parse(archive.read(part)).get("show") in {"0", "false"}
        ]
    total = path.stat().st_size
    media = sum(size for part, size in sizes.items() if part.startswith("ppt/media/"))
    hidden_bytes = sum(sizes[part] + sizes.get(rels_path(part), 0) for part in hidden)
    print(f"Total: {total / 2**20:.2f} MiB. Slides: {len(slides)}, hidden: {len(hidden)}.")
    print(f"Media: {media / 2**20:.2f} MiB ({100 * media / total:.1f}%).")
    print(f"Hidden slide XML and relationships: {hidden_bytes / 2**20:.2f} MiB.")


def png_to_jpeg(data, part):
    if (
        len(data) < 33 or data[:8] != PNG_SIGNATURE
        or data[8:16] != b"\x00\x00\x00\rIHDR" or data[24:26] != b"\x08\x02"
    ):
        raise ValueError(f"Expected an 8-bit RGB PNG: {part}")
    offset = 8
    while offset + 12 <= len(data):
        length = int.from_bytes(data[offset:offset + 4], "big")
        chunk = data[offset + 4:offset + 8]
        if chunk in {b"tRNS", b"acTL"}:
            raise ValueError(f"Select a PNG without transparency or animation: {part}")
        if chunk == b"IEND":
            break
        offset += length + 12
    else:
        raise ValueError(f"Missing PNG end chunk: {part}")
    result = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-threads", "1", "-i", "pipe:0", "-frames:v", "1",
            "-c:v", "mjpeg", "-pix_fmt", "yuvj444p", "-q:v", "2",
            "-threads", "1", "-f", "image2pipe", "pipe:1",
        ],
        input=data, capture_output=True, check=False,
    )
    if result.returncode or not result.stdout.startswith(b"\xff\xd8"):
        raise ValueError(f"FFmpeg failed on {part}: {result.stderr.decode(errors='replace')}")
    return result.stdout


def update_relationships(archive, renamed):
    edits = {}
    referenced = set()
    for part in archive.namelist():
        if not part.endswith(".rels"):
            continue
        root = parse(archive.read(part))
        changed = False
        for relation in root:
            target = resolve_target(part, relation)
            if target in renamed:
                raw_target = relation.get("Target")
                if not raw_target.endswith(".png"):
                    raise ValueError(f"Unsupported target spelling: {raw_target}")
                relation.set("Target", raw_target.removesuffix(".png") + ".jpeg")
                referenced.add(target)
                changed = True
        if changed:
            edits[part] = xml_bytes(root)
    if referenced != renamed.keys():
        raise ValueError(f"Unreferenced media entries: {sorted(renamed.keys() - referenced)}")
    return edits


def update_types(archive, renamed):
    root = parse(archive.read(CT_PART))
    jpeg_default = root.find(f"{TYPES}Default[@Extension='jpeg']")
    if jpeg_default is None:
        root.insert(0, etree.Element(
            TYPES + "Default", Extension="jpeg", ContentType="image/jpeg",
        ))
    elif jpeg_default.get("ContentType") != "image/jpeg":
        raise ValueError("Existing .jpeg content type conflicts with image/jpeg")
    for entry in root.findall(TYPES + "Override"):
        old = unquote(entry.get("PartName", "")).lstrip("/")
        if old in renamed:
            entry.set("PartName", entry.get("PartName").removesuffix(".png") + ".jpeg")
            entry.set("ContentType", "image/jpeg")
    return xml_bytes(root)


def compress_pptx(source, output, parts):
    if output.exists():
        raise FileExistsError(output)
    if not parts or any(
        not part.startswith("ppt/media/") or not part.endswith(".png") for part in parts
    ):
        raise ValueError("Supply package paths such as ppt/media/image42.png")
    with ZipFile(source) as archive:
        names = set(archive.namelist())
        if parts - names:
            raise ValueError(f"Missing media entries: {sorted(parts - names)}")
        renamed = {old: old.removesuffix(".png") + ".jpeg" for old in sorted(parts)}
        if names.intersection(renamed.values()):
            raise ValueError("A destination JPEG already exists in the package")
        edits = update_relationships(archive, renamed)
        edits[CT_PART] = update_types(archive, renamed)
        with output.open("xb") as destination:
            try:
                with ZipFile(destination, "w", ZIP_DEFLATED, compresslevel=6) as result:
                    for part in archive.namelist():
                        data = edits[part] if part in edits else archive.read(part)
                        if part in renamed:
                            data = png_to_jpeg(data, part)
                        result.writestr(renamed.get(part, part), data)
            except BaseException:
                destination.close()
                output.unlink()
                raise
    print(f"Re-encoded {len(parts)} selected images.")
    inspect_pptx(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inspect").add_argument("source", type=Path)
    compress = commands.add_parser("compress")
    compress.add_argument("source", type=Path)
    compress.add_argument("output", type=Path)
    compress.add_argument("--parts-file", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "inspect":
            inspect_pptx(args.source)
        else:
            parts = {line.strip() for line in args.parts_file.read_text(encoding="utf-8").splitlines()}
            compress_pptx(args.source, args.output, parts - {""})
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
