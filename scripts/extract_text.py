#!/usr/bin/env python3
"""把简历/沟通记录文件转成纯文本，供 HR 沟通纪要生成使用。

支持：.pdf .docx .txt .md .html/.htm .srt .vtt .json(聊天导出)
用法：python3 extract_text.py <file1> [file2 ...]
无第三方依赖也能运行（PDF 优先用 pdftotext / pypdf / pdfplumber 中可用者）。
"""
import html
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


def read_text_file(p: Path) -> str:
    for enc in ("utf-8-sig", "gb18030", "utf-16"):
        try:
            return p.read_text(encoding=enc)
        except (UnicodeDecodeError, UnicodeError):
            continue
    return p.read_text(encoding="utf-8", errors="ignore")


def extract_pdf(p: Path) -> str:
    if shutil.which("pdftotext"):
        r = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout
    try:
        import pdfplumber  # type: ignore
        with pdfplumber.open(str(p)) as pdf:
            return "\n".join((pg.extract_text() or "") for pg in pdf.pages)
    except ImportError:
        pass
    try:
        from pypdf import PdfReader  # type: ignore
        return "\n".join((pg.extract_text() or "") for pg in PdfReader(str(p)).pages)
    except ImportError:
        pass
    return "[无法解析PDF：请安装 poppler-utils(pdftotext) 或 pypdf；若为扫描件请直接以图片方式阅读]"


def extract_docx(p: Path) -> str:
    with zipfile.ZipFile(p) as z:
        xml = z.read("word/document.xml").decode("utf-8", errors="ignore")
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"<w:tab/>", "\t", xml)
    xml = re.sub(r"<w:br/>", "\n", xml)
    text = re.sub(r"<[^>]+>", "", xml)
    return html.unescape(text)


def extract_subtitle(p: Path) -> str:
    """去掉 SRT/VTT 的序号与时间轴，保留说话内容。"""
    lines = []
    for line in read_text_file(p).splitlines():
        s = line.strip()
        if not s or s == "WEBVTT" or s.isdigit() or "-->" in s:
            continue
        lines.append(s)
    return "\n".join(lines)


def extract_html(p: Path) -> str:
    t = read_text_file(p)
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", t)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</tr>", "\n", t)
    return html.unescape(re.sub(r"<[^>]+>", "", t))


def extract_json(p: Path) -> str:
    try:
        data = json.loads(read_text_file(p))
    except json.JSONDecodeError:
        return read_text_file(p)
    return json.dumps(data, ensure_ascii=False, indent=1)


HANDLERS = {
    ".pdf": extract_pdf,
    ".docx": extract_docx,
    ".srt": extract_subtitle,
    ".vtt": extract_subtitle,
    ".html": extract_html,
    ".htm": extract_html,
    ".json": extract_json,
}
AUDIO = {".mp3", ".m4a", ".wav", ".aac", ".amr", ".flac", ".ogg", ".mp4"}
IMAGE = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def extract(p: Path) -> str:
    ext = p.suffix.lower()
    if ext in AUDIO:
        if shutil.which("whisper"):
            return f"[音频文件：可运行 `whisper \"{p}\" --language zh --output_format txt` 转写]"
        return "[音频文件：当前环境无转写工具，请提供录音转写文字稿（飞书妙记/腾讯会议/通义听悟导出）]"
    if ext in IMAGE:
        return "[图片文件：请直接用视觉能力读取该图片内容]"
    if ext == ".doc":
        return "[旧版 .doc 格式：请另存为 .docx 或 PDF 后重试]"
    return HANDLERS.get(ext, read_text_file)(p)


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    for arg in sys.argv[1:]:
        p = Path(arg)
        print(f"\n===== FILE: {p.name} =====")
        if not p.exists():
            print("[文件不存在]")
            continue
        text = re.sub(r"\n{3,}", "\n\n", extract(p)).strip()
        print(text)


if __name__ == "__main__":
    main()
