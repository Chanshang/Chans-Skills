"""只读核验中文论文简报的本地文件、PDF 页码和英文引文。"""
import argparse
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from urllib.parse import unquote, urlsplit


LINK = re.compile(r"!?\[[^\]\n]*\]\((<[^>]+>|[^()\n]+)\)")
QUOTE = re.compile(r"(?m)(?:^>[^\n]*(?:\n|$))+")
PAGE = re.compile(r"#page=(\d+)\b")


def run_text(*command: str) -> str:
    result = subprocess.run(command, capture_output=True)
    if result.returncode:
        raise ValueError(result.stderr.decode("utf-8", errors="replace").strip())
    return result.stdout.decode("utf-8", errors="replace")


def normalize(text: str) -> str:
    # 保留实际的连字符，只合并 PDF 排版造成的行尾断词。
    text = unicodedata.normalize("NFKC", text).replace("\u00ad", "")
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)
    return re.sub(r"\s+", " ", text).strip()


def check_brief(note: Path) -> None:
    note = note.resolve(strict=True)
    pdf = note.with_suffix(".pdf")
    content = note.read_text(encoding="utf-8-sig")
    if "\ufffd" in content:
        raise ValueError("发现乱码替代字符")
    info = run_text("pdfinfo", str(pdf))
    count = re.search(r"(?m)^Pages:\s*(\d+)", info)
    if not count or int(count[1]) < 1:
        raise ValueError(f"无法读取 PDF 页数 {pdf}")
    pages = int(count[1])
    images = 0
    for match in LINK.finditer(content):
        url = urlsplit(match[1].strip("<>"))
        if url.scheme or url.netloc or not url.path:
            continue
        target = (note.parent / unquote(url.path)).resolve()
        if not target.exists():
            raise ValueError(f"缺失本地链接 {target}")
        if target == pdf and url.fragment.startswith("page="):
            page = int(url.fragment.split("=", 1)[1])
            if not 1 <= page <= pages:
                raise ValueError(f"PDF 页码越界 {page}")
        if match[0].startswith("!"):
            if not target.is_file() or not target.stat().st_size:
                raise ValueError(f"无效图片 {target}")
            images += 1

    verified = 0
    for block in QUOTE.findall(content):
        first_line = block.splitlines()[0].lstrip("> ").strip()
        page = PAGE.search(block)
        if not page or not re.match(r"[A-Za-z]", first_line):
            continue
        number = page[1]
        if not 1 <= int(number) <= pages:
            raise ValueError(f"引文页码越界 {number}")
        raw = run_text("pdftotext", "-enc", "UTF-8", "-raw",
                       "-f", number, "-l", number, str(pdf), "-")
        # PDF 换行处的连字符也可能属于原词，故同时保留两种检索形式。
        joined = re.sub(r"-\s*\n\s*", "-", raw)
        quote = normalize(first_line)
        if quote not in normalize(raw) and quote not in normalize(joined):
            raise ValueError(f"第 {number} 页未匹配英文原句，请看原页核对。{quote}")
        verified += 1
    print(f"{note.name} | PDF {pages} 页 | 本地插图 {images} 张 | 已核对英文引文 {verified} 条")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes", type=Path, nargs="+")
    failures = 0
    for note in parser.parse_args().notes:
        try:
            check_brief(note)
        except (OSError, ValueError) as error:
            print(f"{note} | {error}", file=sys.stderr)
            failures += 1
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
