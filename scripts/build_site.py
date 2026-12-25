"""Sinh trang học tĩnh từ ghi chú markdown của repo qa-learning-notes.

Chỉ dùng thư viện chuẩn Python 3.12. Chạy từ gốc repo:

    python scripts/build_site.py                 # ghi site/index.html, site/vendor/, ảnh và file đính kèm
    python scripts/build_site.py --selftest      # đo tương phản màu, chạy kiểm markdown nhỏ

Thư mục chủ đề được tìm tự động: mọi thư mục ở gốc repo có file .md (trừ scripts, site, assets và thư mục ẩn).
Thứ tự theo danh sách "Thư mục" trong README gốc; nhãn tiếng Việt lấy từ TOPIC_LABELS, thiếu thì dùng tên thư mục.

Quy ước siêu dữ liệu (đọc từ khối gạch đầu dòng ngay dưới tiêu đề bài):
    - **Cấp độ** hoặc **Độ khó**: cơ bản | trung bình | nâng cao
    - **Loại**: khái niệm | kata | câu hỏi tự kiểm
    - **Thời gian đọc**, **Thời gian làm** hoặc **Thời gian gợi ý**: hiện thành nhãn thời gian
Thiếu thì suy ra: tên file kata-* luôn là kata; loại "Câu hỏi tự kiểm" chỉ gắn cho bài có mục "## Câu hỏi tự kiểm"
và cho các bộ câu hỏi trong review-questions/.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import re
import shutil
import sys
import tempfile
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import quote, unquote, urlparse

HERE = Path(__file__).resolve().parent
DEFAULT_NOTES = HERE.parent
MERMAID_VERSION = "11.16.0"
MERMAID_SHA256 = "74d7c46dabca328c2294733910a8aa1ed0c37451776e8d5295da38a2b758fb9b"
VENDOR_SRC = HERE / "vendor"

REPO_URL = "https://github.com/MyHanhYuuki/qa-learning-notes"
SKIP_DIRS = {"scripts", "site", "assets", "node_modules"}
QUESTION_BANKS = "review-questions"
# nhãn hiển thị cho chip lọc; thư mục mới chưa có trong bảng thì hiện tên thư mục
TOPIC_LABELS = {
    "qa-fundamentals": "Nền tảng QA",
    "modern-testing-practices": "Tra cứu nhanh: thực hành hiện đại",
    "test-design-techniques": "Kỹ thuật thiết kế test",
    "test-design-katas": "Bài luyện thiết kế test",
    "agile-testing": "Kiểm thử trong Agile",
    "test-automation": "Tự động hóa kiểm thử",
    "test-management": "Quản lý kiểm thử",
    "quality-leadership": "Dẫn dắt chất lượng",
    "sql-for-testers": "SQL cho tester",
    "non-functional-testing": "Kiểm thử phi chức năng",
    "test-data-and-ci-cd": "Dữ liệu test và CI/CD",
    "exploratory-testing": "Kiểm thử thăm dò",
    "api-testing": "Kiểm thử API",
    "review-questions": "Ôn tập",
}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
TIME_KEYS = (("thoi gian doc", "đọc"), ("thoi gian lam", "làm"), ("thoi gian goi y", "làm"))
LEVELS = {"co-ban": "Cơ bản", "trung-binh": "Trung bình", "nang-cao": "Nâng cao"}
TYPES = {"tong-quan": "Tổng quan", "khai-niem": "Khái niệm", "kata": "Kata", "tu-kiem": "Câu hỏi tự kiểm",
         "tra-cuu": "Tra cứu nhanh"}
CAREER = {"junior": "co-ban", "mid": "trung-binh", "senior": "nang-cao"}
# thư mục là danh mục tra cứu (mỗi mục 10–15 dòng), không phải bài học: xếp cuối, gập mặc định, cấp kỳ vọng ghi riêng
REFERENCE_TOPICS = {"modern-testing-practices"}
PATH_FILE = HERE / "lo-trinh.json"
# dòng siêu dữ liệu đã hiện thành nhãn trên đầu bài: không lặp lại trong thân bài
BADGE_META = {"cap do", "do kho", "loai", "thoi gian doc", "thoi gian lam", "thoi gian goi y"}


# ---------------------------------------------------------------- tiện ích
def esc(s: str) -> str:
    return html.escape(s, quote=True)


def fold(s: str) -> str:
    """Bỏ dấu tiếng Việt, chữ thường: dùng cho slug và so khớp."""
    s = s.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", fold(s)).strip("-") or "muc"


def sha(s: str) -> str:
    return "sha256-" + base64.b64encode(hashlib.sha256(s.encode("utf-8")).digest()).decode()


# ---------------------------------------------------------------- markdown (tập con đủ cho repo)
class Ctx:
    """Ngữ cảnh render một file: đổi link .md nội bộ thành #id của bài."""

    def __init__(self, src: str, link_map: dict[str, str], anchor_map: dict[tuple[str, str], str], prefix: str,
                 root: Path | None = None, files: set[str] | None = None, missing: list[str] | None = None):
        self.src = src            # đường dẫn tương đối trong repo, vd test-design-katas/kata-01.md
        self.link_map = link_map  # path -> lesson id ("" = trang chủ)
        self.anchor_map = anchor_map  # (path, slug) -> element id
        self.prefix = prefix      # tiền tố id heading
        self.root = root          # gốc repo: để biết ảnh và file đính kèm có thật không
        self.files = files if files is not None else set()        # file cần chép sang site/ (ảnh, .sql…)
        self.missing = missing if missing is not None else []     # ảnh trỏ tới file không có
        self.headings: list[tuple[int, str, str]] = []
        self.used: set[str] = set()
        self.bilingual = False    # mục ISTQB: dòng EN kết thúc bằng <br> + dòng VI in nghiêng thành cặp song ngữ
        self.ext_ok = None        # mục ISTQB: hàm lọc link ngoài (chỉ giữ link istqb.org); None = giữ mọi link

    def resolve(self, path: str) -> str:
        """Đường dẫn tương đối trong file -> đường dẫn tính từ gốc repo (không đi ra ngoài repo)."""
        parts: list[str] = []
        for p in (Path(self.src).parent / unquote(path)).as_posix().split("/"):
            if p == "..":
                parts and parts.pop()
            elif p not in ("", "."):
                parts.append(p)
        return "/".join(parts)

    def asset(self, path: str) -> str:
        """Trả đường dẫn dùng trong site/ nếu file có thật trong repo, ngược lại chuỗi rỗng."""
        target = self.resolve(path)
        if self.root is not None and target and (self.root / target).is_file():
            self.files.add(target)
            return quote(target)
        return ""

    def heading_id(self, text: str) -> str:
        base = f"{self.prefix}--{slug(text)}"
        hid, n = base, 2
        while hid in self.used:
            hid, n = f"{base}-{n}", n + 1
        self.used.add(hid)
        return hid

    def href(self, url: str) -> tuple[str, bool]:
        """Trả (href, là link ngoài)."""
        if re.match(r"^(https?:|mailto:)", url):
            return url, True
        path, _, anchor = url.partition("#")
        if not path:
            target = self.src
        else:
            target = self.resolve(path)
            if not target.endswith(".md"):
                local = self.asset(path)
                if local:  # file đính kèm (vd schema-mau.sql): chép sang site/ và trỏ thẳng tới
                    return local, False
                target = (target.rstrip("/") + "/README.md").lstrip("/")
        if anchor:
            hid = self.anchor_map.get((target, slug(unquote(anchor))))
            if hid:
                return "#" + hid, False
        lid = self.link_map.get(target)
        if lid is not None:
            return "#" + lid, False
        return "", False  # link nội bộ chưa có đích (bài chưa viết): hiện chữ thường, không lộ đường dẫn


INLINE_TOKEN = "\u0000{}\u0000"


def inline(text: str, ctx: Ctx, stash: list[str] | None = None) -> str:
    stash = [] if stash is None else stash

    def keep(s: str) -> str:
        stash.append(s)
        return INLINE_TOKEN.format(len(stash) - 1)

    text = re.sub(r"`([^`]+)`", lambda m: keep(f"<code>{esc(m.group(1))}</code>"), text)
    if ctx.bilingual:  # nội dung ISTQB dùng <br> để xuống dòng (ô bảng, cặp song ngữ lẻ)
        text = re.sub(r"<br\s*/?>", lambda m: keep("<br>"), text)
    if "<img" in text:  # bỏ thẻ bọc ảnh kiểu <p align="center"> để chỉ còn ảnh
        text = re.sub(r"</?(?:p|div|center|figure|picture)\b[^>]*>|<br\s*/?>", " ", text)

    def link(m: re.Match) -> str:
        label, url = m.group(1), m.group(2).strip()
        href, ext = ctx.href(url)
        if ext and ctx.ext_ok and not ctx.ext_ok(href):  # link ngoài không được phép: giữ chữ, bỏ link
            return keep(f'<span class="xl">{inline(label, ctx, stash)}</span>')
        if not href:
            return keep(f'<span class="dead" title="Bài này chưa có">{inline(label, ctx, stash)}</span>')
        attrs = ' rel="noopener" target="_blank"' if ext else ""
        return keep(f'<a href="{esc(href)}"{attrs}>{inline(label, ctx, stash)}</a>')

    def image(alt: str, url: str) -> str:
        src = "" if re.match(r"^[a-z]+:", url) else ctx.asset(url)  # CSP chỉ cho ảnh cùng nguồn
        if not src:
            if not re.match(r"^[a-z]+:", url):
                ctx.missing.append(f"{ctx.src}: {url}")
            return keep(f'<span class="meta">[Hình: {esc(alt)}]</span>')
        return keep(f'<img src="{esc(src)}" alt="{esc(alt)}" loading="lazy" decoding="async">')

    text = re.sub(r"!\[([^\]]*)\]\(<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\)", lambda m: image(m.group(1), m.group(2)), text)
    # thẻ <img> viết tay trong markdown: chỉ giữ src và alt, bỏ mọi thuộc tính khác
    text = re.sub(r"<img\s[^>]*?>", lambda m: image(
        html.unescape((re.search(r'alt="([^"]*)"', m.group(0)) or re.match("()", "")).group(1)),
        (re.search(r'src="([^"]+)"', m.group(0)) or re.match("()", "")).group(1) or "about:"), text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)
    text = re.sub(r"(?<![\"'=(])\bhttps?://[^\s<>)]+[^\s<>).,;:*]",
                  lambda m: keep(f'<a href="{esc(m.group(0))}" rel="noopener" target="_blank">{esc(m.group(0))}</a>'
                                 if not ctx.ext_ok or ctx.ext_ok(m.group(0)) else f'<span class="xl">{esc(m.group(0))}</span>'), text)
    text = esc(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    while "\u0000" in text:
        text = re.sub(r"\u0000(\d+)\u0000", lambda m: stash[int(m.group(1))], text)
    return text


LIST_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")


def split_row(line: str) -> list[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells, cur, in_code = [], "", False
    i = 0
    while i < len(line):
        c = line[i]
        if c == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            cur += "|"
            i += 2
            continue
        if c == "`":
            in_code = not in_code
        if c == "|" and not in_code:
            cells.append(cur.strip())
            cur = ""
        else:
            cur += c
        i += 1
    cells.append(cur.strip())
    return cells


def render_blocks(lines: list[str], ctx: Ctx) -> str:
    out: list[str] = []
    i, n = 0, len(lines)
    para: list[str] = []

    def flush() -> None:
        if para:
            bi = iq_bi(para, ctx) if ctx.bilingual else None
            out.append(f'<p class="bi">{bi}</p>' if bi else f"<p>{inline(' '.join(s.strip() for s in para), ctx)}</p>")
            para.clear()

    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            flush(); i += 1; continue
        m = re.match(r"^(`{3,}|~{3,})\s*([\w-]*)", s)
        if m:
            flush()
            fence, lang = m.group(1), m.group(2).lower()
            j = i + 1
            body: list[str] = []
            while j < n and not lines[j].strip().startswith(fence):
                body.append(lines[j]); j += 1
            code = "\n".join(body)
            if lang == "mermaid":
                # chú thích theo mục chứa sơ đồ: thành tên truy cập của SVG và dòng chữ dưới sơ đồ (UX-09)
                near = re.sub(r"[`*]", "", ctx.headings[-1][1]) if ctx.headings else ""
                cap = f"Sơ đồ · {near}" if near else "Sơ đồ"
                out.append(f'<figure class="diagram"><pre class="mermaid" data-src="{esc(code)}">{esc(code)}</pre>'
                           f'<figcaption><span class="cap">{esc(cap)}</span></figcaption></figure>')
            else:
                cls = f' class="lang-{esc(lang)}"' if lang else ""
                out.append(f"<pre><code{cls}>{esc(code)}</code></pre>")
            i = j + 1; continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*$", s)
        if m:
            flush()
            lvl, text = len(m.group(1)), m.group(2)
            hid = ctx.heading_id(text)
            ctx.headings.append((lvl, text, hid))
            out.append(f'<h{lvl} id="{hid}">{inline(text, ctx)}</h{lvl}>')
            i += 1; continue
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", s):
            flush(); out.append("<hr>"); i += 1; continue
        if s.startswith("<details"):
            flush()
            m = re.match(r"^<details[^>]*>\s*(?:<summary>(.*?)</summary>)?(.*)$", s)
            summary = (m.group(1) if m else None) or "Xem"
            depth, j, body = 1, i + 1, []
            rest = (m.group(2) if m else "").strip()
            if rest:
                body.append(rest)
            while j < n:
                t = lines[j].strip()
                if t.startswith("<details"):
                    depth += 1
                if t.startswith("</details>"):
                    depth -= 1
                    if depth == 0:
                        break
                body.append(lines[j]); j += 1
            out.append(f'<details class="ans"><summary>{inline(summary, ctx)}</summary>'
                       f'<div class="ansbody">{render_blocks(body, ctx)}</div></details>')
            i = j + 1; continue
        if s.startswith("|") and i + 1 < n and re.match(r"^\|?\s*:?-{3,}", lines[i + 1].strip()):
            flush()
            head = split_row(s)
            aligns = [("right" if c.strip().endswith(":") and not c.strip().startswith(":") else "")
                      for c in split_row(lines[i + 1])]
            j = i + 2
            rows = []
            while j < n and lines[j].strip().startswith("|"):
                rows.append(split_row(lines[j])); j += 1
            th = "".join(f"<th scope=\"col\">{inline(c, ctx)}</th>" for c in head)
            body = "".join("<tr>" + "".join(
                f'<td{" class=r" if k < len(aligns) and aligns[k] else ""}>{inline(c, ctx)}</td>'
                for k, c in enumerate(r)) + "</tr>" for r in rows)
            # vùng cuộn có tên (UX-05); bảng dài hơn 6 hàng cuộn trong khung riêng để hàng tiêu đề dính (UX-02)
            label = esc(re.sub(r"[`*]", "", " / ".join(head[:2])))
            tall = " tall" if len(rows) > 6 else ""
            out.append(f'<div class="tblwrap{tall}" tabindex="0" role="region" aria-label="Bảng: {label}"><table><thead><tr>{th}</tr>'
                       f'</thead><tbody>{body}</tbody></table></div>')
            i = j; continue
        if s.startswith(">"):
            flush()
            j, body = i, []
            while j < n and lines[j].strip().startswith(">"):
                body.append(re.sub(r"^\s*>\s?", "", lines[j])); j += 1
            out.append(f"<blockquote>{render_blocks(body, ctx)}</blockquote>")
            i = j; continue
        m = LIST_RE.match(line)
        # như CommonMark/GitHub: danh sách gạch đầu dòng, hoặc danh sách số bắt đầu từ 1, được cắt ngang đoạn văn
        # (không cần dòng trống phía trên); số khác 1 ngay sau một dòng chữ vẫn là chữ thường ("năm\n2026. …")
        if m and para and len(m.group(1)) < 4 and m.group(3).strip() and (
                not m.group(2)[0].isdigit() or re.match(r"1[.)]$", m.group(2))):
            flush()
        if m and not para:
            j, html_list = parse_list(lines, i, ctx)
            out.append(html_list)
            i = j; continue
        para.append(line); i += 1
    flush()
    return "\n".join(callouts(out))


# đoạn mở đầu bằng nhãn quy ước trong bài thành khung ghi chú có màu và icon; danh sách ngay sau đoạn kết thúc
# bằng dấu hai chấm thuộc cùng khung
CALLOUTS = (("Tình huống minh họa", "case", "scene", re.compile(r"<p><strong>Tình huống minh họa\.?</strong>\.?\s*")),
            ("Nhận định", "op", "bulb", re.compile(r"<p>Nhận định:\s*")))


def callouts(out: list[str]) -> list[str]:
    res, k = [], 0
    while k < len(out):
        b = out[k]
        for label, cls, icon, pat in CALLOUTS:
            m = pat.match(b)
            if not m:
                continue
            rest = b[m.end():]
            if rest[:1].islower():
                rest = rest[0].upper() + rest[1:]
            body = "<p>" + rest
            if body.endswith(":</p>") and k + 1 < len(out) and out[k + 1].startswith(("<ul", "<ol")):
                k += 1
                body += out[k]
            b = f'<div class="callout co-{cls}"><p class="co-t">{ico(icon)}{label}</p>{body}</div>'
            break
        res.append(b)
        k += 1
    return res


def parse_list(lines: list[str], i: int, ctx: Ctx) -> tuple[int, str]:
    first = LIST_RE.match(lines[i])
    indent = len(first.group(1))
    ordered = first.group(2)[0].isdigit()
    start = int(re.match(r"\d+", first.group(2)).group(0)) if ordered else 1
    items: list[list[str]] = []
    j, n = i, len(lines)
    while j < n:
        line = lines[j]
        m = LIST_RE.match(line)
        if m and len(m.group(1)) == indent and m.group(2)[0].isdigit() == ordered:
            items.append([m.group(3)]); j += 1; continue
        if not line.strip():
            k = j + 1
            while k < n and not lines[k].strip():
                k += 1
            if k < n and (len(lines[k]) - len(lines[k].lstrip())) > indent:
                items[-1].append(""); j += 1; continue
            break
        if (len(line) - len(line.lstrip())) > indent:
            items[-1].append(line[indent + 2:] if line[:indent + 2].strip() == "" else line.strip()); j += 1; continue
        break
    tag = "ol" if ordered else "ul"
    st = f' start="{start}"' if ordered and start != 1 else ""
    lis = []
    for it in items:
        inner = render_blocks(it, ctx)
        if inner.startswith("<p>") and inner.count("<p>") == 1:
            inner = inner.replace("<p>", "", 1).replace("</p>", "", 1)
        lis.append(f"<li>{inner}</li>")
    return j, f"<{tag}{st}>{''.join(lis)}</{tag}>"


# ---------------------------------------------------------------- bài học
@dataclass
class Lesson:
    id: str
    topic: str
    src: str
    title: str
    lines: list[str]
    summary: str = ""
    level: str = ""
    types: list[str] = field(default_factory=list)
    order: int = 0
    group: str = ""
    html: str = ""
    toc: list[tuple[int, str, str]] = field(default_factory=list)
    qa_count: int = 0
    time: str = ""
    expect: str = ""   # cấp kỳ vọng Junior/Mid/Senior của mục tra cứu nhanh, tách khỏi cấp độ bài học
    path: str = ""     # vị trí trong lộ trình học, vd "khối 1b, bài 12/45"


def meta_bullets(lines: list[str]) -> dict[str, str]:
    meta: dict[str, str] = {}
    for line in lines:
        m = re.match(r"^-\s+\*\*(.+?)\*\*:\s*(.*)$", line.strip())
        if m:
            meta[fold(m.group(1))] = m.group(2).strip()
        elif line.startswith("## "):
            break
    return meta


def level_of(value: str) -> str:
    v = slug(value)
    for key in LEVELS:
        if v.startswith(key):
            return key
    for word, key in CAREER.items():
        if v.startswith(word):
            return key
    return ""


def types_of(value: str) -> list[str]:
    v = slug(value)
    found = [k for k in TYPES if k in v or (k == "tu-kiem" and "cau-hoi" in v)]
    return found


def first_para(lines: list[str]) -> str:
    buf: list[str] = []
    for line in lines[1:]:
        s = line.strip()
        if not s:
            if buf:
                break
            continue
        if s.startswith(("#", "-", "|", "```", ">", "<")):
            if buf:
                break
            continue
        buf.append(s)
    text = " ".join(buf)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return re.sub(r"[`*]", "", text)


def make_lesson(topic: str, src: str, lines: list[str], lid: str, kind_hint: str, order: int) -> Lesson:
    title = re.sub(r"^#\s+", "", lines[0]).strip() if lines and lines[0].startswith("#") else Path(src).stem
    title = re.sub(r"^#+\s*", "", title)
    meta = meta_bullets(lines)
    les = Lesson(lid, topic, src, title, lines, order=order)
    les.summary = first_para(lines)
    les.level = level_of(meta.get("cap do", "") or meta.get("do kho", ""))
    if kind_hint == "kata":  # kata giữ loại riêng, không bị gộp vào khái niệm hay tự kiểm vì có mục "Lời giải"
        les.types = ["kata"]
    elif topic == QUESTION_BANKS and kind_hint != "tong-quan":
        les.types = ["tu-kiem"]
    else:
        les.types = [t for t in types_of(meta.get("loai", "")) if t != "kata"] or [kind_hint]
    if re.search(r"^##\s+Câu hỏi tự kiểm", "\n".join(lines), re.M) and "tu-kiem" not in les.types:
        les.types.append("tu-kiem")
    for key, verb in TIME_KEYS:  # bài học ghi "Thời gian đọc", bộ ôn tập ghi "Thời gian làm", kata ghi "Thời gian gợi ý"
        m = re.search(r"(\d+(?:\s*[–-]\s*\d+)?)\s*phút", meta.get(key, ""))
        if m:
            les.time = f"{re.sub(r'\s+', '', m.group(1))} phút {verb}"
            break
    return les


def split_concepts(topic: str, src: str, lines: list[str]) -> list[Lesson]:
    """Tách file tổng quan lớn: mỗi '### N. Tên' thành một bài khái niệm; phần còn lại là bài tổng quan."""
    overview: list[str] = []
    lessons: list[Lesson] = []
    group = ""
    cur: list[str] | None = None
    levels: dict[str, str] = {}
    for line in lines:  # cấp kỳ vọng lấy từ bảng tóm tắt (cột cuối), giữ nguyên chữ "Junior biết, Mid làm"
        m = re.match(r"^\|\s*(\d+)\s*\|.*\|\s*([^|]+?)\s*\|\s*$", line)
        if m:
            levels[m.group(1)] = m.group(2)

    def close() -> None:
        nonlocal cur
        if cur:
            num = re.match(r"^###\s+(\d+)\.", cur[0]).group(1)
            les = make_lesson(topic, src, cur, f"{topic}.{int(num):02d}-{slug(re.sub(r'^###\s+\d+\.\s*', '', cur[0]))}",
                              "khai-niem", 100 + int(num))
            les.title = re.sub(r"^###\s+", "", cur[0]).strip()
            les.group = group
            les.level = ""  # mục tra cứu không mang cấp độ bài học; cấp kỳ vọng hiện ở nhãn "Kỳ vọng"
            les.expect = levels.get(num, "") or re.sub(r"[`*]", "", meta_bullets(cur).get("cap do", ""))
            les.types = ["tra-cuu"]
            body_meta = meta_bullets(cur)
            les.summary = re.sub(r"[`*]|\[([^\]]+)\]\([^)]+\)", lambda m: m.group(1) or "", body_meta.get("la gi", ""))
            lessons.append(les)
        cur = None

    for line in lines:
        if re.match(r"^##\s+\d+\.\s", line):
            close(); group = re.sub(r"^##\s+\d+\.\s*", "", line).strip(); continue
        if re.match(r"^###\s+\d+\.\s", line):
            close(); cur = [line]; continue
        if re.match(r"^##\s", line):
            close(); group = ""
        (cur if cur is not None else overview).append(line)
    close()
    ov = make_lesson(topic, src, overview, f"{topic}.tong-quan", "tong-quan", 0)
    if topic in REFERENCE_TOPICS:
        ov.level = ""
    return [ov] + lessons


def collect(notes: Path) -> tuple[list[Lesson], dict]:
    lessons: list[Lesson] = []
    root_lines = (notes / "README.md").read_text(encoding="utf-8").splitlines()
    # thứ tự chủ đề: theo thứ tự thư mục được nhắc tới trong README gốc, thư mục chưa nhắc xếp cuối theo tên
    order = list(dict.fromkeys(re.findall(r"\]\(([\w.-]+)/README\.md\)", "\n".join(root_lines))))
    dirs = sorted([d for d in notes.iterdir() if d.is_dir() and not d.name.startswith(".") and d.name not in SKIP_DIRS
                   and any(d.glob("*.md"))],
                  key=lambda d: (d.name in REFERENCE_TOPICS, order.index(d.name) if d.name in order else len(order), d.name))
    topics: dict[str, dict] = {}
    for d in dirs:
        topic = d.name
        readme = d / "README.md"
        rlines = readme.read_text(encoding="utf-8").splitlines() if readme.exists() else [f"# {topic}"]
        ttitle = TOPIC_LABELS.get(topic, topic)  # tên ngắn cho chip lọc
        empty = "chưa có nội dung" in "\n".join(rlines).lower() and len(list(d.glob("*.md"))) <= 1
        topics[topic] = {"title": ttitle, "empty": empty}
        src = f"{topic}/README.md"
        files = sorted(p for p in d.glob("*.md") if p.name != "README.md")
        if readme.exists() and len(rlines) > 200 and not files:
            lessons += split_concepts(topic, src, rlines)
        elif readme.exists():
            lessons.append(make_lesson(topic, src, rlines, f"{topic}.gioi-thieu", "tong-quan", 0))
        for k, p in enumerate(files, 1):
            plines = p.read_text(encoding="utf-8").splitlines()
            if not any(x.strip() for x in plines):  # file rỗng (đang viết dở): bỏ qua
                continue
            hint = "kata" if p.stem.startswith("kata-") else "khai-niem"
            lessons.append(make_lesson(topic, f"{topic}/{p.name}", plines, f"{topic}.{slug(p.stem)}", hint, k))
    return lessons, {"root": root_lines, "topics": topics}


def render_all(lessons: list[Lesson], root: Path | None = None) -> tuple[set[str], list[str]]:
    """Render mọi bài; trả (file cần chép sang site/, ảnh bị thiếu)."""
    link_map: dict[str, str] = {"README.md": ""}  # link về README gốc -> trang chủ
    for les in lessons:
        if les.src not in link_map or les.order == 0:
            link_map[les.src] = les.id
    # bản đồ heading toàn cục cho link có #anchor
    anchor_map: dict[tuple[str, str], str] = {}
    for les in lessons:
        ctx = Ctx(les.src, {}, {}, les.id)
        for line in les.lines:
            m = re.match(r"^(#{1,6})\s+(.*?)\s*#*$", line.strip())
            if m:
                anchor_map.setdefault((les.src, slug(m.group(2))), ctx.heading_id(m.group(2)))
    files: set[str] = set()
    missing: list[str] = []
    for les in lessons:
        ctx = Ctx(les.src, link_map, anchor_map, les.id, root, files, missing)
        body = les.lines[1:] if les.lines and les.lines[0].startswith("#") else les.lines
        if les.topic not in REFERENCE_TOPICS:
            body = drop_badge_meta(body, les)
        les.html = render_body(body, ctx, les)
        les.toc = [h for h in ctx.headings if h[0] in (2, 3)]
        if "tu-kiem" in les.types and not les.qa_count:  # bộ ôn tập: đáp án nằm trong từng "### Câu N."
            les.qa_count = les.html.count('<details class="ans')
    return files, sorted(set(missing))


def drop_badge_meta(lines: list[str], les: Lesson) -> list[str]:
    """Bỏ dòng Cấp độ / Loại / Thời gian ở khối đầu bài khi đã có nhãn tương ứng; giữ dòng khác (Cập nhật, Kỹ thuật…)."""
    shown = {"cap do": bool(les.level), "do kho": bool(les.level), "loai": bool(les.types)}
    shown.update({k: bool(les.time) for k, _ in TIME_KEYS})
    out, top = [], True
    for line in lines:
        if line.startswith("## "):
            top = False
        m = re.match(r"^-\s+\*\*(.+?)\*\*:", line.strip()) if top else None
        if m and shown.get(fold(m.group(1)), False):
            continue
        out.append(line)
    return out


def render_body(lines: list[str], ctx: Ctx, les: Lesson) -> str:
    """Chia theo mục '##'; mục 'Lời giải' của kata thành các khối gập; mục 'Câu hỏi tự kiểm' ghép câu hỏi với đáp án."""
    sections: list[list[str]] = [[]]
    for line in lines:
        if re.match(r"^##\s", line):
            sections.append([line])
        else:
            sections[-1].append(line)
    out = []
    for sec in sections:
        if not sec:
            continue
        head = sec[0]
        if re.match(r"^##\s+Lời giải", head):
            out.append(render_solution(sec, ctx, les))
        elif re.match(r"^##\s+Câu hỏi tự kiểm", head):
            out.append(render_selfcheck(sec, ctx, les))
        elif re.match(r"^##\s+Lỗi (?:hay|thường) gặp", head):
            body = re.sub(r"^(<h2 [^>]*>)", lambda m: m.group(1) + ico("warn"), render_blocks(sec, ctx), count=1)
            out.append(f'<section class="callout co-pit">{body}</section>')
        else:
            out.append(render_blocks(sec, ctx))
    # "Nhận định:" giữa câu (trong danh sách, cuối đoạn) thành nhãn nhỏ cùng màu khung nhận định
    return re.sub(r"(?<=[\s>(])Nhận định:", '<span class="op-tag">Nhận định:</span>', "\n".join(out))


def render_solution(sec: list[str], ctx: Ctx, les: Lesson) -> str:
    head = render_blocks(sec[:1], ctx)
    parts: list[list[str]] = [[]]
    for line in sec[1:]:
        if re.match(r"^###\s", line):
            parts.append([line])
        else:
            parts[-1].append(line)
    out = [f'<section class="selfcheck">{head}<p class="hint">Tự làm phần nhiệm vụ trước, rồi mở từng phần lời giải để so. '
           '<button type="button" class="openall">Mở tất cả</button></p>']
    if any(s.strip() for s in parts[0]):
        out.append(render_blocks(parts[0], ctx))
    for p in parts[1:]:
        title = re.sub(r"^###\s+", "", p[0]).strip()
        hid = ctx.heading_id(title)
        ctx.headings.append((3, title, hid))
        les.qa_count += 1
        out.append(f'<details class="ans sol" id="{hid}"><summary>{inline(title, ctx)}</summary>'
                   f'<div class="ansbody">{render_blocks(p[1:], ctx)}</div></details>')
    out.append("</section>")
    return "\n".join(out)


def render_selfcheck(sec: list[str], ctx: Ctx, les: Lesson) -> str:
    raw = render_blocks(sec, ctx)
    # ghép "<ol start=N><li>câu hỏi</li></ol>" đứng ngay trước "<details class="ans">"
    pat = re.compile(r'<ol(?: start="(\d+)")?><li>(.*?)</li></ol>\s*(<details class="ans">.*?</details>)', re.S)

    def wrap(m: re.Match) -> str:
        les.qa_count += 1
        num = m.group(1) or "1"
        return (f'<div class="qa"><p class="q"><span class="qn" aria-hidden="true">{num}</span>'
                f'<span><span class="sr">Câu {num}. </span>{m.group(2)}</span></p>{m.group(3)}</div>')

    body = pat.sub(wrap, raw)
    if les.qa_count == 0:
        les.qa_count = body.count('class="ans"')
    return (f'<section class="selfcheck">{body.replace("</h2>", "</h2><p class=\"hint\">Trả lời trong đầu trước, rồi bấm để xem đáp án. "
                                                           "<button type=\"button\" class=\"openall\">Mở tất cả</button></p>", 1)}</section>')


# ---------------------------------------------------------------- giao diện
# Bảng màu: hồng là màu thương hiệu (theo gu MyHanhShop của chủ repo), tím lilac và đào/vàng ấm là màu phụ.
# Hồng tươi chỉ dùng làm nền, viền, minh họa; chữ và link dùng hồng đậm (rose) để đạt tương phản.
# CSS sinh từ hai bảng này; mọi cặp chữ/nền dùng trên trang nằm trong contrast_pairs() và được đo khi build,
# cặp nào dưới ngưỡng WCAG AA thì build dừng.
LIGHT = {
    "fg": "#3a2a33", "mut": "#6b5561", "bg": "#fff6f8", "card": "#ffffff", "card2": "#fffafb", "line": "#f4dbe2",
    "ctl": "#94707f", "link": "#a3124f", "acc": "#b3164f", "accfg": "#ffffff", "accbg": "#ffe2e8", "focus": "#b3164f",
    "ok": "#1f6b45", "okbg": "#e3f5ea", "warn": "#6e4c00", "warnbg": "#fff3c4", "bad": "#a3213a", "badbg": "#ffe4ea",
    "neu": "#55424c", "neubg": "#f8edf1", "mark": "#ffe27a", "code": "#fdf1f5",
    "case": "#7a2f86", "casebg": "#f8eaf9", "op": "#a3124f", "opbg": "#fff0f4", "pit": "#9c3a14", "pitbg": "#fff1e6",
    "barbg": "#ffdbe3", "bar2": "#f6ddf5", "barfg": "#3a2a33", "hero1": "#ffe0e8", "hero2": "#f4dcf5",
    "pink": "#fd7f9a",
}
DARK = {
    "fg": "#fbeef3", "mut": "#d9bccb", "bg": "#1d1219", "card": "#2a1a24", "card2": "#24161f", "line": "#4a2f3f",
    "ctl": "#a8879a", "link": "#ffadc6", "acc": "#ff9fbf", "accfg": "#2a0f1c", "accbg": "#4a2235", "focus": "#ffc2d6",
    "ok": "#9fe3b9", "okbg": "#1b3326", "warn": "#ffe08a", "warnbg": "#40292c", "bad": "#ffb0c0", "badbg": "#4a1c2a",
    "neu": "#ecd9e3", "neubg": "#3a2532", "mark": "#74304f", "code": "#33202c",
    "case": "#efc2f2", "casebg": "#3a2342", "op": "#ffb3cb", "opbg": "#45202f", "pit": "#ffc4a6", "pitbg": "#3a2228",
    "barbg": "#3a1f2e", "bar2": "#2f1f3a", "barfg": "#fbeef3", "hero1": "#43203a", "hero2": "#33224a",
    "pink": "#e0607f",
}
# màu minh họa (mèo linh vật): chỉ trang trí, không mang thông tin
MASCOT = {"light": {"m-fur": "#ffffff", "m-line": "#5a3347", "m-pink": "#ffb3c6", "m-bow": "#fd7f9a",
                    "m-lens": "#f4d8f5", "m-bug": "#e0aecd", "m-star": "#ffd739"},
          "dark": {"m-fur": "#f7e6ee", "m-line": "#5a3347", "m-pink": "#ff9fbf", "m-bow": "#e0607f",
                   "m-lens": "#c9a3d6", "m-bug": "#da8bd3", "m-star": "#ffd739"}}
# màu và icon theo chủ đề: (icon, (chữ, nền nhạt, viền) sáng, (chữ, nền nhạt, viền) tối)
# các màu nằm quanh họ hồng, lilac, đào, vàng ấm (không dùng cầu vồng); một màu bạc hà để cân bằng.
# "chữ" dùng cho chữ và icon trên nền thẻ lẫn nền nhạt; "viền" chỉ để trang trí (vạch đầu thẻ, chấm, minh họa)
TOPIC_STYLE = {
    "qa-fundamentals": ("shield", ("#9e2a5a", "#fdeaf1", "#f5b3c9"), ("#ffb8d0", "#45202f", "#c2577e")),
    "test-design-techniques": ("pencil", ("#7b2f86", "#f6e5f7", "#e0aecd"), ("#efc2f2", "#3d2342", "#a86aa8")),
    "test-design-katas": ("dumbbell", ("#9c3d18", "#ffeadd", "#ffbb98"), ("#ffc4a6", "#452530", "#c97752")),
    "agile-testing": ("cycle", ("#5a3d9e", "#eee8fb", "#c3b2ef"), ("#cdbdf7", "#2f2649", "#8e78d0")),
    "test-automation": ("robot", ("#9c1f74", "#fde6f4", "#ec9fcf"), ("#f7b3dd", "#45203a", "#c060a0")),
    "test-management": ("clipboard", ("#6e4c00", "#fff5cc", "#ffd739"), ("#ffe08a", "#3f2630", "#c9a32a")),
    "quality-leadership": ("flag", ("#a52b2b", "#ffe8e6", "#fa979c"), ("#ffb7b3", "#45201f", "#d06a6a")),
    "sql-for-testers": ("database", ("#7c3a5a", "#f8e6ee", "#dda5bf"), ("#efbdd3", "#3f2332", "#b07090")),
    "non-functional-testing": ("gauge", ("#864700", "#fff0de", "#f8c27e"), ("#ffcf96", "#44282c", "#c98a3e")),
    "test-data-and-ci-cd": ("pipeline", ("#1f6b52", "#e2f5ee", "#9fd8c2"), ("#a6e6cf", "#183a30", "#4ba586")),
    "exploratory-testing": ("compass", ("#8a2c9c", "#f7e4fa", "#da8bd3"), ("#f0b8f5", "#3e2142", "#b863b8")),
    "api-testing": ("plug", ("#4b4aa6", "#ecebfc", "#b4b2f0"), ("#c3c2fa", "#29284a", "#7f7dd6")),
    "review-questions": ("chatq", ("#ad1748", "#ffe2e4", "#fd7f9a"), ("#ffadc6", "#4a1f2e", "#e0607f")),
    "modern-testing-practices": ("book", ("#6b4e5c", "#f4ecef", "#cdb3bf"), ("#e6cdd8", "#35262d", "#9a7d8a")),
}
TOPIC_DEFAULT = ("book", ("#6b4e5c", "#f4ecef", "#cdb3bf"), ("#e6cdd8", "#35262d", "#9a7d8a"))
TOPIC_SHORT = {"modern-testing-practices": "Tra cứu nhanh"}  # nhãn ngắn trên thẻ bài
CONFETTI = ["#fd7f9a", "#ff92a4", "#fab7b7", "#e0aecd", "#da8bd3", "#f4d8f5", "#ffd739", "#ffbb98"]

# Mermaid: biến theme "base" cho hai chế độ, cùng họ màu với trang
_MM_PIE_L = ["#fd9fb5", "#e0aecd", "#ffbb98", "#c3b2ef", "#ffd739", "#fa979c", "#9fd8c2", "#da8bd3"]
_MM_PIE_D = ["#ffb8d0", "#efc2f2", "#ffc4a6", "#cdbdf7", "#ffe08a", "#ffb7b3", "#a6e6cf", "#f0b8f5"]
_MM_CS_L = [s[1][1] for s in TOPIC_STYLE.values()][:12]
# nhánh mindmap / thang màu tối: chỉ dùng tint mận, hồng, lilac (UX-08), không ô-liu, nâu, xanh rêu
_MM_CS_D = ["#45202f", "#3d2342", "#4a2235", "#2f2649", "#45203a", "#3f2332", "#45262e", "#3e2142", "#3a2431",
            "#35262d", "#4a1f2e", "#3b2a3f"]
# Gantt (UX-07): dải ngày nghỉ, hàng mục, thanh việc theo bảng màu trang; chữ trên các nền này được đo tương phản
_MM_GANTT = {
    "light": {"excludeBkgColor": "#fbeef2", "sectionBkgColor": "#fff6f8", "altSectionBkgColor": "#ffffff",
              "sectionBkgColor2": "#f6e5f7", "gridColor": "#f4dbe2", "taskBkgColor": "#ffd0dc",
              "taskBorderColor": "#e0607f", "taskTextColor": "#3a2a33", "taskTextOutsideColor": "#3a2a33",
              "taskTextLightColor": "#3a2a33", "taskTextDarkColor": "#3a2a33", "taskTextClickableColor": "#a3124f",
              "activeTaskBkgColor": "#f6e5f7", "activeTaskBorderColor": "#a86aa8", "doneTaskBkgColor": "#e2f5ee",
              "doneTaskBorderColor": "#4ba586", "critBkgColor": "#ffe4ea", "critBorderColor": "#a3213a",
              "todayLineColor": "#b3164f"},
    "dark": {"excludeBkgColor": "#3a2431", "sectionBkgColor": "#2f1d29", "altSectionBkgColor": "#24161f",
             "sectionBkgColor2": "#2f1f3a", "gridColor": "#4a2f3f", "taskBkgColor": "#5a2a43",
             "taskBorderColor": "#e0607f", "taskTextColor": "#fbeef3", "taskTextOutsideColor": "#fbeef3",
             "taskTextLightColor": "#fbeef3", "taskTextDarkColor": "#2a0f1c", "taskTextClickableColor": "#ffadc6",
             "activeTaskBkgColor": "#ffb8d0", "activeTaskBorderColor": "#e0607f", "doneTaskBkgColor": "#cdbdf7",
             "doneTaskBorderColor": "#8e78d0", "critBkgColor": "#ffb7b3", "critBorderColor": "#d06a6a",
             "todayLineColor": "#ff9fbf"},
}


def _mm(p: dict, pie: list[str], cs: list[str], dark: bool) -> dict:
    v = {"darkMode": dark, "background": p["card"], "fontFamily": "system-ui,Segoe UI,sans-serif",
         "primaryColor": "#4a2235" if dark else "#ffe4ec", "primaryTextColor": p["fg"],
         "primaryBorderColor": "#e0607f" if dark else "#fd7f9a",
         "secondaryColor": "#3d2342" if dark else "#f6e5f7", "secondaryTextColor": p["fg"],
         "secondaryBorderColor": "#a86aa8" if dark else "#da8bd3",
         "tertiaryColor": "#45282f" if dark else "#fff5cc", "tertiaryTextColor": p["fg"],
         "tertiaryBorderColor": "#c9a43a",
         "mainBkg": "#4a2235" if dark else "#ffe4ec", "nodeBorder": "#e0607f" if dark else "#fd7f9a",
         "nodeTextColor": p["fg"], "textColor": p["fg"], "titleColor": p["fg"], "lineColor": p["mut"],
         "clusterBkg": p["card2"], "clusterBorder": p["ctl"], "edgeLabelBackground": p["card"],
         "noteBkgColor": "#45282f" if dark else "#fff5cc", "noteTextColor": p["fg"], "noteBorderColor": "#c9a43a",
         "actorBkg": "#2f2649" if dark else "#eee8fb", "actorBorder": "#8e78d0", "actorTextColor": p["fg"],
         "signalColor": p["fg"], "signalTextColor": p["fg"], "labelBoxBkgColor": "#4a2235" if dark else "#ffe4ec",
         "labelTextColor": p["fg"], "loopTextColor": p["fg"], "sequenceNumberColor": p["accfg"],
         "pieTitleTextColor": p["fg"], "pieSectionTextColor": "#16131f" if dark else p["fg"],
         "pieLegendTextColor": p["fg"], "pieStrokeColor": p["card"], "pieOuterStrokeColor": p["ctl"],
         "pieStrokeWidth": "2px", "pieOpacity": "1",
         "quadrant1Fill": "#45202f" if dark else "#ffe4ec", "quadrant2Fill": "#3d2342" if dark else "#fff5cc",
         "quadrant3Fill": "#2f2649" if dark else "#e2f5ee", "quadrant4Fill": "#45262e" if dark else "#f6e5f7",
         "quadrantPointFill": "#ffadc6" if dark else p["acc"],
         "quadrantPointTextFill": p["fg"], "quadrantXAxisTextFill": p["fg"],
         "quadrantYAxisTextFill": p["fg"], "quadrantTitleFill": p["fg"],
         "quadrantInternalBorderStrokeFill": p["ctl"], "quadrantExternalBorderStrokeFill": p["ctl"],
         "git0": "#b3164f" if not dark else "#8a2c5c", "gitBranchLabel0": "#ffffff",
         "xyChart": {"backgroundColor": p["card"], "titleColor": p["fg"], "xAxisLabelColor": p["fg"],
                     "xAxisTitleColor": p["fg"], "xAxisTickColor": p["mut"], "xAxisLineColor": p["mut"],
                     "yAxisLabelColor": p["fg"], "yAxisTitleColor": p["fg"], "yAxisTickColor": p["mut"],
                     "yAxisLineColor": p["mut"],
                     "plotColorPalette": ",".join(s[2 if dark else 1][2 if not dark else 0]
                                                  for s in list(TOPIC_STYLE.values())[:8])}}
    v.update(_MM_GANTT["dark" if dark else "light"])
    for k in range(1, 5):
        v[f"quadrant{k}TextFill"] = p["fg"]
    for k, col in enumerate(pie, 1):
        v[f"pie{k}"] = col
    for k, col in enumerate(cs):
        v[f"cScale{k}"] = col
        v[f"cScaleLabel{k}"] = p["fg"]
        v[f"cScalePeer{k}"] = p["ctl"]
    return v


MM_VARS = {"light": _mm(LIGHT, _MM_PIE_L, _MM_CS_L, False), "dark": _mm(DARK, _MM_PIE_D, _MM_CS_D, True)}

# icon nét mảnh tự vẽ, dùng chung qua <use href="#i-…">; luôn đi kèm chữ hoặc aria-label, bản thân icon aria-hidden
ICONS = {
    "logo": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 20 20"/><path d="M10.5 13.2s-2.6-1.5-2.6-3.2a1.4 1.4 0 0 1 2.6-.7 1.4 1.4 0 0 1 2.6.7c0 1.7-2.6 3.2-2.6 3.2z"/>',
    "shield": '<path d="M12 3 5 6v5.5c0 4.2 3 7.8 7 9.5 4-1.7 7-5.3 7-9.5V6z"/><path d="m9 12 2.2 2.2L15.5 10"/>',
    "pencil": '<path d="M4 20h4L19 9a2.8 2.8 0 0 0-4-4L4 16z"/><path d="m13.5 6.5 4 4"/>',
    "dumbbell": '<path d="M6 7v10M18 7v10M3.5 9.5v5M20.5 9.5v5M6 12h12"/>',
    "cycle": '<path d="M20 12a8 8 0 0 1-13.7 5.7M4 12a8 8 0 0 1 13.7-5.7"/><path d="M18 3v4h-4M6 21v-4h4"/>',
    "robot": '<rect x="5" y="8" width="14" height="11" rx="3"/><path d="M12 8V5M12 4.5h0"/><circle cx="9.5" cy="13" r="1"/><circle cx="14.5" cy="13" r="1"/><path d="M10 16.5h4M3 12.5v2M21 12.5v2"/>',
    "clipboard": '<rect x="5" y="4.5" width="14" height="16" rx="2.5"/><path d="M9 4.5v-1h6v1"/><path d="m8.5 10 1.3 1.3L12 9M8.5 15.5l1.3 1.3 2.2-2.3M14 10.5h2M14 16h2"/>',
    "flag": '<path d="M5 21V4M5 4h11l-2 3.5L16 11H5"/>',
    "database": '<ellipse cx="12" cy="6" rx="7" ry="2.8"/><path d="M5 6v12c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8V6M5 12c0 1.5 3.1 2.8 7 2.8s7-1.3 7-2.8"/>',
    "gauge": '<path d="M4.5 17a8 8 0 1 1 15 0"/><path d="m12 13 3.5-4"/><circle cx="12" cy="13" r="1.3"/>',
    "pipeline": '<circle cx="6" cy="6" r="2.2"/><circle cx="6" cy="18" r="2.2"/><circle cx="18" cy="12" r="2.2"/><path d="M6 8.2v7.6M8 6.8c4 .8 7.4 2.3 8.2 4M8 17.2c4-.8 7.4-2.3 8.2-4"/>',
    "compass": '<circle cx="12" cy="12" r="8.5"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
    "plug": '<path d="M9 3v4M15 3v4M7 7h10v3a5 5 0 0 1-10 0z"/><path d="M12 15v6"/>',
    "chatq": '<path d="M5 18.5V7a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v6a3 3 0 0 1-3 3H8.5z"/><path d="M10.2 8.6a1.9 1.9 0 1 1 2.6 1.8c-.5.2-.8.6-.8 1.1v.3M12 13.8h0"/>',
    "book": '<path d="M4 5.5A1.5 1.5 0 0 1 5.5 4H11v15H5.5A1.5 1.5 0 0 0 4 20.5zM20 5.5A1.5 1.5 0 0 0 18.5 4H13v15h5.5a1.5 1.5 0 0 1 1.5 1.5z"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "checkc": '<circle cx="12" cy="12" r="8.5"/><path d="m8.3 12.3 2.6 2.6 5-5.2"/>',
    "lv1": '<path d="M6 19v-4"/><path opacity=".3" d="M12 19v-8M18 19V7"/>',
    "lv2": '<path d="M6 19v-4M12 19v-8"/><path opacity=".3" d="M18 19V7"/>',
    "lv3": '<path d="M6 19v-4M12 19v-8M18 19V7"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/>',
    "moon": '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
    "auto": '<circle cx="12" cy="12" r="8.5"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z" fill="currentColor"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/>',
    "filter": '<path d="M4 6h16M7 12h10M10 18h4"/>',
    "map": '<path d="M9 4 3.5 6v14L9 18l6 2 5.5-2V4L15 6z"/><path d="M9 4v14M15 6v14"/>',
    "info": '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5M12 7.8h0"/>',
    "sparkle": '<path d="M12 3c.6 4.2 2.8 6.4 7 7-4.2.6-6.4 2.8-7 7-.6-4.2-2.8-6.4-7-7 4.2-.6 6.4-2.8 7-7z"/><path d="M19 15.5c.2 1.4.9 2.1 2.3 2.3-1.4.2-2.1.9-2.3 2.3-.2-1.4-.9-2.1-2.3-2.3 1.4-.2 2.1-.9 2.3-2.3z"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "bulb": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.3 1.1 2.2h5c0-.9.4-1.6 1.1-2.2A6 6 0 0 0 12 3z"/>',
    "scene": '<path d="M3.5 15V6.5A2.5 2.5 0 0 1 6 4h7a2.5 2.5 0 0 1 2.5 2.5v4A2.5 2.5 0 0 1 13 13H7z"/><path d="M18 9h.5a2 2 0 0 1 2 2v8.5L17 17h-5a2 2 0 0 1-2-2v-.5"/>',
    "warn": '<path d="M12 4 2.8 19.5h18.4z"/><path d="M12 10v4.5M12 17h0"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11M4.5 6h0M4.5 12h0M4.5 18h0"/>',
    "chev": '<path d="m9 6 6 6-6 6"/>',
    "trophy": '<path d="M8 4h8v5a4 4 0 0 1-8 0z"/><path d="M8 6H5a3 3 0 0 0 3 4M16 6h3a3 3 0 0 1-3 4M12 13v4M8.5 20.5h7"/>',
    "card": '<rect x="3.5" y="6" width="13" height="14" rx="2.5"/><path d="M8 3.5h10a2.5 2.5 0 0 1 2.5 2.5v11"/><path d="M8.3 11a1.8 1.8 0 1 1 2.5 1.6c-.5.2-.8.6-.8 1v.4M10 16.5h0"/>',
}


# minh họa tự vẽ: mèo linh vật "bắt bug" cầm kính lúp, và mặt mèo cho logo. Màu lấy từ biến --m-* nên đổi theo chế độ
MASCOT_SVG = (
    '<g style="stroke:var(--m-line);stroke-width:3;stroke-linecap:round;stroke-linejoin:round">'
    '<path d="M110 130c20 3 32-9 27-24" style="fill:none"/>'
    '<ellipse cx="78" cy="124" rx="34" ry="21" style="fill:var(--m-fur)"/>'
    '<path d="M38 62 44 22l26 22z" style="fill:var(--m-fur)"/><path d="M118 62 112 22 86 44z" style="fill:var(--m-fur)"/>'
    '<path d="M46 50l2-17 12 11z" style="fill:var(--m-pink);stroke:none"/>'
    '<path d="M110 50l-2-17-12 11z" style="fill:var(--m-pink);stroke:none"/>'
    '<ellipse cx="78" cy="76" rx="44" ry="36" style="fill:var(--m-fur)"/>'
    '<path d="M57 74q5.5-7 11 0M88 74q5.5-7 11 0" style="fill:none"/>'
    '<ellipse cx="53" cy="88" rx="7" ry="4.5" style="fill:var(--m-pink);stroke:none;opacity:.85"/>'
    '<ellipse cx="103" cy="88" rx="7" ry="4.5" style="fill:var(--m-pink);stroke:none;opacity:.85"/>'
    '<path d="M74.5 83h7l-3.5 3.5z" style="fill:var(--m-bow);stroke-width:2"/>'
    '<path d="M78 86.5q-2.5 5-8 3M78 86.5q2.5 5 8 3" style="fill:none;stroke-width:2.4"/>'
    '<path d="M28 80h15M29 90l14-3M128 80h-15M127 90l-14-3" style="fill:none;stroke-width:2"/>'
    '<path d="M112 34 98 26v16zM112 34l14-8v16z" style="fill:var(--m-bow);stroke-width:2.4"/>'
    '<circle cx="112" cy="34" r="4" style="fill:var(--m-bow);stroke-width:2.4"/>'
    '<path d="M131 120l17 17" style="stroke-width:7"/>'
    '<circle cx="120" cy="108" r="17" style="fill:var(--m-lens);stroke-width:4"/>'
    '<ellipse cx="120" cy="109" rx="5.5" ry="7" style="fill:var(--m-bug);stroke-width:2"/>'
    '<path d="M120 102v14M114.5 106l-4-2M125.5 106l4-2M114.5 112l-4 1M125.5 112l4 1M118 101l-2-3M122 101l2-3" style="fill:none;stroke-width:1.8"/>'
    '<ellipse cx="104" cy="125" rx="8.5" ry="6.5" style="fill:var(--m-fur)"/>'
    '<ellipse cx="58" cy="140" rx="9" ry="5" style="fill:var(--m-fur)"/></g>'
    '<path d="M147 64c.6 4.4 2.7 6.5 7 7-4.3.6-6.4 2.7-7 7-.6-4.3-2.7-6.4-7-7 4.3-.5 6.4-2.6 7-7z" style="fill:var(--m-star)"/>'
    '<path d="M16 40c-4-4.5-9-1-6.5 3.2L16 50l6.5-6.8C25 39 20 35.5 16 40z" style="fill:var(--m-bow)"/>'
    '<path d="M138 30c-2.6-3-6-.7-4.3 2.1L138 37l4.3-4.9c1.7-2.8-1.7-5.1-4.3-2.1z" style="fill:var(--m-pink)"/>')
CAT_SVG = ('<g style="fill:var(--m-fur);stroke:currentColor;stroke-width:2.4;stroke-linejoin:round;stroke-linecap:round">'
           '<path d="M8 18 9 5l8 7zM32 18 31 5l-8 7z"/><ellipse cx="20" cy="23" rx="13.5" ry="11"/>'
           '<path d="M13 22q2.2-2.6 4.4 0M22.6 22q2.2-2.6 4.4 0" style="fill:none"/>'
           '<path d="M18.5 26h3L20 27.6z" style="fill:var(--m-bow);stroke-width:1.6"/></g>'
           '<ellipse cx="11.6" cy="27" rx="2.4" ry="1.5" style="fill:var(--m-pink)"/>'
           '<ellipse cx="28.4" cy="27" rx="2.4" ry="1.5" style="fill:var(--m-pink)"/>'
           '<path d="M31 7 36 2M33.5 9.5H38" style="stroke:var(--m-bow);stroke-width:2;stroke-linecap:round"/>')


def sprite() -> str:
    return ('<svg class="sprite" aria-hidden="true" focusable="false"><defs>'
            + "".join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ICONS.items())
            + f'<symbol id="mascot" viewBox="0 0 160 150">{MASCOT_SVG}</symbol>'
            + f'<symbol id="cat" viewBox="0 0 40 40">{CAT_SVG}</symbol></defs></svg>')


def mascot(cls: str = "mascot") -> str:
    return f'<svg class="{cls}" aria-hidden="true"><use href="#mascot"/></svg>'


def _vars(p: dict) -> str:
    return ";".join(f"--{k}:{v}" for k, v in p.items())


def _topic_css() -> str:
    light, dark = [], []
    for t, (_, lt, dk) in TOPIC_STYLE.items():
        light.append(f'[data-topic="{t}"]{{--tc:{lt[0]};--tt:{lt[1]};--tb:{lt[2]}}}')
        dark.append(f'[data-topic="{t}"]{{--tc:{dk[0]};--tt:{dk[1]};--tb:{dk[2]}}}')
    d = "".join(dark)
    sel_dark = d.replace("[data-topic", ":root[data-theme=dark] [data-topic")
    sel_auto = d.replace("[data-topic", ":root:not([data-theme=light]) [data-topic")
    return "".join(light) + sel_dark + f"@media (prefers-color-scheme:dark){{{sel_auto}}}"


def _mask_css() -> str:
    """Icon trong nhãn nhỏ (cấp độ, thời gian, đã đọc) lặp lại hàng trăm lần: vẽ bằng CSS mask một lần cho nhẹ trang."""
    out = []
    for sel, name in ((".lv-co-ban", "lv1"), (".lv-trung-binh", "lv2"), (".lv-nang-cao", "lv3"), (".tm", "clock"),
                      (".rd", "check")):
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="black" stroke-width="2.4" '
               f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')
        url = "url(\"data:image/svg+xml," + quote(svg, safe=" =:/,.-") + "\")"
        out.append(f".b{sel}::before{{-webkit-mask-image:{url};mask-image:{url}}}")
    return ".b.lv-co-ban::before,.b.lv-trung-binh::before,.b.lv-nang-cao::before,.b.tm::before,.b.rd::before{content:\"\";" \
           "width:1em;height:1em;flex:none;background:currentColor;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;" \
           "-webkit-mask-size:contain;mask-size:contain}" + "".join(out)


TOKENS_CSS = (
    f":root{{color-scheme:light;{_vars(LIGHT)};{_vars(MASCOT['light'])};--tc:{LIGHT['acc']};--tt:{LIGHT['accbg']};--tb:#fd9fb5;"
    "--sh:214,84,120;--font:system-ui,-apple-system,\"Segoe UI\",Roboto,\"Helvetica Neue\",Arial,sans-serif;"
    "--mono:ui-monospace,\"Cascadia Code\",\"SF Mono\",Consolas,monospace}"
    f":root[data-theme=dark]{{color-scheme:dark;{_vars(DARK)};{_vars(MASCOT['dark'])};--tc:{DARK['acc']};--tt:{DARK['accbg']};--tb:#c2577e;--sh:0,0,0}}"
    f"@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{color-scheme:dark;{_vars(DARK)};{_vars(MASCOT['dark'])};"
    f"--tc:{DARK['acc']};--tt:{DARK['accbg']};--tb:#c2577e;--sh:0,0,0}}}}"
    + _topic_css())

CSS = TOKENS_CSS + _mask_css() + r"""
*{box-sizing:border-box}[hidden]{display:none!important}
html{-webkit-text-size-adjust:100%}
body{margin:0;font:16px/1.6 var(--font);color:var(--fg);background:var(--bg)}
a{color:var(--link);overflow-wrap:anywhere;text-decoration-thickness:1px;text-underline-offset:3px}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px;border-radius:6px}
[tabindex="-1"]:focus{outline:none}
.sprite{position:absolute;width:0;height:0;overflow:hidden}
.i{width:1.15em;height:1.15em;flex:none;vertical-align:-.2em;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.skip{position:absolute;left:-999px;top:0;background:var(--card);color:var(--link);padding:.5rem .9rem;z-index:30;border-radius:0 0 10px 0}.skip:focus{left:0}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
kbd{font:12px/1 var(--mono);border:1px solid var(--ctl);border-bottom-width:2px;border-radius:5px;padding:.12rem .32rem;background:var(--card);color:var(--fg)}
/* thanh trên */
.readprog{position:fixed;top:0;left:0;right:0;height:4px;z-index:40;transform-origin:0 50%;transform:scaleX(0);background:linear-gradient(90deg,var(--tb),var(--tc));pointer-events:none}
html:not(.reading) .readprog{display:none}
.bar{position:sticky;top:0;z-index:10;background:linear-gradient(100deg,var(--barbg),var(--bar2));color:var(--barfg);border-bottom:1px solid var(--line);box-shadow:0 2px 12px rgba(var(--sh),.06);display:flex;flex-wrap:wrap;align-items:center;gap:.5rem .9rem;padding:.55rem max(1rem,calc((100% - 78rem)/2 + 1rem))}
.brand{display:flex;align-items:center;gap:.55rem;color:var(--barfg);font-weight:750;text-decoration:none;font-size:1.08rem;margin-right:auto;letter-spacing:-.01em}
.logo{display:inline-grid;place-items:center;width:2.4rem;height:2.4rem;border-radius:50%;background:var(--card);color:var(--m-line);box-shadow:0 2px 8px rgba(var(--sh),.25)}.logo svg{width:1.7rem;height:1.7rem}
.search{position:relative;display:flex;align-items:center;flex:1 1 18rem;max-width:30rem}
.search>.i{position:absolute;left:.75rem;color:var(--mut);pointer-events:none}
.search input{flex:1;font:inherit;font-size:.95rem;padding:.48rem 2.4rem .48rem 2.3rem;border-radius:999px;border:1.5px solid var(--ctl);background:var(--card);color:var(--fg);min-width:0}
.search input::placeholder{color:var(--mut);opacity:1}
.search input:focus-visible{outline-offset:1px}
.search kbd{position:absolute;right:.7rem}
.search input::-webkit-search-cancel-button{-webkit-appearance:none;appearance:none}
.bar .qclear{position:absolute;right:.35rem;width:2rem;height:2rem;display:grid;place-items:center;padding:0;border:0;border-radius:50%;background:transparent;color:var(--mut);font-size:1.3rem;line-height:1}
.bar .qclear:hover{background:var(--neubg);color:var(--fg)}
.navs{display:flex;flex-wrap:wrap;gap:.35rem}
.nav,.bar button{display:inline-flex;align-items:center;gap:.35rem;font:inherit;font-size:.9rem;font-weight:600;color:var(--barfg);text-decoration:none;background:transparent;border:1.5px solid transparent;border-radius:999px;padding:.32rem .75rem;cursor:pointer}
.nav:hover,.bar button:hover{background:var(--card)}
.bar button{border-color:var(--ctl);background:var(--card)}
/* nút ISTQB: hồng đậm nổi bật (chữ accfg trên nền acc, cặp này đã đo tương phản), ánh sáng quét và nhịp sáng nhẹ */
.nav#iqnav{position:relative;overflow:hidden;color:var(--accfg);background:var(--acc);border-color:var(--acc);box-shadow:0 2px 10px color-mix(in srgb,var(--acc) 45%,transparent);transition:transform .2s,box-shadow .2s}
.nav#iqnav:hover,.nav#iqnav:focus-visible{background:var(--acc);color:var(--accfg);transform:translateY(-1px) scale(1.04);box-shadow:0 4px 16px color-mix(in srgb,var(--acc) 60%,transparent)}
.nav#iqnav::after{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(110deg,transparent 30%,rgba(255,255,255,.45) 50%,transparent 70%);transform:translateX(-120%)}
@media (prefers-reduced-motion:no-preference){.nav#iqnav{animation:iqglow 2.6s ease-in-out infinite}.nav#iqnav::after{animation:iqshine 3.2s ease-in-out infinite}}
@keyframes iqglow{0%,100%{box-shadow:0 2px 10px color-mix(in srgb,var(--acc) 40%,transparent)}50%{box-shadow:0 0 0 4px color-mix(in srgb,var(--acc) 22%,transparent),0 4px 18px color-mix(in srgb,var(--acc) 55%,transparent)}}
@keyframes iqshine{0%,55%{transform:translateX(-120%)}85%,100%{transform:translateX(120%)}}
#theme .i{display:none}#theme[data-mode=auto] .m-auto,#theme[data-mode=light] .m-light,#theme[data-mode=dark] .m-dark{display:inline}
/* khung chính */
.wrap{max-width:78rem;margin:0 auto;padding:0 1rem;display:grid;grid-template-columns:16.5rem 1fr;gap:1.75rem}
aside.filters{position:sticky;top:4.1rem;align-self:start;max-height:calc(100vh - 4.4rem);overflow:auto;padding:1.1rem .25rem 1rem 0;scrollbar-width:thin}
.ftoggle{display:none}
.fg{margin:0 0 1.1rem}.fg h2{font-size:.76rem;text-transform:uppercase;letter-spacing:.07em;color:var(--mut);margin:0 0 .45rem}
.chips{display:flex;flex-wrap:wrap;gap:.38rem}
.chip{display:inline-flex;align-items:center;gap:.32rem;font:inherit;font-size:.85rem;border:1.5px solid var(--line);background:var(--card);color:var(--fg);border-radius:999px;padding:.22rem .7rem .22rem .55rem;cursor:pointer;text-align:left;transition:transform .15s,background-color .15s,border-color .15s}
.chip:hover{border-color:var(--tb);transform:translateY(-1px)}
.chip>.i{color:var(--tc)}.chip .ck{display:none;color:var(--tc)}
.chip[aria-pressed=true]{background:var(--tt);border-color:var(--tc);color:var(--fg);font-weight:650}
.chip[aria-pressed=true] .ck{display:inline}
.chip .c{font-size:.74rem;font-weight:650;color:var(--mut);background:var(--neubg);border-radius:999px;padding:0 .4rem;margin-left:.1rem}
.chip[aria-pressed=true] .c{background:var(--card);color:var(--fg)}
.progress{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:.6rem .75rem;margin:.6rem 0 0}
#readcnt{font-size:.86rem;font-weight:650;margin:0 0 .35rem;color:var(--fg)}
.pbar{height:.55rem;border-radius:999px;background:var(--neubg);overflow:hidden}
.pbar>span{display:block;height:100%;width:0;border-radius:inherit;background:linear-gradient(90deg,#fd7f9a,#da8bd3);transition:width .5s ease}
#cnt{font-size:.86rem;color:var(--mut);margin:.2rem 0 .5rem}
.reset{font:inherit;font-size:.85rem;background:none;border:0;color:var(--link);text-decoration:underline;text-underline-offset:3px;cursor:pointer;padding:.1rem 0}
main{min-width:0;padding:1.1rem 0 3rem}
/* trang chủ */
.hero{position:relative;overflow:hidden;display:grid;grid-template-columns:auto minmax(0,1.5fr) minmax(16rem,1fr);gap:1.2rem 1.6rem;align-items:center;background:radial-gradient(circle at 0 0,var(--hero1) 0,transparent 55%),radial-gradient(circle at 100% 100%,var(--hero2) 0,transparent 55%),var(--card);border:1px solid var(--line);border-radius:24px;padding:1.5rem 1.6rem;margin-bottom:1.4rem;box-shadow:0 6px 24px rgba(var(--sh),.06)}
.mascot{width:9.5rem;height:9rem;flex:none}.hero>.mascot{align-self:end;margin:0 -.4rem -1.5rem -.6rem}
@media (prefers-reduced-motion:no-preference){.hero>.mascot{animation:bob 3.2s ease-in-out infinite}}
@keyframes bob{50%{transform:translateY(-5px) rotate(-1.5deg)}}
.hello{display:flex;align-items:center;gap:.4rem;margin:0 0 .2rem;font-weight:700;color:var(--acc)}
.hello .i{width:1.3rem;height:1.3rem}
@media (prefers-reduced-motion:no-preference){.hello .i{animation:twinkle 2.4s ease-in-out 2}}
@keyframes twinkle{50%{transform:scale(1.25) rotate(15deg)}}
.hero h1{margin:0 0 .4rem;font-size:2rem;line-height:1.2;letter-spacing:-.02em}
.hero p{margin:.25rem 0}.hero .lead{color:var(--fg);max-width:60ch}
.stats{display:flex;flex-wrap:wrap;gap:.4rem;margin:.7rem 0 0;padding:0;list-style:none}
.stats li{display:inline-flex;align-items:center;gap:.35rem;font-size:.82rem;font-weight:600;background:var(--card);border:1px solid var(--line);border-radius:999px;padding:.2rem .65rem}
.side{display:flex;flex-direction:column;gap:.8rem}
a.next{display:grid;grid-template-columns:1fr auto;gap:.15rem .8rem;align-items:center;text-decoration:none;color:var(--fg);background:var(--tt);border:2px solid var(--tb);border-radius:20px;padding:1rem 1.1rem;transition:transform .18s,box-shadow .18s}
a.next:hover{transform:translateY(-3px);box-shadow:0 10px 24px rgba(var(--sh),.12)}
.next .k{grid-column:1;display:flex;align-items:center;gap:.35rem;font-size:.8rem;font-weight:750;text-transform:uppercase;letter-spacing:.06em;color:var(--tc)}
.next .ntop{grid-column:1;font-size:.8rem;font-weight:650;color:var(--tc)}
.next .nt{grid-column:1;font-weight:700;font-size:1.05rem;line-height:1.35}
.next .ns{grid-column:1;font-size:.84rem;color:var(--fg)}
.next .go{grid-column:2;grid-row:1/5;display:grid;place-items:center;width:2.8rem;height:2.8rem;border-radius:50%;background:var(--card);color:var(--tc);box-shadow:0 2px 8px rgba(var(--sh),.1)}
@media (prefers-reduced-motion:no-preference){a.next:hover .go .i{animation:nudge .6s ease-in-out infinite alternate}}
@keyframes nudge{to{transform:translateX(3px)}}
.ringbox{display:flex;align-items:center;gap:.9rem;background:var(--card);border:1px solid var(--line);border-radius:20px;padding:.7rem 1rem}
.ring{width:4.6rem;height:4.6rem;flex:none}.ring circle{fill:none;stroke-width:8}
.ring .tr{stroke:var(--neubg)}.ring .vl{stroke:url(#ringgrad);stroke-linecap:round;transform:rotate(-90deg);transform-origin:50% 50%;transition:stroke-dashoffset .8s ease}
.ring text{font:700 15px var(--font);fill:var(--fg)}
.ringbox p{margin:0}.ringbox .meta{font-size:.84rem}.ringbox .rt{white-space:nowrap}
.newbie{display:flex;gap:.5rem;align-items:flex-start;margin:0;font-size:.86rem;background:var(--card);border:1.5px dashed var(--ctl);border-radius:16px;padding:.6rem .8rem}
.newbie .i{color:var(--acc);margin-top:.15rem}
.reviewbox{background:var(--card);border:1.5px solid var(--line);border-radius:18px;margin:0 0 1.3rem;box-shadow:0 4px 16px rgba(var(--sh),.05)}
.reviewbox>summary{cursor:pointer;list-style:none;display:flex;align-items:center;gap:.5rem;padding:.75rem 1rem;font-weight:700;border-radius:16px}
.reviewbox>summary::-webkit-details-marker{display:none}
.reviewbox>summary>.i:first-child{color:var(--bad)}
.reviewbox .rc{font-size:.8rem;font-weight:750;color:var(--bad);background:var(--badbg);border-radius:999px;padding:0 .55rem}
.reviewbox .chev{margin-left:auto;color:var(--mut);transition:transform .2s}.reviewbox[open] .chev{transform:rotate(90deg)}
.rvbody{padding:0 1rem 1rem}.rvbody>.meta{margin:0 0 .5rem}
#reviewlist{margin:0;padding-left:1.4rem;display:grid;gap:.35rem}#reviewlist li{line-height:1.45}#reviewlist .meta{display:block;font-size:.8rem}
/* lưới thẻ */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(16.5rem,100%),1fr));gap:.9rem}
.topic-h{grid-column:1/-1;display:flex;align-items:center;gap:.6rem;font-size:1.2rem;margin:1.4rem 0 .1rem;letter-spacing:-.01em}
.topic-h:first-child{margin-top:.2rem}
.tico{position:relative;display:inline-grid;place-items:center;width:2.5rem;height:2.5rem;border-radius:42% 58% 55% 45%/50% 45% 55% 50%;background:var(--tt);color:var(--tc);flex:none}
.topic-h .tico::after{content:"";position:absolute;right:-.15rem;top:-.1rem;width:.55rem;height:.55rem;border-radius:50%;background:var(--tb)}
.tico .i{width:1.3rem;height:1.3rem}
.topic-h .meta{font-weight:500}
a.card{position:relative;display:flex;flex-direction:column;gap:.4rem;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:1rem .95rem .85rem;color:var(--fg);text-decoration:none;box-shadow:inset 0 5px 0 var(--tb),0 2px 10px rgba(var(--sh),.12);transition:transform .18s ease,box-shadow .18s ease,border-color .18s}
a.card:hover{transform:translateY(-4px);box-shadow:inset 0 5px 0 var(--tb),0 12px 26px rgba(var(--sh),.24);border-color:var(--tb)}
a.card:hover h3{color:var(--tc)}
a.card:active{transform:translateY(-1px)}
.tchip{display:none}html.searching .tchip{align-self:flex-start;display:inline-flex}
.tchip{align-items:center;gap:.3rem;font-size:.74rem;font-weight:650;color:var(--tc);background:var(--tt);border-radius:999px;padding:.08rem .55rem .08rem .4rem}
a.card h3{font-size:1rem;margin:0;line-height:1.38;color:var(--fg);transition:color .15s}
a.card p{margin:0;font-size:.87rem;color:var(--mut);display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
a.card .snip{font-size:.85rem;color:var(--fg);-webkit-line-clamp:4}
a.card.read{background:var(--card2)}a.card.read h3{color:var(--mut)}
mark{background:var(--mark);color:var(--fg);border-radius:3px;padding:0 .1em}
.badges{display:flex;flex-wrap:wrap;gap:.3rem;margin-top:auto;padding-top:.25rem}
.b{display:inline-flex;align-items:center;gap:.25rem;border:1px solid transparent;border-radius:999px;padding:.05rem .5rem;font-size:.74rem;font-weight:650;line-height:1.5}
.b .i{width:1em;height:1em;stroke-width:2.4}
.lv-co-ban{color:var(--ok);background:var(--okbg)}.lv-trung-binh{color:var(--warn);background:var(--warnbg)}.lv-nang-cao{color:var(--bad);background:var(--badbg)}
.ty{color:var(--neu);background:var(--neubg)}
.tm{color:var(--mut);background:var(--card);border-color:var(--line)}
.rd{color:var(--acc);background:var(--accbg);border-color:var(--acc)}
a.card .rd{position:absolute;top:.8rem;right:.65rem;width:1.75rem;height:1.75rem;padding:0;justify-content:center;border-radius:50%;border-width:1.5px;font-size:0;box-shadow:0 2px 6px rgba(var(--sh),.18)}
a.card .rd::before{width:1rem;height:1rem}
a.card.read h3{padding-right:2.2rem}
a.card{content-visibility:auto;contain-intrinsic-size:auto 11rem}
.ex{color:var(--neu);background:var(--card);border:1px dashed var(--ctl)}
.resline{margin:0 0 .7rem;font-size:.9rem;font-weight:650;color:var(--fg)}
.srank{font-size:.76rem;font-weight:650;color:var(--mut);margin:0}
.refbox{margin-top:1.8rem;border:1px solid var(--line);border-top:5px solid var(--tb);border-radius:18px;background:var(--card)}
.refbox>summary{cursor:pointer;padding:.85rem 1.1rem;font-weight:700;display:flex;flex-wrap:wrap;gap:.3rem .7rem;align-items:center;list-style:none;border-radius:14px}
.refbox>summary::-webkit-details-marker{display:none}
.refbox>summary .meta{font-weight:400;flex-basis:100%}
.refbox>summary .chev{color:var(--tc);transition:transform .2s}.refbox[open]>summary .chev{transform:rotate(90deg)}
.refbox>.grid{padding:0 1.1rem 1.1rem}
.empty{color:var(--mut);font-style:italic}
.empty-state{display:flex;flex-direction:column;align-items:center;text-align:center;gap:.2rem;padding:2rem 1rem;background:var(--card);border:2px dashed var(--line);border-radius:22px;margin-top:1rem}
.empty-state p{margin:0}.empty-state .mascot{width:8rem;height:7.5rem}
.meta{color:var(--mut);font-size:.88rem}.dead{border-bottom:1px dotted var(--mut)}
/* bài đọc */
.lesson{display:grid;grid-template-columns:12.5rem minmax(0,46rem) 13.5rem;grid-template-areas:"list art toc";gap:1.6rem;justify-content:center}
.lesson>article{grid-area:art;min-width:0}.lesson>nav.toc,.lesson>span{grid-area:toc}.lesson>nav.tlist{grid-area:list}
.lesson.solo{grid-template-columns:minmax(0,48rem) 14.5rem;grid-template-areas:"art toc";gap:2.2rem}
html.reading .wrap{grid-template-columns:minmax(0,1fr)}html.reading aside.filters{display:none}
.lhead{position:relative;overflow:hidden;background:var(--tt);border-radius:22px;padding:1.1rem 1.4rem 1.2rem;margin:.2rem 0 1.4rem}
.lhead .wm{position:absolute;right:-.8rem;bottom:-1.6rem;width:9rem;height:9rem;color:var(--tb);opacity:.35;stroke-width:1.3;pointer-events:none}
.lhead::before{content:"";position:absolute;right:7.6rem;top:.9rem;width:.7rem;height:.7rem;border-radius:50%;background:var(--tb);opacity:.35;box-shadow:1.4rem 1.6rem 0 -.1rem var(--tb)}
.crumb{position:relative;z-index:1;font-size:.86rem;margin:0 0 .5rem;color:var(--fg)}.crumb a{color:var(--fg);font-weight:600}
.ltopic{position:relative;z-index:1;display:inline-flex;align-items:center;gap:.45rem;font-size:.85rem;font-weight:700;color:var(--tc);margin:0 0 .2rem}
.ltopic .tico{background:var(--card);width:2rem;height:2rem;border-radius:11px}
.lhead h1{position:relative;z-index:1}
.lhead .badges{position:relative;z-index:1}
.lhead .b.tm,.lhead .b.ex{background:var(--card)}
article{font-size:1.0625rem;line-height:1.75}
article h1{font-size:2.05rem;line-height:1.22;margin:.15rem 0 .55rem;letter-spacing:-.02em}
article .lead{font-size:1.1rem;color:var(--fg);margin:.2rem 0 .8rem}
article h2{font-size:1.5rem;line-height:1.3;margin:2.6rem 0 .7rem;padding-left:.75rem;border-left:5px solid var(--tb);letter-spacing:-.01em}
article h3{font-size:1.2rem;line-height:1.35;margin:1.9rem 0 .45rem}article h4{font-size:1.05rem;margin:1.4rem 0 .35rem}
article h2,article h3,article details,article h4,article .qa{scroll-margin-top:5rem}
article p,article li,article dd{max-width:70ch}article li{margin:.3rem 0}article ul,article ol{padding-left:1.5rem}
article li::marker{color:var(--tc)}
article li>ul,article li>ol{margin:.2rem 0}
article strong{font-weight:680}
article a{text-decoration-color:var(--tb);text-decoration-thickness:2px}
article a:hover{text-decoration-color:currentColor}
code{font:.86em/1.5 var(--mono);background:var(--code);border:1px solid var(--line);border-radius:6px;padding:.05rem .32rem;overflow-wrap:anywhere}
pre{background:var(--code);border:1px solid var(--line);border-radius:14px;padding:.85rem 1rem;overflow:auto;font-size:.9rem;line-height:1.6;box-shadow:inset 4px 0 0 var(--tb)}
pre code{background:none;border:0;padding:0;font-size:inherit}
blockquote{margin:1rem 0;padding:.5rem 1.1rem;border-left:4px solid var(--acc);background:var(--accbg);border-radius:0 14px 14px 0}
.tblwrap{overflow-x:auto;margin:1rem 0;border:1px solid var(--line);border-radius:14px;background:var(--card)}
.tblwrap.tall{max-height:min(75vh,40rem);overflow:auto;overscroll-behavior:contain}
.tblwrap thead th{position:sticky;top:0;z-index:1;box-shadow:inset 0 -1px 0 var(--line)}
pre{background:linear-gradient(to right,var(--code) 40%,transparent) left/1.6rem 100% no-repeat local,linear-gradient(to left,var(--code) 40%,transparent) right/1.6rem 100% no-repeat local,radial-gradient(farthest-side at 0 50%,rgba(var(--sh),.28),transparent) left/.7rem 100% no-repeat scroll,radial-gradient(farthest-side at 100% 50%,rgba(var(--sh),.28),transparent) right/.7rem 100% no-repeat scroll,var(--code)}
:root[data-theme=dark] pre{--sh:255,159,191}
table{border-collapse:collapse;width:100%;font-size:.92rem;line-height:1.55}
th,td{border-bottom:1px solid var(--line);padding:.55rem .7rem;text-align:left;vertical-align:top}
th{background:var(--tt);color:var(--fg);font-weight:700}
tbody tr:nth-child(even) td{background:var(--card2)}tbody tr:last-child td{border-bottom:0}
tbody tr:hover td{background:var(--neubg)}td.r{text-align:right}
hr{border:0;border-top:2px dotted var(--line);margin:2rem 0}
article img{display:block;max-width:100%;height:auto;margin:1rem auto;background:#fff;border:1px solid var(--line);border-radius:12px;padding:.4rem}
figure.diagram{margin:1.2rem 0;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:1rem}
figure.diagram pre.mermaid{background:none;border:0;padding:0;margin:0;text-align:center;box-shadow:none;overflow-x:auto;border-radius:10px}
figure.diagram.wide pre.mermaid{text-align:left;padding-bottom:.4rem}
figure.diagram pre.mermaid:not([data-done]){white-space:pre;text-align:left;font:13px/1.4 var(--mono);color:var(--mut)}
figure.diagram figcaption{display:flex;flex-wrap:wrap;align-items:center;gap:.4rem .8rem;margin-top:.6rem;font-size:.84rem;line-height:1.45;color:var(--mut)}
figure.diagram .cap{flex:1 1 12rem}figure.diagram .dhint{flex-basis:100%;order:-1;font-weight:650;color:var(--fg)}
.zbtn{display:inline-flex;align-items:center;gap:.35rem;font:inherit;font-size:.85rem;font-weight:650;border:1.5px solid var(--ctl);background:var(--card);color:var(--fg);border-radius:999px;padding:.2rem .8rem;cursor:pointer;min-height:2rem}
.zbtn:hover{background:var(--tt)}
/* khung ghi chú */
.callout{--x:var(--case);--xb:var(--casebg);background:var(--xb);border:1px solid color-mix(in srgb,var(--x) 25%,transparent);border-radius:16px;padding:.85rem 1.15rem .9rem;margin:1.3rem 0}
.callout>:last-child{margin-bottom:0}.callout p:first-of-type{margin-top:0}
.co-op{--x:var(--op);--xb:var(--opbg)}.co-pit{--x:var(--pit);--xb:var(--pitbg)}
.co-t{display:flex;align-items:center;gap:.45rem;font-size:.82rem;font-weight:750;text-transform:uppercase;letter-spacing:.06em;color:var(--x);margin:0 0 .35rem!important}
.co-t .i{width:1.25rem;height:1.25rem}.co-t+p{margin-top:.2rem}
html.searching .hero{display:none}
.co-pit h2{border-left:0;padding-left:0;margin:.1rem 0 .5rem;color:var(--x);display:flex;align-items:center;gap:.5rem;font-size:1.3rem}
.co-pit h2 .i{width:1.4rem;height:1.4rem}
.op-tag{font-weight:700;color:var(--op);background:var(--opbg);border-radius:6px;padding:0 .3rem}
/* câu hỏi và thẻ ghi nhớ */
.selfcheck .hint{font-size:.92rem;color:var(--mut);display:flex;flex-wrap:wrap;align-items:center;gap:.4rem}
.openall{font:inherit;font-size:.85rem;font-weight:600;border:1.5px solid var(--ctl);background:var(--card);color:var(--fg);border-radius:999px;padding:.15rem .75rem;cursor:pointer}
.openall:hover{background:var(--tt)}
.gstat{font-size:.85rem;color:var(--mut)}
.grade{display:flex;flex-wrap:wrap;align-items:center;gap:.4rem .5rem;margin:.9rem 0 .2rem;padding-top:.65rem;border-top:1.5px dashed var(--line);font-size:.9rem}
.grade>span{color:var(--fg);font-weight:600;margin-right:.2rem}
.grade button{display:inline-flex;align-items:center;gap:.3rem;font:inherit;font-size:.88rem;font-weight:650;border:1.5px solid var(--ctl);background:var(--card);color:var(--fg);border-radius:999px;padding:.25rem .85rem;cursor:pointer;min-height:2.1rem}
.grade button[aria-pressed=true]::before{content:"✓"}
.grade button[data-g=k][aria-pressed=true]{background:var(--okbg);color:var(--ok);border-color:var(--ok)}
.grade button[data-g=w][aria-pressed=true]{background:var(--badbg);color:var(--bad);border-color:var(--bad)}
.gtag{font-size:.74rem;font-weight:700;border-radius:999px;padding:0 .5rem;line-height:1.6}
.gtag.k{color:var(--ok);background:var(--okbg)}.gtag.w{color:var(--bad);background:var(--badbg)}
.qa{position:relative;background:var(--card);border:1.5px solid var(--line);border-radius:18px;padding:.9rem 1.05rem;margin:1rem 0;box-shadow:5px 5px 0 var(--tt)}
.qa .q{display:flex;gap:.7rem;margin:0 0 .55rem;font-weight:650}
.qn{flex:none;display:inline-grid;place-items:center;width:1.9rem;height:1.9rem;border-radius:10px;background:var(--tt);color:var(--tc);font-size:.88rem;font-weight:800}
details.ans{border:1.5px solid var(--line);border-radius:14px;background:var(--card);margin:.7rem 0}
details.ans>summary{cursor:pointer;padding:.55rem .9rem;font-weight:650;color:var(--tc);list-style:none;display:flex;flex-wrap:wrap;gap:.3rem .55rem;align-items:center;border-radius:12px;transition:background-color .15s}
details.ans>summary:hover{background:var(--tt)}
details.ans>summary::-webkit-details-marker{display:none}
details.ans>summary::before{content:"";width:.5rem;height:.5rem;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:rotate(-45deg);transition:transform .2s;flex:none}
details.ans[open]>summary::before{transform:rotate(45deg)}
details.ans>.ansbody{padding:.3rem 1rem .6rem;border-top:1.5px dashed var(--line)}
.qa details.ans{margin:.2rem 0 0;border-style:dashed;border-color:var(--tb);background:var(--card2)}
.qa details.ans:not([open])>summary::after{content:"Thử trả lời trước → bấm để lật thẻ";font-weight:500;font-size:.82rem;color:var(--mut);margin-left:auto}
.qa details.ans[open]{border-style:solid;background:var(--card)}
.qa details.ans[open]>summary{background:var(--tt);color:var(--fg);border-radius:12px 12px 0 0}
details.sol>summary{color:var(--fg)}
@media (prefers-reduced-motion:no-preference){
 details.ans[open]>.ansbody{animation:flip .38s cubic-bezier(.2,.8,.3,1)}
 @supports (interpolate-size:allow-keywords){:root{interpolate-size:allow-keywords}
  details.ans::details-content{block-size:0;overflow:hidden;transition:block-size .3s ease,content-visibility .3s allow-discrete}
  details.ans[open]::details-content{block-size:auto}}}
@keyframes flip{from{opacity:0;transform:perspective(700px) rotateX(-12deg) translateY(-6px)}to{opacity:1;transform:none}}
/* đánh dấu đã đọc */
.donebox{margin:2.2rem 0 1rem;padding:1rem 1.2rem;border:2px dashed var(--tb);border-radius:18px;background:var(--card)}
.donebox .dq{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:.6rem 1rem}
.donebox p{margin:0;font-weight:650}
.donebox:has(.nextstep:not([hidden])){border-style:solid;background:linear-gradient(135deg,var(--card),var(--tt))}
.nextstep{display:grid;gap:.6rem}
.ns-h{display:flex;align-items:center;gap:.5rem;font-size:1.15rem;font-weight:750!important;color:var(--acc)}
.ns-h .i{width:1.5rem;height:1.5rem}
.ns-topic{display:flex;flex-wrap:wrap;align-items:center;gap:.3rem .7rem;font-size:.86rem;font-weight:600!important;color:var(--fg)}
.tbar{flex:0 0 7rem;height:.45rem;border-radius:999px;background:var(--neubg);overflow:hidden}.tbar>span{display:block;height:100%;background:var(--tc);border-radius:inherit}
a.ns-go{display:flex;align-items:center;justify-content:space-between;gap:.8rem;text-decoration:none;background:var(--acc);color:var(--accfg);border-radius:16px;padding:.75rem 1rem;font-weight:700;line-height:1.35;transition:transform .15s}
a.ns-go:hover{transform:translateY(-2px)}
a.ns-go .k{display:block;font-size:.76rem;font-weight:750;text-transform:uppercase;letter-spacing:.06em}
a.ns-go .i{flex:none;width:1.4rem;height:1.4rem}
.unmark{justify-self:start;font:inherit;font-size:.85rem;background:none;border:0;color:var(--link);text-decoration:underline;text-underline-offset:3px;cursor:pointer;padding:.1rem 0}
.readbtn{display:inline-flex;align-items:center;gap:.45rem;font:inherit;font-size:.95rem;font-weight:700;border:2px solid var(--acc);background:var(--acc);color:var(--accfg);border-radius:999px;padding:.45rem 1.1rem;cursor:pointer;transition:transform .15s}
.readbtn:hover{transform:translateY(-2px)}
.readbtn[aria-pressed=true]{color:var(--acc);background:var(--accbg);border-color:var(--acc)}
.readbtn.pop{animation:pop .5s cubic-bezier(.3,1.6,.5,1)}
@keyframes pop{40%{transform:scale(1.12)}}
.confetti{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:50}
.pathbox{background:var(--accbg);border:1px solid var(--line);border-left:5px solid var(--acc);border-radius:0 14px 14px 0;padding:.6rem .9rem;margin:1.2rem 0}
.src{margin-top:1rem}
/* mục lục bài */
nav.toc{position:sticky;top:4.8rem;align-self:start;font-size:.86rem;line-height:1.45;max-height:calc(100vh - 5.6rem);overflow:auto;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:.9rem .7rem .9rem .9rem;margin-top:.2rem;scrollbar-width:thin}
nav.toc h2{display:flex;align-items:center;gap:.4rem;font-size:.76rem;text-transform:uppercase;letter-spacing:.07em;color:var(--mut);margin:0 0 .5rem}
nav.toc ul{list-style:none;margin:0;padding:0}nav.toc li{margin:.1rem 0}nav.toc li.l3{padding-left:.75rem;font-size:.82rem}
nav.toc a{display:block;color:var(--mut);text-decoration:none;padding:.22rem .5rem;border-radius:8px;transition:background-color .15s,color .15s}
nav.toc a:hover{color:var(--fg);background:var(--card2)}
nav.toc a[aria-current]{color:var(--tc);background:var(--tt);font-weight:700}
nav.tlist{position:sticky;top:4.8rem;align-self:start;font-size:.86rem;line-height:1.4;max-height:calc(100vh - 5.6rem);overflow:auto;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:.9rem .6rem .9rem .8rem;margin-top:.2rem;scrollbar-width:thin}
nav.tlist h2,.sheetsec h3{display:flex;align-items:center;gap:.4rem;font-size:.76rem;text-transform:uppercase;letter-spacing:.07em;color:var(--mut);margin:0 0 .2rem}
.tl-sub{margin:0 0 .5rem;font-size:.8rem;color:var(--tc);font-weight:650}
.tl ol,.sheetsec ul{list-style:none;margin:0;padding:0}
.tl a{display:flex;gap:.45rem;align-items:flex-start;color:var(--fg);text-decoration:none;padding:.3rem .45rem;border-radius:8px}
.tl a:hover{background:var(--card2)}
.tl a[aria-current]{background:var(--tt);font-weight:700;box-shadow:inset 3px 0 0 var(--tc)}
.tl .ck{flex:none;width:1rem;height:1rem;margin-top:.12rem;color:var(--tc);stroke-width:2.6}
.tl .dot{flex:none;width:.7rem;height:.7rem;margin:.3rem .15rem 0;border:2px solid var(--ctl);border-radius:50%}
.tl a.rdd{color:var(--mut)}
.pager{display:grid;grid-template-columns:1fr 1fr;gap:.9rem;margin-top:1.2rem}
.pager a{display:block;text-decoration:none;color:var(--fg);font-weight:650;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:.75rem 1rem;transition:transform .18s,box-shadow .18s}
.pager a:hover{transform:translateY(-3px);box-shadow:0 10px 22px rgba(var(--sh),.1)}
.pager .meta{display:block;font-weight:500}
.pagerinfo{font-size:.85rem;color:var(--mut);margin:2rem 0 0}
/* lộ trình học */
.journey{list-style:none;margin:1.6rem 0 0;padding:0}
.stage{position:relative;padding:0 0 1.6rem 3.9rem}
.stage::before{content:"";position:absolute;left:1.5rem;top:3rem;bottom:0;border-left:3px dashed var(--ctl)}
.stage-no{position:absolute;left:0;top:0;width:3.1rem;height:3.1rem;border-radius:50%;display:grid;place-items:center;background:var(--accbg);color:var(--acc);font-weight:800;border:3px solid var(--bg);box-shadow:0 0 0 2px var(--acc)}
.stage.cleared .stage-no{background:var(--acc);color:var(--accfg);box-shadow:0 0 0 2px var(--acc)}
.stage-card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:1rem 1.15rem;box-shadow:0 4px 16px rgba(var(--sh),.05)}
.stage-card h2{border:0;padding:0;margin:0;font-size:1.25rem}
.stage-top{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:.2rem .8rem}
.stage-prog{font-size:.82rem;font-weight:700;color:var(--acc);background:var(--accbg);border-radius:999px;padding:.05rem .6rem}
.stage.cleared .stage-prog{color:var(--accfg);background:var(--acc)}
.stage-card>p{margin:.3rem 0}
ol.path{list-style:none;margin:.7rem 0 0;padding:0}
ol.path li{position:relative;display:flex;flex-wrap:wrap;align-items:center;gap:.25rem .6rem;padding:.5rem .6rem .5rem 2.6rem;margin:.15rem 0;border-radius:14px;max-width:none;line-height:1.5;transition:background-color .15s}
ol.path li:hover{background:var(--card2)}
ol.path li>a{font-weight:650}
.cp{position:absolute;left:.55rem;top:.55rem;width:1.55rem;height:1.55rem;border-radius:50%;border:2px solid var(--tb);background:var(--card);display:grid;place-items:center;font-size:.72rem;font-weight:800;color:var(--tc)}
.cp .i{display:none;width:.95rem;height:.95rem;stroke-width:3}
li.done .cp{background:var(--acc);border-color:var(--acc);color:var(--accfg)}li.done .cp .i{display:block}li.done .cp .n{display:none}
ol.path li.done>a{color:var(--mut)}
ol.path li.here{background:var(--tt);box-shadow:inset 0 0 0 2px var(--tb)}
.here-tag{font-size:.74rem;font-weight:750;color:var(--accfg);background:var(--acc);border-radius:999px;padding:.05rem .55rem}
@media (prefers-reduced-motion:no-preference){li.here .cp{animation:pulse 1.8s ease-in-out infinite}}
@keyframes pulse{50%{box-shadow:0 0 0 6px color-mix(in srgb,var(--tb) 45%,transparent)}}
ol.path .badges{display:inline-flex;margin:0;padding:0}
.finish{padding-bottom:0}.finish::before{display:none}
.finish .stage-no{background:var(--warnbg);color:var(--warn);box-shadow:0 0 0 2px var(--warn)}
.finish .stage-card{display:flex;align-items:center;gap:.8rem;min-height:3.1rem;font-weight:650}.finish .mascot{width:5.5rem;height:5.2rem}
/* giới thiệu, chân trang */
.about dt{font-weight:700;margin-top:.8rem}.about dd{margin:.15rem 0 0 1rem}
footer{max-width:78rem;margin:0 auto;padding:1.2rem 1rem 2rem;color:var(--mut);font-size:.82rem;border-top:1px solid var(--line)}
/* nút, hộp thoại, nút nổi, thông báo */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:.35rem;font:inherit;font-size:.9rem;font-weight:650;border:1.5px solid var(--ctl);background:var(--card);color:var(--fg);border-radius:999px;padding:.4rem 1rem;cursor:pointer;text-decoration:none;min-height:2.4rem}
.btn:hover{background:var(--neubg)}.btn.pri,.fsee{background:var(--acc);border-color:var(--acc);color:var(--accfg)}.btn.pri:hover{background:var(--acc);filter:brightness(1.08)}
.btn.ghost{border-color:transparent;background:transparent;color:var(--link)}
.xfer{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:1rem 1.1rem .4rem;margin:1rem 0;font-size:.95rem}
.xfer label:not(.btn){display:block;font-weight:650;font-size:.9rem}
.xrow{display:flex;flex-wrap:wrap;gap:.5rem;margin:.35rem 0 .9rem}
.xrow input{flex:1 1 14rem;font:inherit;font-size:.9rem;padding:.42rem .75rem;border:1.5px solid var(--ctl);border-radius:12px;background:var(--card);color:var(--fg);min-width:0}
#x-pick:focus-visible+label{outline:3px solid var(--focus);outline-offset:2px}
.fab{position:fixed;right:max(1rem,env(safe-area-inset-right));bottom:max(1rem,env(safe-area-inset-bottom));z-index:35;display:flex;gap:.5rem}
.fab button{min-width:2.9rem;min-height:2.9rem;display:inline-flex;align-items:center;justify-content:center;gap:.4rem;font:inherit;font-weight:700;font-size:.92rem;background:var(--card);color:var(--fg);border:1.5px solid var(--ctl);border-radius:999px;padding:.5rem 1rem;box-shadow:0 6px 18px rgba(var(--sh),.22);cursor:pointer}
.fab #fabtop{padding:.5rem}.i.up{transform:rotate(-90deg)}
html:not(.reading) .fab{display:none}html.reading main{padding-bottom:5rem}
dialog{color:var(--fg);background:var(--card);border:1px solid var(--line);border-radius:20px;padding:0;box-shadow:0 20px 60px rgba(0,0,0,.35);max-width:min(40rem,calc(100vw - 2rem));max-height:calc(100vh - 2rem)}
dialog::backdrop{background:rgba(29,18,25,.55)}
.dhead{position:sticky;top:0;z-index:1;display:flex;flex-wrap:wrap;align-items:center;gap:.5rem;padding:.7rem .9rem .7rem 1.1rem;border-bottom:1px solid var(--line);background:var(--card)}
.dhead h2{margin:0 auto 0 0;font-size:1.05rem;line-height:1.35}
.dclose,.ztools button{font:inherit;font-size:.88rem;font-weight:650;border:1.5px solid var(--ctl);background:var(--card);color:var(--fg);border-radius:999px;padding:.3rem .85rem;cursor:pointer;min-height:2.3rem;min-width:2.3rem}
.dclose:hover,.ztools button:hover{background:var(--neubg)}.ztools{display:flex;gap:.3rem}
.dbody{padding:1rem 1.1rem}.dbody>p{margin:0 0 1rem;line-height:1.6}
.dact{display:flex;flex-wrap:wrap;gap:.5rem}
dialog.sheet{width:min(30rem,calc(100vw - 2rem));max-height:min(82vh,46rem)}
.sheetsec+.sheetsec{margin-top:1.1rem;padding-top:.9rem;border-top:1px dashed var(--line)}
.sheetsec a{display:block;color:var(--fg);text-decoration:none;padding:.45rem .55rem;border-radius:10px;line-height:1.4}
.sheetsec li.l3 a{padding-left:1.4rem;font-size:.92rem;color:var(--mut)}
.sheetsec a:hover{background:var(--card2)}.sheetsec a[aria-current]{background:var(--tt);color:var(--fg);font-weight:700;box-shadow:inset 3px 0 0 var(--tc)}
dialog.zoom{width:calc(100vw - 2rem);height:calc(100vh - 2rem);max-width:none}
dialog.zoom[open]{display:flex;flex-direction:column}
.zbody{flex:1;overflow:auto;padding:1rem;background:var(--card)}.zbody svg{display:block;margin:0 auto;max-width:none!important;height:auto}
.toast{position:fixed;left:50%;bottom:1.2rem;transform:translateX(-50%);z-index:70;display:flex;align-items:center;gap:.6rem;width:max-content;max-width:min(36rem,calc(100vw - 2rem));background:var(--fg);color:var(--bg);border-radius:14px;padding:.7rem .7rem .7rem 1rem;box-shadow:0 10px 30px rgba(0,0,0,.3);font-size:.92rem;line-height:1.45}
.toast.err{background:var(--badbg);color:var(--bad);border:1.5px solid var(--bad)}
.tclose{flex:none;background:none;border:0;color:inherit;font-size:1.35rem;line-height:1;cursor:pointer;padding:.15rem .4rem;border-radius:8px}
.fhead,.ffoot{display:none}
html.filtering .hero{display:none}
html:not(.js) .lesson-view{border-top:3px solid var(--line);padding-top:1rem;margin-top:2rem}
html:not(.js) :is(aside.filters,.search,#theme,.openall,.reviewbox,.hero>div>.meta){display:none}
html:not(.js) .wrap{grid-template-columns:minmax(0,1fr)}
html:not(.js) .lesson{grid-template-columns:minmax(0,48rem) 14.5rem;grid-template-areas:"art toc"}
html:not(.js) figure.diagram pre.mermaid::before{content:"Sơ đồ (cần bật JavaScript để vẽ). Mã nguồn Mermaid:";display:block;font:650 .85rem/1.5 var(--font);color:var(--fg);margin-bottom:.4rem}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) pre{--sh:255,159,191}}
html.js .lesson-view:not(.on){display:none}html.js.reading #home{display:none}
@media (max-width:1179px){.lesson,.lesson.solo{grid-template-columns:minmax(0,48rem);grid-template-areas:"art"}nav.toc,nav.tlist{display:none}}
@media (min-width:1180px){.fab #fabtoc{display:none}}
@media (max-width:1100px) and (min-width:801px){
 .hero{grid-template-columns:minmax(0,1fr)}
 .hero>.mascot{display:block;position:absolute;right:.6rem;top:.5rem;width:7.5rem;height:7rem;margin:0}
 .hero .hello,.hero h1,.hero .lead{padding-right:7.5rem}
 .side{flex-direction:row;flex-wrap:wrap;align-items:stretch}.side>*{flex:1 1 0}.side>.newbie{flex-basis:100%}
}
@media (max-width:800px){
 .wrap{grid-template-columns:1fr;gap:.5rem}
 .bar{position:static;gap:.45rem .5rem;padding:.55rem .8rem}.brand{flex-basis:100%;margin-right:0}.search{flex-basis:100%;max-width:none}
 .navs{width:100%}.nav,.bar button{font-size:.85rem;padding:.28rem .65rem}
 aside.filters{position:static;max-height:none;padding:.7rem 0 0;overflow:visible}
 html.js .ftoggle{display:flex;width:100%;align-items:center;gap:.45rem;font:inherit;font-weight:700;color:var(--fg);background:var(--card);border:1.5px solid var(--ctl);border-radius:14px;padding:.6rem .9rem;cursor:pointer}
 .ftoggle .chev{margin-left:auto;transition:transform .2s}.ftoggle[aria-expanded=true] .chev{transform:rotate(90deg)}
 .ftoggle .on{font-size:.78rem;font-weight:700;color:var(--accfg);background:var(--acc);border-radius:999px;padding:0 .5rem}
 .fbody{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:.8rem;margin:.5rem 0 0}
 html.js aside.filters .fbody{display:none}
 html.js aside.filters.open .fbody{display:block;position:fixed;left:0;right:0;bottom:0;z-index:61;max-height:86vh;overflow:auto;overscroll-behavior:contain;margin:0;border-radius:22px 22px 0 0;padding:0 1rem;box-shadow:0 -10px 40px rgba(0,0,0,.3)}
 .fback{position:fixed;inset:0;z-index:60;background:rgba(29,18,25,.55)}
 aside.filters.open .fhead{display:flex;position:sticky;top:0;z-index:1;align-items:center;justify-content:space-between;background:var(--card);padding:.8rem 0 .6rem;margin-bottom:.7rem;border-bottom:1px solid var(--line)}
 .fhead h2{margin:0;font-size:1.05rem}.fclose{font:inherit;font-weight:650;border:1.5px solid var(--ctl);background:var(--card);color:var(--fg);border-radius:999px;padding:.3rem .9rem;min-height:2.4rem;cursor:pointer}
 aside.filters.open .ffoot{display:flex;position:sticky;bottom:0;align-items:center;justify-content:space-between;gap:.6rem;background:var(--card);padding:.7rem 0 max(.8rem,env(safe-area-inset-bottom));margin-top:.6rem;border-top:1px solid var(--line)}
 aside.filters.open #reset{display:none}
 .fsee{font:inherit;font-weight:700;border:2px solid var(--acc);border-radius:999px;padding:.5rem 1.2rem;min-height:2.75rem;cursor:pointer}
 html.drawer{overflow:hidden}
 dialog.sheet{margin:auto 0 0;width:100%;max-width:100%;max-height:85vh;border-radius:20px 20px 0 0}
 #cnt{margin:.5rem 0 0}
 html.reading aside.filters{display:none}
 main{padding-top:.6rem}
 .hero{grid-template-columns:1fr;padding:1.1rem;border-radius:20px}.hero h1{font-size:1.6rem}
 .hero>div>.meta,.hero .stats,.ringbox .meta{display:none}.hero{gap:.8rem}.ring{width:3.4rem;height:3.4rem}.ringbox{padding:.5rem .8rem}a.next{padding:.8rem .9rem}
 .hero>.mascot{display:block;position:absolute;right:.4rem;top:.4rem;width:5.2rem;height:5rem;margin:0;opacity:.95}.hero .hello,.hero h1{padding-right:4.6rem}
 article h1{font-size:1.55rem}article h2{font-size:1.3rem}article{font-size:1.02rem}
 .lhead{padding:.9rem 1rem 1rem;border-radius:18px}
 .stage{padding-left:3.2rem}.stage-no{width:2.6rem;height:2.6rem;font-size:.9rem}.stage::before{left:1.25rem;top:2.6rem}
 .pager{grid-template-columns:1fr}
 .qa details.ans:not([open])>summary::after{margin-left:0;flex-basis:100%}
}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
@media print{.bar,aside,nav.toc,nav.tlist,.pager,.openall,.donebox,.readprog,.confetti,.fab,dialog,.toast,.grade,.zbtn,.reviewbox{display:none!important}details.ans .ansbody{display:block}a.card,.qa{box-shadow:none}}
"""

JS = r"""
(function(){
var D=document,R=D.documentElement;R.classList.add('js');
var $=function(s,el){return (el||D).querySelector(s);},$$=function(s,el){return [].slice.call((el||D).querySelectorAll(s));};
/* localStorage: set trả false khi đầy hoặc bị chặn, để không báo thành công giả (UX-16) */
var store={get:function(k){try{return localStorage.getItem(k);}catch(e){return null;}},set:function(k,v){try{localStorage.setItem(k,v);return true;}catch(e){return false;}}};
var MM=/*MM*/,CONF=/*CONF*/;
function calm(){return matchMedia('(prefers-reduced-motion: reduce)').matches;}
function el(tag,cls,text){var e=D.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e;}
function icon(name,cls){var s=D.createElementNS('http://www.w3.org/2000/svg','svg'),u=D.createElementNS('http://www.w3.org/2000/svg','use');s.setAttribute('class',cls||'i');s.setAttribute('aria-hidden','true');u.setAttribute('href','#i-'+name);s.appendChild(u);return s;}
/*PARSE*/
/* mã chuyển tiến độ: "QL1." + base64url(deflate-raw(JSON)) hoặc "QL0." + base64url(JSON). Chỉ JSON.parse, không bao giờ chạy mã;
   mọi trường được kiểm kiểu, độ dài, mẫu id; id lạ bị bỏ và đếm; giới hạn cỡ cả trước và sau giải nén */
var QLP=(function(){
 var ID=/^[a-z0-9][a-z0-9.-]{0,150}$/,MAXCODE=20000,MAXJSON=200000,MAXIDS=3000,MAXQ=400;
 function fail(m){var e=new Error(m);e.ql=1;throw e;}
 function own(o,k){return Object.prototype.hasOwnProperty.call(o,k);}
 function isObj(o){return o!==null&&typeof o==='object'&&!Array.isArray(o);}
 function ok(id,known){return typeof id==='string'&&ID.test(id)&&(!known||own(known,id));}
 function ids(a,known,sk){if(a===undefined)return [];if(!Array.isArray(a))fail('danh sách bài không đúng dạng');if(a.length>MAXIDS)fail('quá nhiều mục');
  var out=[],seen=Object.create(null);a.forEach(function(x){if(!ok(x,known)){sk.n++;return;}if(!seen[x]){seen[x]=1;out.push(x);}});return out;}
 function qmap(m,known,sk){var out=Object.create(null);if(m===undefined)return out;if(!isObj(m))fail('danh sách câu không đúng dạng');var ks=Object.keys(m);if(ks.length>MAXIDS)fail('quá nhiều mục');
  ks.forEach(function(k){var v=m[k];if(!ok(k,known)||!Array.isArray(v)||v.length>MAXQ){sk.n++;return;}var ns=[];
   v.forEach(function(n){if(typeof n==='number'&&n%1===0&&n>=0&&n<1000&&ns.indexOf(n)<0)ns.push(n);else sk.n++;});if(ns.length)out[k]=ns.sort(function(a,b){return a-b;});});return out;}
 /*IQF*/function validate(o,known){if(!isObj(o))fail('dữ liệu không phải đối tượng');if(o.v!==1)fail('phiên bản dữ liệu không hỗ trợ');
  if(own(o,'app')&&o.app!=='qa-learning-notes')fail('file không phải tiến độ của trang này');
  var sk={n:0},r=ids(o.r,known,sk),w=qmap(o.w,known,sk),k=qmap(o.k,known,sk);
  Object.keys(w).forEach(function(id){if(k[id]){k[id]=k[id].filter(function(n){return w[id].indexOf(n)<0;});if(!k[id].length)delete k[id];}});
  /*IQV*/return {r:r,w:w,k:k,skipped:sk.n/*IQR*/};}
 function parseJSON(t){if(typeof t!=='string')fail('dữ liệu không đúng dạng');if(t.length>MAXJSON)fail('dữ liệu quá lớn');try{return JSON.parse(t);}catch(e){return fail('dữ liệu hỏng, không đọc được');}}
 function b64e(b){var s='';for(var i=0;i<b.length;i+=0x8000)s+=String.fromCharCode.apply(null,b.subarray(i,i+0x8000));return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');}
 function b64d(s){var b;try{b=atob(s.replace(/-/g,'+').replace(/_/g,'/'));}catch(e){fail('mã hỏng');}var u=new Uint8Array(b.length);for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u;}
 function pipe(bytes,ts,limit){var rd=new Blob([bytes]).stream().pipeThrough(ts).getReader(),parts=[],n=0;
  function pump(){return rd.read().then(function(x){if(x.done){var o=new Uint8Array(n),p=0;parts.forEach(function(c){o.set(c,p);p+=c.length;});return o;}
   n+=x.value.length;if(limit&&n>limit){rd.cancel().catch(function(){});fail('dữ liệu quá lớn');}parts.push(x.value);return pump();});}
  return pump();}
 function clean(s){if(typeof s!=='string'||!s.trim())fail('chưa có mã');s=s.trim();var m=s.indexOf('#import=');if(m>=0)s=s.slice(m+8);
  if(s.length>MAXCODE)fail('mã quá dài');if(s.indexOf('%')>=0){try{s=decodeURIComponent(s);}catch(e){fail('mã hỏng');}}
  if(!/^QL[01]\.[A-Za-z0-9_-]+$/.test(s))fail('mã không đúng dạng');return s;}
 function decode(code,known){return Promise.resolve().then(function(){var c=clean(code),raw=b64d(c.slice(4));
   if(c.charAt(2)==='0'){if(raw.length>MAXJSON)fail('dữ liệu quá lớn');return raw;}
   if(typeof DecompressionStream==='undefined')fail('trình duyệt này không giải nén được mã, hãy dùng file JSON');
   return pipe(raw,new DecompressionStream('deflate-raw'),MAXJSON).catch(function(e){if(e&&e.ql)throw e;fail('mã hỏng, không giải nén được');});})
  .then(function(b){var t;try{t=new TextDecoder('utf-8',{fatal:true}).decode(b);}catch(e){fail('mã hỏng');}return validate(parseJSON(t),known);});}
 function encode(d){var b=new TextEncoder().encode(JSON.stringify({v:1,r:d.r,w:d.w,k:d.k/*IQE*/}));
  if(typeof CompressionStream==='undefined')return Promise.resolve('QL0.'+b64e(b));
  return pipe(b,new CompressionStream('deflate-raw'),0).then(function(z){return 'QL1.'+b64e(z);});}
 return {validate:validate,parseJSON:parseJSON,decode:decode,encode:encode/*IQP*/};
})();
/*ENDPARSE*/
/* thông báo nổi */
var toastEl=$('#toast'),toastT=0,live=$('#live');
function toast(msg,err){$('.tt',toastEl).textContent=msg;toastEl.classList.toggle('err',!!err);toastEl.hidden=false;clearTimeout(toastT);toastT=setTimeout(function(){toastEl.hidden=true;},err?12000:6000);}
$('.tclose',toastEl).addEventListener('click',function(){toastEl.hidden=true;});
var FAIL='Không lưu được tiến độ: bộ nhớ của trình duyệt đầy hoặc bị chặn (ví dụ chế độ riêng tư). Thay đổi này chưa được lưu.';
/* giao diện sáng / tối */
var themeBtn=$('#theme'),modes=['auto','light','dark'],names={auto:'Theo máy',light:'Sáng',dark:'Tối'};
function applyTheme(m){if(m==='auto'){R.removeAttribute('data-theme');}else{R.setAttribute('data-theme',m);}themeBtn.dataset.mode=m;$('.t',themeBtn).textContent=names[m];themeBtn.setAttribute('aria-label','Đổi giao diện, đang dùng: '+names[m]);}
var mode=store.get('ql-theme')||'auto';if(modes.indexOf(mode)<0)mode='auto';applyTheme(mode);
themeBtn.addEventListener('click',function(){mode=modes[(modes.indexOf(mode)+1)%3];store.set('ql-theme',mode);applyTheme(mode);rerenderDiagrams();});
function isDark(){var t=R.getAttribute('data-theme');return t?t==='dark':matchMedia('(prefers-color-scheme: dark)').matches;}
/* lời chào theo giờ trong ngày */
var hello=$('#hello .t');if(hello){var hr=new Date().getHours();hello.textContent=(hr<5?'Khuya rồi, học nhẹ thôi nhé':hr<11?'Chào buổi sáng':hr<13?'Chào buổi trưa':hr<18?'Chào buổi chiều':'Chào buổi tối')+'! Hôm nay mình học gì?';}
/* chuẩn hóa tìm kiếm: bỏ dấu, giữ độ dài để vị trí khớp trùng với văn bản gốc */
var cache={};function nc(c){var v=cache[c];if(v===undefined){v=c.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/đ/g,'d');v=v.length===1?v:(v.charAt(0)||' ');cache[c]=v;}return v;}
function norm(s){var o='';for(var i=0;i<s.length;i++){o+=nc(s.charAt(i));}return o;}
var cards=$$('a.card'),views={},known=Object.create(null);$$('.lesson-view').forEach(function(v){views[v.id.slice(2)]=v;});cards.forEach(function(c){known[c.dataset.id]=1;});
/* văn bản để tìm: ô bảng ngăn bằng " · ", khối ngăn bằng dấu cách, không có dấu cách thừa trước dấu câu (UX-12b) */
function plain(v){if(!v)return '';var a=$('article',v).cloneNode(true);$$('.crumb,.ltopic,.badges,.pager,.pagerinfo,.pathbox,.src,.hint,.donebox,figcaption,.grade,.gtag,.qn',a).forEach(function(e){e.parentNode.removeChild(e);});
 $$('td,th',a).forEach(function(e){e.append(e.nextElementSibling?' · ':' ');});$$('p,li,h1,h2,h3,h4,h5,h6,pre,div,dt,dd,summary,tr,blockquote,figure,section,br',a).forEach(function(e){e.after(' ');});
 return a.textContent.replace(/\s+/g,' ').replace(/\s+([.,:;!?)])/g,'$1').trim();}
function low(s){return s.normalize('NFC').toLowerCase();}
/* chỉ mục tìm kiếm dựng lười ở lần tìm đầu tiên, để trang mở nhanh hơn (UX-19) */
var idx=cards.map(function(c,k){return {c:c,k:k,title:norm(c.dataset.title),tlow:low(c.dataset.title),p:$('p',c)};}),built=false;
function ensureIdx(){if(built)return;built=true;idx.forEach(function(it){var v=views[it.c.dataset.id],body=plain(v),hs=v?$$('h2,h3,h4',$('article',v)).map(function(h){return h.textContent;}).join('\n'):'';
 it.raw=body;it.body=norm(body);it.blow=low(body);it.heads=norm(hs);it.hlow=low(hs);});}
var q=$('#q'),cnt=$('#cnt'),sel={topic:[],level:[],type:[],read:[]},refbox=$('#refbox'),refUser=false,lastQ='';
if(refbox)$('summary',refbox).addEventListener('click',function(){refUser=!refbox.open;});
/* tiến độ: bài đã đọc (ql-read) và câu tự chấm (ql-grade) chỉ lưu trong trình duyệt này */
var readSet={};try{(JSON.parse(store.get('ql-read')||'[]')||[]).forEach(function(k){if(typeof k==='string')readSet[k]=1;});}catch(e){}
var grades={w:{},k:{}};try{var g0=QLP.validate(QLP.parseJSON(store.get('ql-grade')||'{"v":1}'),null);grades={w:g0.w,k:g0.k};}catch(e){}
function saveRead(){return store.set('ql-read',JSON.stringify(Object.keys(readSet)));}
function saveGrades(){return store.set('ql-grade',JSON.stringify({v:1,w:grades.w,k:grades.k}));}
function gradeOf(lid,n){return grades.w[lid]&&grades.w[lid].indexOf(n)>=0?'w':grades.k[lid]&&grades.k[lid].indexOf(n)>=0?'k':'';}
function putGrade(lid,n,g){['w','k'].forEach(function(x){var a=grades[x][lid];if(a){a=a.filter(function(m){return m!==n;});if(a.length)grades[x][lid]=a;else delete grades[x][lid];}});
 if(g){(grades[g][lid]=grades[g][lid]||[]).push(n);grades[g][lid].sort(function(a,b){return a-b;});}}
function nRead(){return cards.filter(function(c){return readSet[c.dataset.id];}).length;}
var total=cards.length,ringC=2*Math.PI*34;
function nextPath(){var first=null,done=0,all=$$('ol.path a');all.forEach(function(a){if(readSet[a.dataset.path])done++;else if(!first)first=a;});return {all:all,first:first,done:done};}
function paintNext(){var P=nextPath(),n=$('#nextcard'),pn=$('#pathnext'),nb=$('#newbie');
 if(n&&P.all.length){if(P.first){var li=P.first.closest('li');n.href='#'+P.first.dataset.path;n.dataset.topic=li.dataset.topic;$('.k .t',n).textContent=P.done?'Học tiếp':'Bắt đầu học';$('.ntop',n).textContent=li.dataset.tl;$('.nt',n).textContent=P.first.textContent;
   $('.ns',n).textContent='Lộ trình: bài '+(P.done+1)+'/'+P.all.length;}
  else{n.href='#lo-trinh';n.removeAttribute('data-topic');$('.k .t',n).textContent='Hoàn thành lộ trình';$('.ntop',n).textContent='';$('.nt',n).textContent='Bạn đã đọc hết '+P.all.length+' bài của lộ trình';$('.ns',n).textContent='Ôn lại bằng bộ câu hỏi ôn tập nhé.';}}
 if(nb)nb.hidden=nRead()>0;
 if(pn&&P.all.length){pn.hidden=false;pn.textContent='';if(!P.first){pn.textContent='Bạn đã đọc hết '+P.all.length+' bài của lộ trình.';}
  else{pn.appendChild(D.createTextNode('Học tiếp: '));var a=el('a',null,P.first.textContent);a.href='#'+P.first.dataset.path;pn.appendChild(a);pn.appendChild(D.createTextNode(' (đã đọc '+P.done+'/'+P.all.length+' bài của lộ trình)'));}}
 $$('ol.path li').forEach(function(li){var h=P.first&&$('a',li)===P.first;li.classList.toggle('here',!!h);$('.here-tag',li).hidden=!h;});
 $$('.stage[data-stage]').forEach(function(s){var ls=$$('ol.path a',s),d=ls.filter(function(a){return readSet[a.dataset.path];}).length;$('.stage-prog',s).textContent=d+'/'+ls.length+' bài';s.classList.toggle('cleared',d===ls.length);});}
function readTxt(){return 'Đã đọc '+nRead()+'/'+total+' bài';}
function paintRead(){var n=0;cards.forEach(function(c){var r=!!readSet[c.dataset.id];if(r)n++;c.classList.toggle('read',r);var b=$('.rd',c);if(b)b.hidden=!r;});
 $$('ol.path li').forEach(function(li){var r=!!readSet[$('a',li).dataset.path];li.classList.toggle('done',r);$('.rd',li).hidden=!r;});
 paintNext();
 $$('.readbtn').forEach(function(b){var r=!!readSet[b.dataset.id];b.setAttribute('aria-pressed',r);$('.t',b).textContent=r?'Đã đọc (bấm để bỏ)':'Đánh dấu đã đọc';});
 var txt=readTxt();$('#readcnt').textContent=txt;var pb=$('#pbar');pb.setAttribute('aria-valuenow',n);pb.setAttribute('aria-valuetext',txt);$('span',pb).style.width=(total?100*n/total:0)+'%';
 var rb=$('#ringbox');if(rb){rb.hidden=false;var vl=$('.vl',rb);vl.setAttribute('stroke-dasharray',ringC.toFixed(1));vl.setAttribute('stroke-dashoffset',(ringC*(1-(total?n/total:0))).toFixed(1));$('text',rb).textContent=Math.round(total?100*n/total:0)+'%';
  $('svg',rb).setAttribute('aria-label',txt);$('.rt',rb).textContent=txt;}
 var u=$('.chip[data-v=unread] .n'),d=$('.chip[data-v=read] .n');if(u)u.textContent=total-n;if(d)d.textContent=n;
 if(cur){paintDone(cur);paintTl(cur);}}
/* ăn mừng nhỏ khi đánh dấu đã đọc: canvas phủ trên trang, không nhận chuột, không lấy focus, dưới 1 giây */
function celebrate(btn){btn.classList.remove('pop');void btn.offsetWidth;btn.classList.add('pop');if(calm())return;
 var cv=D.createElement('canvas'),W=innerWidth,H=innerHeight,dpr=Math.min(2,window.devicePixelRatio||1);cv.className='confetti';cv.setAttribute('aria-hidden','true');cv.width=W*dpr;cv.height=H*dpr;D.body.appendChild(cv);
 var x=cv.getContext('2d');if(!x){cv.remove();return;}x.scale(dpr,dpr);var r=btn.getBoundingClientRect(),ox=r.left+r.width/2,oy=r.top+r.height/2,ps=[];
 for(var i=0;i<54;i++){var a=-Math.PI/2+(Math.random()-.5)*Math.PI*1.2,s=5+Math.random()*7;ps.push({x:ox,y:oy,vx:Math.cos(a)*s,vy:Math.sin(a)*s,r:3+Math.random()*3.5,c:CONF[i%CONF.length],a:Math.random()*6,va:(Math.random()-.5)*.5,k:i%3});}
 var t0=0,dur=850;function f(t){if(!t0)t0=t;var k=(t-t0)/dur;x.clearRect(0,0,W,H);if(k>=1){cv.remove();return;}x.globalAlpha=1-k*k;
  ps.forEach(function(p){p.vy+=.28;p.vx*=.98;p.x+=p.vx;p.y+=p.vy;p.a+=p.va;x.save();x.translate(p.x,p.y);x.rotate(p.a);x.fillStyle=p.c;
   if(p.k===0){x.fillRect(-p.r,-p.r/2.5,p.r*2,p.r/1.25);}else if(p.k===1){x.beginPath();x.arc(0,0,p.r*.8,0,6.283);x.fill();}
   else{var h=p.r*1.1;x.beginPath();x.moveTo(0,h*.35);x.bezierCurveTo(0,-h*.1,-h,-h*.1,-h,h*.35);x.bezierCurveTo(-h,h*.8,0,h*1.1,0,h*1.4);x.bezierCurveTo(0,h*1.1,h,h*.8,h,h*.35);x.bezierCurveTo(h,-h*.1,0,-h*.1,0,h*.35);x.fill();}x.restore();});
  requestAnimationFrame(f);}requestAnimationFrame(f);}
function toggleRead(id,btn){var on=!readSet[id];if(on)readSet[id]=1;else delete readSet[id];
 if(!saveRead()){if(on)delete readSet[id];else readSet[id]=1;live.textContent=FAIL;toast(FAIL,true);return;}
 if(on&&btn)celebrate(btn);
 paintRead();apply();live.textContent=(on?'Đã đánh dấu đã đọc. ':'Đã bỏ dấu đã đọc. ')+readTxt();
 var v=views[id];if(v){var f=on?($('.ns-go',v)||$('.unmark',v)):$('.readbtn',v);if(f)f.focus({preventScroll:true});}}
$$('.readbtn').forEach(function(b){b.hidden=false;b.addEventListener('click',function(){toggleRead(b.dataset.id,b);});});
$('#fg-read-box').hidden=false;
/* thứ tự đọc: theo chip lọc nếu đang lọc; bài trong lộ trình theo lộ trình; còn lại theo thứ tự chủ đề. Một "bài tiếp theo" duy nhất (UX-10) */
function idxOf(list,id){for(var i=0;i<list.length;i++){if(list[i].id===id)return i;}return -1;}
function seqFor(lid){var filt=filtering(),list=null,path=false,map=function(c){return {id:c.dataset.id,title:c.dataset.title};};
 if(filt){list=cards.filter(chipOk).map(map);if(idxOf(list,lid)<0)filt=false;}
 if(!filt){var pa=$$('ol.path a').map(function(a){return {id:a.dataset.path,title:a.textContent};});if(idxOf(pa,lid)>=0){list=pa;path=true;}else list=cards.map(map);}
 return {list:list,k:idxOf(list,lid),path:path,filt:filt};}
/* hộp cuối bài: chưa đọc thì mời đánh dấu; đã đọc thì thẻ "Xong x/y" + tiến độ chủ đề + "Tiếp theo" (cải tiến 1) */
function paintDone(v){var box=$('.donebox',v),rb=box&&$('.readbtn',box);if(!rb)return;var id=rb.dataset.id,r=!!readSet[id],ns=$('.nextstep',box);
 $('.dq',box).hidden=r;ns.hidden=!r;ns.textContent='';if(!r)return;
 var S=seqFor(id),P=nextPath(),h=el('p','ns-h');h.appendChild(icon('checkc'));
 h.appendChild(D.createTextNode(S.path?'Xong '+P.done+'/'+P.all.length+' bài của lộ trình!':'Xong bài này! '+readTxt()+'.'));ns.appendChild(h);
 var tc=cards.filter(function(c){return c.dataset.topic===v.dataset.topic;}),td=tc.filter(function(c){return readSet[c.dataset.id];}).length;
 if(tc.length){var tp=el('p','ns-topic',($('.ltopic',v)||{}).textContent+': đã đọc '+td+'/'+tc.length+' bài'),bar=el('span','tbar'),fill=el('span');bar.setAttribute('aria-hidden','true');fill.style.width=Math.round(100*td/tc.length)+'%';bar.appendChild(fill);tp.appendChild(bar);ns.appendChild(tp);}
 var nx=S.list[S.k+1];
 if(nx){var a=el('a','ns-go'),t=el('span');a.href='#'+nx.id;t.appendChild(el('span','k',S.path?'Tiếp theo trong lộ trình':'Bài tiếp theo'));t.appendChild(D.createTextNode(nx.title));a.appendChild(t);a.appendChild(icon('arrow'));ns.appendChild(a);}
 else ns.appendChild(el('p',null,S.path?'Bạn đã đi hết lộ trình. Ôn lại bằng bộ câu hỏi ôn tập nhé!':'Đây là bài cuối của danh sách.'));
 var u=el('button','unmark','Bỏ đánh dấu đã đọc');u.type='button';u.addEventListener('click',function(){toggleRead(id,null);});ns.appendChild(u);}
/* "Bài trong chủ đề": cột trái khi đọc trên màn hình rộng, và trong bảng "Mục lục" trên màn hình vừa/nhỏ (UX-03) */
function fillTl(box,v,lid){box.textContent='';var tc=cards.filter(function(c){return c.dataset.topic===v.dataset.topic;}),d=tc.filter(function(c){return readSet[c.dataset.id];}).length;
 box.appendChild(el('p','tl-sub',($('.ltopic',v)||{}).textContent+' · đã đọc '+d+'/'+tc.length));var ol=el('ol');
 tc.forEach(function(c){var id=c.dataset.id,r=!!readSet[id],a=el('a',r?'rdd':null),li=el('li');a.href='#'+id;
  if(r)a.appendChild(icon('check','i ck'));else{var dot=el('span','dot');dot.setAttribute('aria-hidden','true');a.appendChild(dot);}
  a.appendChild(el('span',null,c.dataset.title));if(r)a.appendChild(el('span','sr',' (đã đọc)'));if(id===lid)a.setAttribute('aria-current','page');li.appendChild(a);ol.appendChild(li);});
 box.appendChild(ol);}
function paintTl(v){var nav=$('nav.tlist',v);if(nav)fillTl($('.tlb',nav),v,v.id.slice(2));}
function buildTl(v){if(!v.dataset.topic||$('nav.tlist',v))return;var nav=el('nav','tlist tl');nav.setAttribute('aria-label','Bài trong chủ đề');nav.appendChild(el('h2',null,'Bài trong chủ đề'));nav.appendChild(el('div','tlb'));var l=$('.lesson',v);l.insertBefore(nav,l.firstChild);}
/* tự chấm thẻ tự kiểm: "Đúng" / "Cần ôn", lưu ql-grade (cải tiến 2) */
function qList(v){var sel=v.dataset.topic==='review-questions'?'details.ans:not(.sol)':'.selfcheck details.ans:not(.sol)';return $$(sel,v);}
function qEl(lid,n){var v=views[lid];if(!v)return null;var d=qList(v)[n];if(!d)return null;var t=d.closest('.qa')||d;if(!t.id)t.id=lid+'--cau-'+(n+1);return t;}
function qText(lid,n){var t=qEl(lid,n);if(!t)return '';var s='';if(t.classList.contains('qa')){var q=$('.q>span:last-child',t);s=q?q.textContent:'';}
 else{var p=t.previousElementSibling;while(p&&!/^H[2-5]$/.test(p.tagName))p=p.previousElementSibling;s=p?p.textContent:$('summary',t).textContent;if(p&&p.nextElementSibling&&p.nextElementSibling.tagName==='P'&&p.nextElementSibling!==t)s+=' '+p.nextElementSibling.textContent;}
 s=s.replace(/\s+/g,' ').trim();return s.length>120?s.slice(0,117)+'…':s;}
function initGrades(v,lid){if(v.dataset.g)return;v.dataset.g='1';
 qList(v).forEach(function(d,n){var box=el('div','grade');box.setAttribute('role','group');box.setAttribute('aria-label','Tự chấm câu '+(n+1));box.appendChild(el('span',null,'Bạn trả lời được chưa?'));
  [['k','Đúng'],['w','Cần ôn']].forEach(function(x){var b=el('button',null,x[1]);b.type='button';b.dataset.g=x[0];b.setAttribute('aria-pressed','false');
   b.addEventListener('click',function(){var old=JSON.stringify(grades),g=gradeOf(lid,n)===x[0]?'':x[0];putGrade(lid,n,g);
    if(!saveGrades()){grades=JSON.parse(old);live.textContent=FAIL;toast(FAIL,true);}else live.textContent=g?'Đã chấm câu '+(n+1)+': '+x[1]+'.':'Đã bỏ chấm câu '+(n+1)+'.';paintGrades(v,lid);paintReview();});box.appendChild(b);});
  var body=$('.ansbody',d);if(body)body.appendChild(box);var tag=el('span','gtag');tag.hidden=true;$('summary',d).appendChild(tag);});
 $$('.selfcheck .hint',v).forEach(function(h){h.appendChild(el('span','gstat'));});}
function paintGrades(v,lid){var qs=qList(v);qs.forEach(function(d,n){var g=gradeOf(lid,n);$$('.grade button',d).forEach(function(b){b.setAttribute('aria-pressed',b.dataset.g===g);});
  var t=$('summary>.gtag',d);if(t){t.hidden=!g;t.className='gtag '+g;t.textContent=g==='k'?'Đúng':g==='w'?'Cần ôn':'';}});
 $$('.selfcheck',v).forEach(function(sec){var st=$('.gstat',sec);if(!st)return;var ds=qs.filter(function(d){return sec.contains(d);}),a=0,w=0;ds.forEach(function(d){var g=gradeOf(lid,qs.indexOf(d));if(g)a++;if(g==='w')w++;});
  st.textContent=ds.length?'Đã tự chấm '+a+'/'+ds.length+(w?' · '+w+' câu cần ôn':''):'';});}
/* "Câu cần ôn" ở trang chủ */
function paintReview(){var box=$('#reviewbox');if(!box)return;var items=[];Object.keys(grades.w).forEach(function(lid){if(views[lid]&&known[lid])grades.w[lid].forEach(function(n){if(qEl(lid,n))items.push([lid,n]);});});
 box.hidden=!items.length;var sm=$('summary',box),rc=$('.rc',sm);if(!rc){rc=el('span','rc');sm.insertBefore(rc,$('.chev',sm));}rc.textContent=items.length+' câu';
 var ol=$('#reviewlist');ol.textContent='';items.forEach(function(x){var li=el('li'),a=el('a',null,qText(x[0],x[1]));a.href='#'+qEl(x[0],x[1]).id;li.appendChild(a);li.appendChild(el('span','meta',$('h1',views[x[0]]).textContent));ol.appendChild(li);});}
/* ngăn bộ lọc trên màn hình hẹp: lớp phủ thật, giữ focus bên trong, Esc đóng, nút "Xem n bài" (UX-13) */
var aside=$('aside.filters'),ft=$('#ftoggle'),fb=$('#fbody'),fback=$('#fback');ft.hidden=false;
function narrow(){return getComputedStyle(ft).display!=='none';}
function setDrawer(o,back){var nw=narrow();aside.classList.toggle('open',o);ft.setAttribute('aria-expanded',o);fback.hidden=!(o&&nw);R.classList.toggle('drawer',o&&nw);
 ['main','header.bar','footer'].forEach(function(s){var e=$(s);if(e)e.inert=!!(o&&nw);});
 if(o&&nw)$('#fclose').focus();else if(!o&&back!==false)ft.focus();}
ft.addEventListener('click',function(){setDrawer(!aside.classList.contains('open'));});
$('#fclose').addEventListener('click',function(){setDrawer(false);});fback.addEventListener('click',function(){setDrawer(false);});
$('#fsee').addEventListener('click',function(){setDrawer(false,false);ft.focus({preventScroll:true});ft.scrollIntoView({behavior:'auto'});});
$('#freset').addEventListener('click',function(){$('#reset').click();});
fb.addEventListener('keydown',function(e){if(e.key==='Escape'&&aside.classList.contains('open')&&narrow()){setDrawer(false);}});
window.addEventListener('resize',function(){if(aside.classList.contains('open')&&!narrow())setDrawer(false,false);});
function paintToggle(){var k=sel.topic.length+sel.level.length+sel.type.length+sel.read.length,o=$('.on',ft);o.hidden=!k;o.textContent=k+' đang bật';}
/* tìm kiếm: cụm trong ngoặc kép là bắt buộc; không có ngoặc thì cả câu tìm là cụm ưu tiên, bài chỉ chứa đủ các từ rời xếp sau */
function parseQ(){var raw=q.value.trim(),ph=[],m,re=/"([^"]+)"/g;while((m=re.exec(raw))){if(m[1].trim())ph.push(m[1].trim());}
 var quoted=ph.length>0,words=norm(raw.replace(/"/g,' ')).split(/\s+/).filter(Boolean);if(!quoted&&words.length)ph=[raw];
 ph=ph.map(function(x){return x.replace(/\s+/g,' ');});
 return {quoted:quoted,words:words,ph:ph.map(norm),phl:ph.map(function(x){var l=low(x);return l===norm(x)?'':l;})};}
function count(h,n){if(!n)return 0;var c=0,k=h.indexOf(n);while(k>=0&&c<99){c++;k=h.indexOf(n,k+n.length);}return c;}
/* điểm: tiêu đề bài > tiêu đề mục > cả cụm trong thân bài > đủ các từ rời; trong một bậc, khớp đúng dấu và nhiều lần khớp xếp trước */
function score(it,Q){var W=Q.words,P=Q.ph;
 if(!W.every(function(w){return it.title.indexOf(w)>=0||it.body.indexOf(w)>=0;}))return null;
 if(Q.quoted&&!P.every(function(p){return it.title.indexOf(p)>=0||it.body.indexOf(p)>=0;}))return null;
 var has=function(h,arr){return arr.every(function(p){return h.indexOf(p)>=0;});},exact=function(h){return Q.phl.some(function(l){return l&&h.indexOf(l)>=0;});};
 var bc=0,ec=0;P.forEach(function(p,i){bc+=count(it.body,p);ec+=count(it.blow,Q.phl[i]);});
 var s,tier;
 if(has(it.title,P)){s=4000+(exact(it.tlow)?300:0);tier='Khớp tiêu đề bài';}
 else if(has(it.title,W)){s=3000;tier='Khớp các từ trong tiêu đề';}
 else if(has(it.heads,P)){s=2000+(exact(it.hlow)?300:0);tier='Khớp tiêu đề mục';}
 else if(bc>0){s=1000;tier='Khớp cả cụm trong bài';}
 else{s=100;tier='Chỉ chứa các từ rời';}
 return {s:s+Math.min(ec,40)*8+Math.min(bc,40)*2,tier:tier,bc:bc};}
function chipOk(c){var d=c.dataset;return (!sel.topic.length||sel.topic.indexOf(d.topic)>=0)&&(!sel.level.length||sel.level.indexOf(d.level)>=0)
 &&(!sel.type.length||sel.type.some(function(t){return (' '+d.types+' ').indexOf(' '+t+' ')>=0;}))&&(!sel.read.length||sel.read.indexOf(readSet[d.id]?'read':'unread')>=0);}
function filtering(){return !!(sel.topic.length||sel.level.length||sel.type.length||sel.read.length);}
function snippet(it,ts){var ph=ts.join(' '),p=it.body.indexOf(ph);if(p>=0){ts=[ph];}else{p=it.body.indexOf(ts[0]);}if(p<0)return null;var a=Math.max(0,p-60),b=Math.min(it.raw.length,p+160);var s=it.raw.slice(a,b),ns=it.body.slice(a,b),i=0;
 var marks=[];ts.forEach(function(t){var k=ns.indexOf(t);while(k>=0){marks.push([k,k+t.length]);k=ns.indexOf(t,k+t.length);}});marks.sort(function(x,y){return x[0]-y[0];});
 var frag=D.createDocumentFragment();if(a>0)frag.appendChild(D.createTextNode('… '));marks.forEach(function(m){if(m[0]<i)return;frag.appendChild(D.createTextNode(s.slice(i,m[0])));var mk=D.createElement('mark');mk.textContent=s.slice(m[0],m[1]);frag.appendChild(mk);i=m[1];});
 frag.appendChild(D.createTextNode(s.slice(i)+(b<it.raw.length?' …':'')));return frag;}
function apply(){var Q=parseQ(),searching=Q.words.length>0,shown=0,phrased=0,topicsSeen={},hits=[],refShown=0;if(searching)ensureIdx();
 idx.forEach(function(it){var c=it.c,ok=chipOk(c),r=null;
  if(ok&&searching){r=score(it,Q);ok=!!r;}
  c.hidden=!ok;if(ok){shown++;topicsSeen[c.dataset.topic]=1;if(refbox&&refbox.contains(c))refShown++;}
  $$('.snip,.srank',c).forEach(function(e){e.parentNode.removeChild(e);});it.p.hidden=false;c.style.order='';
  if(ok&&searching){hits.push([r.s,it.k,c]);if(r.bc)phrased++;
   var rk=el('p','srank',r.tier+(r.bc?' · '+r.bc+(r.bc>=99?'+':'')+' lần khớp cụm':''));c.insertBefore(rk,it.p);
   var f=snippet(it,r.bc?[Q.ph[0]]:Q.words);if(f){var e=el('p','snip');e.appendChild(f);c.insertBefore(e,it.p);it.p.hidden=true;}}});
 /* khi tìm: bỏ nhóm theo chủ đề, xếp thẻ theo điểm bằng CSS order trong lưới; hòa điểm giữ thứ tự chủ đề */
 hits.sort(function(x,y){return y[0]-x[0]||x[1]-y[1];});hits.forEach(function(h,i){h[2].style.order=i;});
 $$('.topic-h').forEach(function(h){h.hidden=searching||!topicsSeen[h.dataset.topic];});
 if(refbox){refbox.hidden=refShown===0;refbox.open=(searching||filtering())?refShown>0:refUser;}
 cnt.textContent='Hiển thị '+shown+'/'+cards.length+' bài'+(searching?(Q.words.length>1?' · '+phrased+' bài có cả cụm':'')+' · xếp theo mức liên quan':'');$('#none').hidden=shown>0;
 var c2=$('#cnt2');c2.textContent=cnt.textContent;c2.hidden=!(searching||filtering());
 R.classList.toggle('searching',searching);R.classList.toggle('filtering',filtering());$('#fsee').textContent='Xem '+shown+' bài';paintToggle();}
$$('.chip').forEach(function(b){b.addEventListener('click',function(){var g=b.dataset.g,v=b.dataset.v,a=sel[g],k=a.indexOf(v);if(k>=0)a.splice(k,1);else a.push(v);b.setAttribute('aria-pressed',k<0);apply();if(R.classList.contains('reading'))location.hash='';});});
$('#reset').addEventListener('click',function(){sel={topic:[],level:[],type:[],read:[]};$$('.chip').forEach(function(b){b.setAttribute('aria-pressed','false');});q.value='';onQ();});
var qclear=$('#qclear'),qkbd=$('.search kbd');
function onQ(){var v=q.value.trim();qclear.hidden=!q.value;qkbd.hidden=!!q.value;if(!v)$('#notfound').hidden=true;
 if(v&&!lastQ&&!R.classList.contains('reading'))window.scrollTo({top:0,behavior:'instant'});lastQ=v;apply();}
q.addEventListener('input',function(){onQ();if(R.classList.contains('reading')&&q.value)history.pushState(null,'',location.pathname+location.search),route();});
qclear.addEventListener('click',function(){q.value='';onQ();q.focus();});
D.addEventListener('keydown',function(e){if(e.key==='/'&&D.activeElement!==q&&!/INPUT|TEXTAREA/.test(D.activeElement.tagName)&&!D.querySelector('dialog[open]')){e.preventDefault();q.focus();q.select();}else if(e.key==='Escape'&&D.activeElement===q){q.value='';onQ();}});
$('.skip').addEventListener('click',function(e){e.preventDefault();var m=$('#main');m.focus();m.scrollIntoView();});
/* gập / mở lời giải */
$$('.openall').forEach(function(b){b.addEventListener('click',function(){var s=b.closest('section'),ds=$$('details.ans',s),open=ds.some(function(d){return !d.open;});ds.forEach(function(d){d.open=open;});b.textContent=open?'Gập tất cả':'Mở tất cả';});});
/* hộp thoại: nút [data-close], bấm ra nền ngoài để đóng; Esc và giữ focus do <dialog> lo */
$$('dialog').forEach(function(d){d.addEventListener('click',function(e){if(e.target===d)d.close();if(e.target.closest('[data-close]'))d.close();});});
/* Mermaid: tải bản vendored khi bài đầu tiên có sơ đồ được mở; biến màu sinh từ bảng màu của trang */
var mm=null,mmFail=false,LR=/^(\s*(?:flowchart|graph)\s+)(LR|RL)\b/m;
function mmConfig(dark){return {startOnLoad:false,securityLevel:'strict',theme:'base',fontFamily:'system-ui,Segoe UI,sans-serif',themeVariables:JSON.parse(JSON.stringify(MM[dark?'dark':'light']))};}
function loadMermaid(cb){if(window.mermaid){cb();return;}if(mmFail)return;if(mm){mm.push(cb);return;}mm=[cb];var s=D.createElement('script');s.src='vendor/mermaid.min.js';
 s.onload=function(){mm.forEach(function(f){f();});};s.onerror=function(){mmFail=true;$$('figure.diagram figcaption').forEach(function(c){if(!$('.mfail',c))c.appendChild(el('span','meta mfail','Không tải được thư viện vẽ sơ đồ, đang hiện mã nguồn Mermaid'));});};D.head.appendChild(s);}
function srcOf(n){return n.dataset.flip?n.dataset.src.replace(LR,'$1TB'):n.dataset.src;}
function draw(nodes){if(!nodes.length)return;loadMermaid(function(){window.mermaid.initialize(mmConfig(isDark()));
 nodes.forEach(function(n){n.removeAttribute('data-processed');n.textContent=srcOf(n);});
 window.mermaid.run({nodes:nodes}).then(function(){nodes.forEach(function(n){n.setAttribute('data-done','1');});var again=nodes.filter(fit);if(again.length)draw(again);}).catch(function(){});});}
/* sơ đồ đọc được (UX-06): chữ nhãn hiện ít nhất 12 px (đo cỡ chữ thật của sơ đồ), không vừa cột thì cuộn ngang;
   flowchart ngang co dưới 60% thì vẽ lại theo chiều dọc; nút "Phóng to" mở hộp thoại cỡ thật */
function fit(n){var svg=$('svg',n),fig=n.closest('figure');if(!svg||!fig)return false;var vb=svg.viewBox&&svg.viewBox.baseVal,w=vb&&vb.width?vb.width:svg.getBoundingClientRect().width,cw=n.clientWidth||fig.clientWidth,sc=w?Math.min(1,cw/w):1;
 var cap=$('figcaption',fig),ct=$('.cap',cap).textContent;svg.setAttribute('aria-label',ct);
 if(sc<.6&&!n.dataset.flip&&LR.test(n.dataset.src)){n.dataset.flip='1';return true;}
 var fs=$$('.nodeLabel,text,.label',svg).map(function(e){return parseFloat(getComputedStyle(e).fontSize);}).filter(function(x){return x>0;}),
  thr=Math.min(1.25,Math.max(.75,12/(fs.length?Math.min.apply(null,fs):16))),need=w*thr,wide=need>cw+1,hint=$('.dhint',cap);fig.classList.toggle('wide',wide);
 if(!wide&&thr>1){svg.style.maxWidth='none';svg.style.width=Math.round(need)+'px';}
 if(wide){svg.style.maxWidth='none';svg.style.width=Math.round(need)+'px';n.tabIndex=0;n.setAttribute('role','region');n.setAttribute('aria-label',ct+' (rộng, cuộn ngang để xem)');
  if(!hint){hint=el('span','dhint','Sơ đồ rộng: kéo ngang để xem hết, hoặc bấm "Phóng to".');cap.insertBefore(hint,cap.firstChild);}
  if(/^\s*(?:(?:flowchart|graph)\s+(?:TB|TD|BT)|mindmap)/m.test(srcOf(n)))n.scrollLeft=(n.scrollWidth-n.clientWidth)/2;}
 else{if(thr<=1)svg.style.width='';n.removeAttribute('tabindex');n.removeAttribute('role');n.removeAttribute('aria-label');if(hint)hint.remove();}
 if(!$('.zbtn',cap)){var b=el('button','zbtn');b.type='button';b.setAttribute('aria-haspopup','dialog');b.appendChild(icon('search'));b.appendChild(D.createTextNode('Phóng to'));b.setAttribute('aria-label','Phóng to sơ đồ: '+ct);
  b.addEventListener('click',function(){openZoom(fig,b);});cap.appendChild(b);}
 return false;}
var zd=$('#zoomdlg'),zb=$('#zoomdlg-b'),zs=1,zw=0,zBtn=null;
function zApply(){var s=$('svg',zb);if(s)s.style.width=Math.round(zw*zs)+'px';}
function openZoom(fig,btn){var svg=$('svg',fig);if(!svg)return;var c=svg.cloneNode(true),vb=svg.viewBox&&svg.viewBox.baseVal;zw=vb&&vb.width?vb.width:svg.getBoundingClientRect().width;zs=1;
 c.removeAttribute('role');c.style.maxWidth='none';zb.textContent='';zb.appendChild(c);$('#zoomdlg-t').textContent=$('.cap',fig).textContent;zBtn=btn;zd.showModal();$('.dclose',zd).focus();zApply();zb.scrollTop=0;zb.scrollLeft=0;}
$$('.ztools button',zd).forEach(function(b){b.addEventListener('click',function(){var z=+b.dataset.z;zs=z>0?Math.min(4,zs*1.25):z<0?Math.max(.2,zs/1.25):Math.max(.2,(zb.clientWidth-32)/zw);zApply();});});
zd.addEventListener('close',function(){zb.textContent='';if(zBtn)zBtn.focus();});
function rerenderDiagrams(){draw($$('.lesson-view.on pre.mermaid'));}
/* thanh tiến độ đọc và mục lục theo vị trí cuộn; cuộn tới đáy thì tô mục cuối (UX-11) */
var prog=$('#readprog'),ticking=false,heads=[],links=[];
function onScroll(){ticking=false;if(!cur)return;var a=$('article',cur),r=a.getBoundingClientRect(),h=a.offsetHeight-innerHeight;
 prog.style.transform='scaleX('+(h>0?Math.min(1,Math.max(0,-r.top/h)):1)+')';
 if(!heads.length)return;var k=-1;for(var i=0;i<heads.length;i++){if(heads[i].getBoundingClientRect().top<140)k=i;else break;}
 if(innerHeight+scrollY>=R.scrollHeight-4)k=heads.length-1;
 links.forEach(function(l,i){if(i===k)l.setAttribute('aria-current','location');else l.removeAttribute('aria-current');});}
window.addEventListener('scroll',function(){if(!ticking){ticking=true;requestAnimationFrame(onScroll);}},{passive:true});
window.addEventListener('resize',function(){if(!ticking){ticking=true;requestAnimationFrame(onScroll);}},{passive:true});
/* nút nổi "Mục lục" và "Lên đầu" trên màn hình dưới 1180 px (UX-14) */
var fab=$('#fab'),td=$('#tocdlg'),tdb=$('#tocdlg-b');fab.hidden=false;
$('#fabtoc').addEventListener('click',function(){if(!cur)return;tdb.textContent='';var ul=$('nav.toc ul',cur);
 if(ul){var s1=el('section','sheetsec');s1.appendChild(el('h3',null,'Trong bài'));s1.appendChild(ul.cloneNode(true));tdb.appendChild(s1);}
 if(cur.dataset.topic){var s2=el('section','sheetsec tl');s2.appendChild(el('h3',null,'Bài trong chủ đề'));var b=el('div');fillTl(b,cur,cur.id.slice(2));s2.appendChild(b);tdb.appendChild(s2);}
 td.showModal();var c=$('a[aria-current]',tdb);if(c)c.scrollIntoView({block:'center'});});
tdb.addEventListener('click',function(e){if(e.target.closest('a'))td.close();});
$('#fabtop').addEventListener('click',function(){window.scrollTo({top:0,behavior:calm()?'auto':'smooth'});if(cur)$('h1',cur).focus({preventScroll:true});});
/* chuyển tiến độ sang máy khác: link #import=, mã, file JSON; luôn hỏi gộp hay thay thế trước khi ghi */
var imp=$('#impdlg'),pending=null,xmsg=$('#x-msg');
function nQ(m){return Object.keys(m).reduce(function(s,k){return s+m[k].length;},0);}
function exportData(){var w={},k={};Object.keys(grades.w).forEach(function(i){if(known[i])w[i]=grades.w[i];});Object.keys(grades.k).forEach(function(i){if(known[i])k[i]=grades.k[i];});
 return {r:Object.keys(readSet).filter(function(i){return known[i];}).sort(),w:w,k:k/*IQX*/};}
function impErr(e){var m='Không nhập được: '+(e&&e.ql?e.message:'dữ liệu không hợp lệ')+'.';toast(m,true);if(xmsg)xmsg.textContent=m;}
function askImport(d){pending=d;var curR=nRead(),curW=nQ(grades.w);
 $('#impdlg-d').textContent='Dữ liệu nhập có '+d.r.length+' bài đã đọc và '+nQ(d.w)+' câu cần ôn'+(nQ(d.k)?', '+nQ(d.k)+' câu tự chấm đúng':'')+'. Máy này đang có '+curR+' bài đã đọc và '+curW+' câu cần ôn.'
  +(d.skipped?' Bỏ qua '+d.skipped+' mục không khớp bài nào trên trang.':'')/*IQA*/+' "Gộp" giữ cả hai; "Thay thế" chỉ giữ dữ liệu nhập.';
 imp.showModal();}
function doImport(replace){var d=pending;pending=null;imp.close();if(!d)return;var oldR=Object.keys(readSet),oldG=JSON.stringify(grades);
 if(replace){readSet={};grades={w:{},k:{}};}
 d.r.forEach(function(i){readSet[i]=1;});['w','k'].forEach(function(g){Object.keys(d[g]).forEach(function(lid){d[g][lid].forEach(function(n){putGrade(lid,n,g);});});});
 if(!(saveRead()&&saveGrades())){readSet={};oldR.forEach(function(i){readSet[i]=1;});grades=JSON.parse(oldG);saveRead();saveGrades();live.textContent=FAIL;toast(FAIL,true);if(xmsg)xmsg.textContent=FAIL;}
 else{/*IQI*/var m='Đã nhập tiến độ ('+(replace?'thay thế':'gộp')+'): '+readTxt()+', '+nQ(grades.w)+' câu cần ôn.';toast(m);live.textContent=m;if(xmsg)xmsg.textContent=m;}
 paintRead();apply();paintReview();if(cur&&cur.dataset.topic)paintGrades(cur,cur.id.slice(2));}
$('#imp-merge').addEventListener('click',function(){doImport(false);});$('#imp-replace').addEventListener('click',function(){doImport(true);});
imp.addEventListener('close',function(){pending=null;});
function importCode(code){QLP.decode(code,known).then(askImport).catch(impErr);}
function copy(inp,btn){var v=inp.value,done=function(){var t=btn.textContent;btn.textContent='Đã sao chép';setTimeout(function(){btn.textContent=t;},1800);};
 if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(v).then(done,function(){inp.select();if(D.execCommand('copy'))done();});else{inp.select();if(D.execCommand('copy'))done();}}
var xfer=$('#xfer');if(xfer){xfer.hidden=false;
 $('#x-make').addEventListener('click',function(){QLP.encode(exportData()).then(function(code){var link=location.href.split('#')[0]+'#import='+code;$('#x-link').value=link;$('#x-code').value=code;$('#x-out').hidden=false;
  xmsg.textContent='Đã tạo link ('+link.length+' ký tự) cho '+exportData().r.length+' bài đã đọc và '+nQ(grades.w)+' câu cần ôn. Mở link này trên máy kia.';}).catch(function(){xmsg.textContent='Không tạo được mã trên trình duyệt này; hãy dùng file JSON.';});});
 $('#x-copylink').addEventListener('click',function(){copy($('#x-link'),this);});$('#x-copycode').addEventListener('click',function(){copy($('#x-code'),this);});
 $('#x-file').addEventListener('click',function(){var d=exportData(),day=new Date().toISOString().slice(0,10),blob=new Blob([JSON.stringify({app:'qa-learning-notes',v:1,exported:day,r:d.r,w:d.w,k:d.k/*IQE*/},null,1)],{type:'application/json'}),a=D.createElement('a');
  a.href=URL.createObjectURL(blob);a.download='qa-learning-notes-tien-do-'+day+'.json';D.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove();},1000);xmsg.textContent='Đã tải file tiến độ ('+d.r.length+' bài đã đọc).';});
 $('#x-go').addEventListener('click',function(){importCode($('#x-in').value);});
 $('#x-in').addEventListener('keydown',function(e){if(e.key==='Enter')importCode(this.value);});
 $('#x-pick').addEventListener('change',function(){var f=this.files&&this.files[0],inp=this;if(!f)return;if(f.size>200000){impErr({ql:1,message:'file quá lớn'});inp.value='';return;}
  var r=new FileReader();r.onload=function(){try{askImport(QLP.validate(QLP.parseJSON(String(r.result)),known));}catch(e){impErr(e);}inp.value='';};r.onerror=function(){impErr(null);inp.value='';};r.readAsText(f);});}
/* điều hướng theo #id: '#<bài>' hoặc '#<bài>--<mục>'; '#import=<mã>' mở hộp nhập tiến độ, mã bị xóa khỏi thanh địa chỉ ngay */
var cur=null,fromToc=false;
D.addEventListener('click',function(e){fromToc=!!(e.target.closest&&e.target.closest('nav.toc a,.sheetsec a'));},true);
function route(){var raw=location.hash.slice(1);
 if(raw.indexOf('import=')===0){history.replaceState(null,'',location.pathname+location.search);importCode(raw.slice(7));raw='';}
 var h='';try{h=decodeURIComponent(raw);}catch(e){h=raw;}var lid=h.split('--')[0],v=views[lid],nf=$('#notfound');
 if(cur)cur.classList.remove('on');
 /*IQ-ROUTE*/if(!v){cur=null;heads=[];links=[];R.classList.remove('reading');
  var miss=!!h&&!D.getElementById(h);nf.hidden=!miss;
  if(miss){D.title='Không tìm thấy bài · '+$('#home h1').textContent;q.value=h.replace(/[-.]+/g,' ').replace(/\s+/g,' ').trim();onQ();nf.hidden=false;window.scrollTo({top:0,behavior:'instant'});}
  else{D.title=$('#home h1').textContent;if(q.value.trim())window.scrollTo({top:0,behavior:'instant'});}
  return;}
 nf.hidden=true;v.classList.add('on');cur=v;R.classList.add('reading');D.title=$('h1',v).textContent+' · QA Learning Notes';
 if(v.dataset.topic)prog.dataset.topic=v.dataset.topic;else prog.removeAttribute('data-topic');
 buildTl(v);paintTl(v);
 if(v.dataset.topic){initGrades(v,lid);paintGrades(v,lid);}
 $('#fabtoc').hidden=!($('nav.toc ul',v)||v.dataset.topic);
 links=$$('nav.toc a',v);heads=[];var keep=[];links.forEach(function(l){var t=D.getElementById(l.getAttribute('href').slice(1));if(t){heads.push(t);keep.push(l);}});links=keep;
 setPager(lid);paintDone(v);draw($$('pre.mermaid:not([data-done])',v));
 $$('pre',v).forEach(function(p){if(!p.classList.contains('mermaid')&&p.scrollWidth>p.clientWidth+1&&!p.hasAttribute('tabindex')){p.tabIndex=0;p.setAttribute('role','region');p.setAttribute('aria-label','Khối mã, cuộn ngang để xem hết');}});
 var t=null,mq=/--cau-(\d+)$/.exec(h);if(h.indexOf('--')>0){t=D.getElementById(h);if(!t&&mq)t=qEl(lid,+mq[1]-1);}
 if(t){if(t.tagName==='DETAILS')t.open=true;t.scrollIntoView({behavior:calm()||!fromToc?'auto':'smooth'});}else{window.scrollTo({top:0,behavior:'instant'});$('h1',v).focus({preventScroll:true});}
 fromToc=false;onScroll();}
/* thanh chuyển bài: cùng thứ tự với thẻ "Tiếp theo" ở hộp cuối bài */
function setPager(lid){var pg=$('.pager',views[lid]);if(!pg)return;var S=seqFor(lid),vis=S.list,k=S.k;
 var info=pg.previousElementSibling;if(!info||!info.classList.contains('pagerinfo')){info=el('p','pagerinfo');pg.parentNode.insertBefore(info,pg);}
 info.hidden=!S.filt;info.textContent=S.filt?'Bài trước và bài sau theo bộ lọc chip đang bật: bài '+(k+1)+'/'+vis.length+'. Bấm "Bỏ mọi bộ lọc" ở trang chủ để đi theo thứ tự thường.':'';
 pg.textContent='';var lab=S.path?['← Bài trước trong lộ trình','Tiếp theo trong lộ trình →']:['← Bài trước','Bài sau →'];
 [k-1,k+1].forEach(function(x,i){var c=vis[x];if(!c){pg.appendChild(el('span'));return;}var a=el('a');a.href='#'+c.id;a.appendChild(el('span','meta',lab[i]));a.appendChild(D.createTextNode(c.title));if(i)a.style.textAlign='right';pg.appendChild(a);});}
/*IQ*/window.addEventListener('hashchange',route);
paintRead();apply();paintReview();route();
})();
"""
JS = JS.replace("/*MM*/", json.dumps(MM_VARS, ensure_ascii=False, separators=(",", ":"))).replace(
    "/*CONF*/", json.dumps(CONFETTI))
IQ_MARKS = {
    "/*IQF*/": lambda: JS_IQV, "/*IQV*/": lambda: "var iq=own(o,'iq')?iqv(o.iq,sk):null;", "/*IQR*/": lambda: ",iq:iq",
    "/*IQE*/": lambda: ",iq:d.iq", "/*IQP*/": lambda: ",iqv:iqv", "/*IQX*/": lambda: ",iq:IQ.exp()",
    "/*IQA*/": lambda: "+(d.iq&&IQ.count(d.iq)?' Kèm '+IQ.count(d.iq)+' mục tiến độ ISTQB (bài đã đọc, câu luyện, lượt thi thử); \"Thay thế\" thay luôn phần ISTQB.':'')",
    "/*IQI*/": lambda: "if(d.iq&&!IQ.imp(d.iq,replace)){live.textContent=FAIL;toast(FAIL,true);}",
    "/*IQ-ROUTE*/": lambda: "if(IQ.route(lid,h)){cur=null;heads=[];links=[];R.classList.remove('reading');nf.hidden=true;return;}",
}


def page_js(manifest: dict | None) -> str:
    """JS của trang. Không có ISTQB: xóa mọi chỗ đánh dấu, JS giống hệt bản trước khi có mục ISTQB."""
    out = JS
    for mark, fn in IQ_MARKS.items():
        out = out.replace(mark, fn() if manifest else "")
    out = out.replace("/*IQ*/", JS_IQ.replace("/*IQM*/", json.dumps(manifest, ensure_ascii=False, separators=(",", ":")))
                      if manifest else "")
    return out


def iq_css() -> str:
    """CSS riêng của khu ISTQB: chỉ đưa vào trang khi build có --istqb."""
    light, dark = [], []
    for _f, (cid, _c, _n, lt, dk) in IQ_CERTS.items():
        light.append(f'[data-topic="istqb-{cid}"]{{--tc:{lt[0]};--tt:{lt[1]};--tb:{lt[2]}}}')
        dark.append(f'[data-topic="istqb-{cid}"]{{--tc:{dk[0]};--tt:{dk[1]};--tb:{dk[2]}}}')
    d = "".join(dark)
    return (f":root{{{_vars(IQ_LIGHT)};--serif:ui-serif,Cambria,\"Noto Serif\",\"Times New Roman\",serif}}"
            f":root[data-theme=dark]{{{_vars(IQ_DARK)}}}@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{{_vars(IQ_DARK)}}}}}"
            + "".join(light) + d.replace("[data-topic", ":root[data-theme=dark] [data-topic")
            + "@media (prefers-color-scheme:dark){" + d.replace("[data-topic", ":root:not([data-theme=light]) [data-topic") + "}"
            + CSS_IQ)


CSS_IQ = r"""
/* ISTQB: khu riêng, tím giấy chứng nhận + vàng con dấu */
html.iq .wrap{grid-template-columns:minmax(0,1fr)}html.iq aside.filters,html.iq #home,html.iq .lesson-view{display:none!important}
html.iq .nav#iqnav{outline:2px solid var(--focus);outline-offset:2px}
.iqbar{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:.5rem 1rem;margin:0 0 1rem;padding:.5rem .8rem;background:var(--iqbg);border:1px solid var(--iqline);border-radius:16px}
.iqcrumb{font-size:.88rem;font-weight:600;color:var(--fg)}.iqcrumb a{color:var(--iq)}
.iqlang{display:flex;flex-wrap:wrap;align-items:center;gap:.3rem;border:0;margin:0;padding:0;min-width:0}
.iqlang legend{float:left;display:flex;align-items:center;gap:.3rem;font-size:.85rem;font-weight:700;color:var(--iq);margin-right:.35rem;padding:0}
.iqlang label{position:relative;display:inline-flex;cursor:pointer}
.iqlang input{position:absolute;inset:0;opacity:0;margin:0;cursor:pointer}
.iqlang span{font-size:.85rem;font-weight:650;padding:.3rem .8rem;min-height:2.2rem;display:inline-flex;align-items:center;border:1.5px solid var(--ctl);border-radius:999px;background:var(--card);color:var(--fg)}
.iqlang input:checked+span{background:var(--iq);border-color:var(--iq);color:var(--card)}
.iqlang input:checked+span::before{content:"✓";margin-right:.3rem}
.iqlang input:focus-visible+span{outline:3px solid var(--focus);outline-offset:2px}
/* song ngữ: EN trên, VI dưới (màu dịu, nhãn VI); nút chọn ngôn ngữ ẩn một bên, đoạn chưa song ngữ luôn hiện */
.bi>.en,.bi>.vi,.bi>.tx,.iqo .ot>span{display:block}
.vi{color:var(--vi);margin-top:.12rem}
.vt{display:inline-block;font:700 .64rem/1.45 var(--font);letter-spacing:.06em;color:var(--iq);background:var(--iqbg);border:1px solid var(--iqline);border-radius:5px;padding:0 .3rem;margin-right:.4rem;vertical-align:.12em}
html[data-iql=en] .iqv .vi{display:none}html[data-iql=vi] .iqv .en{display:none}html[data-iql=vi] .iqv .vi{color:var(--fg);margin-top:0}
.xl{border-bottom:1px dotted var(--mut)}
/* khung kinh nghiệm: tách hẳn khỏi nội dung syllabus */
.co-xp{--x:var(--goldfg);--xb:var(--goldbg);background:repeating-linear-gradient(135deg,var(--goldbg) 0 14px,var(--card) 14px 15px);border:2px dashed var(--gold);border-left-width:6px}
.co-xp .co-t{flex-wrap:wrap}
.xptag{font-size:.72rem;letter-spacing:.02em;text-transform:none;font-weight:750;color:var(--goldfg);background:var(--card);border:1px solid var(--gold);border-radius:999px;padding:0 .5rem}
/* trang chủ ISTQB */
.iqhero{position:relative;overflow:hidden;display:grid;grid-template-columns:minmax(9rem,12.5rem) 1fr;gap:1.4rem;align-items:center;background:radial-gradient(circle at 0 0,var(--iqbg) 0,transparent 60%),radial-gradient(circle at 100% 100%,var(--hero1) 0,transparent 55%),var(--card);border:1px solid var(--iqline);border-radius:24px;padding:1.5rem 1.7rem;margin-bottom:1.4rem}
.iqhero::after{content:"";position:absolute;inset:.45rem;border:1.5px dashed var(--iqline);border-radius:19px;pointer-events:none}
.iqart{width:100%;height:auto;display:block}
.iqkick{display:flex;align-items:center;gap:.4rem;margin:0 0 .25rem;font-weight:750;color:var(--iq);text-transform:uppercase;letter-spacing:.06em;font-size:.8rem}
.iqhero h1{margin:0 0 .45rem;font:700 2rem/1.2 var(--serif);letter-spacing:-.01em}.iqhero .lead{margin:0;max-width:62ch}
.iqcerts{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(17rem,100%),1fr));gap:1rem}
.iqcert{position:relative;display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:1.15rem 1.15rem 1rem;box-shadow:inset 0 0 0 5px var(--card),inset 0 0 0 6.5px var(--tb),0 4px 16px rgba(var(--sh),.1);transition:transform .18s,box-shadow .18s}
.iqcert:hover{transform:translateY(-3px);box-shadow:inset 0 0 0 5px var(--card),inset 0 0 0 6.5px var(--tc),0 12px 26px rgba(var(--sh),.2)}
.iqcert h2{margin:0 3rem .4rem 0;font-size:1rem;line-height:1.3}
.iqcert h2 a{display:flex;flex-direction:column;gap:.15rem;color:var(--fg);text-decoration:none}
.iqcert h2 a::after{content:"";position:absolute;inset:0;border-radius:18px}
.iqcert h2 a:focus-visible{outline:none}.iqcert:has(h2 a:focus-visible){outline:3px solid var(--focus);outline-offset:3px}
.iqcode{font:700 1.45rem/1.2 var(--serif);color:var(--tc)}.iqname{font-size:.9rem;font-weight:600;color:var(--mut)}
.iqseal{display:inline-grid;place-items:center;width:2.7rem;height:2.7rem;flex:none;border-radius:50%;background:var(--goldbg);color:var(--goldfg);box-shadow:0 0 0 3px var(--card),0 0 0 4.5px var(--gold)}
.iqcert>.iqseal{position:absolute;right:1rem;top:1rem}.iqseal .i{width:1.55rem;height:1.55rem}
.iqfacts{list-style:none;margin:.45rem 0;padding:0;display:flex;flex-wrap:wrap;gap:.3rem}
.iqfacts li{font-size:.8rem;font-weight:650;background:var(--tt);color:var(--fg);border-radius:999px;padding:.12rem .6rem}
.iqmeta{margin:.2rem 0 0;font-size:.85rem;color:var(--mut)}
.iqprog{margin:.5rem 0 0;font-size:.86rem;font-weight:650;color:var(--fg)}
.iqcert .iqprog{margin-top:auto;padding-top:.5rem;border-top:1.5px dashed var(--line)}
.iqsrc{margin-top:1.4rem}
a.iqpromo{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:.9rem;text-decoration:none;color:var(--fg);background:linear-gradient(110deg,var(--iqbg),var(--card) 75%);border:1.5px solid var(--iqline);border-radius:20px;padding:.9rem 1.1rem;margin:0 0 1.3rem;box-shadow:inset 0 0 0 4px var(--card),inset 0 0 0 5.5px var(--iqline);transition:transform .18s}
a.iqpromo:hover{transform:translateY(-2px)}
.iqpt .k{display:block;font-size:.76rem;font-weight:750;text-transform:uppercase;letter-spacing:.06em;color:var(--iq)}
.iqpt strong{display:block;font:700 1.18rem/1.3 var(--serif)}.iqpt .meta{display:block}
.iqpromo .go{display:grid;place-items:center;width:2.6rem;height:2.6rem;border-radius:50%;background:var(--card);color:var(--iq);box-shadow:0 2px 8px rgba(var(--sh),.12)}
html.searching .iqpromo,html.filtering .iqpromo{display:none}
/* trang chứng chỉ */
.iqcertv h1,.iqlesson h1,.iqexam h1{font-family:var(--serif)}.iqcertv .lhead h1{margin:.2rem 0 .5rem;font-size:2rem;position:relative;z-index:1}
.iqoff,.iqcertv .lhead .iqprog{position:relative;z-index:1;margin:.45rem 0 0;font-size:.88rem}
.iqfact{color:var(--fg);background:var(--card)}
.iqchap{background:var(--card);border:1px solid var(--line);border-radius:16px;margin:0 0 1rem}
.iqchap>summary{cursor:pointer;padding:.7rem 1rem;font-weight:700;border-radius:16px}
.iqchap ol{list-style:none;margin:0;padding:0 1rem 1rem;display:grid;gap:.35rem}
.iqchap li{display:flex;align-items:center;gap:.6rem}.iqchap .meta{margin-left:auto;white-space:nowrap}
.iqfilters{display:flex;flex-wrap:wrap;align-items:flex-end;gap:.5rem 1.4rem;margin:0 0 .4rem}.iqfilters .fg{margin:0}
.iqchip{display:inline-flex;align-items:center;gap:.32rem;font:inherit;font-size:.85rem;border:1.5px solid var(--line);background:var(--card);color:var(--fg);border-radius:999px;padding:.22rem .7rem .22rem .55rem;cursor:pointer;min-height:2rem}
.iqchip:hover{border-color:var(--tb)}.iqchip .ck{display:none;color:var(--tc)}
.iqchip[aria-pressed=true]{background:var(--tt);border-color:var(--tc);font-weight:650}.iqchip[aria-pressed=true] .ck{display:inline}
.iqchip .c{font-size:.74rem;font-weight:650;color:var(--mut);background:var(--neubg);border-radius:999px;padding:0 .4rem}
.iqchip[aria-pressed=true] .c{background:var(--card);color:var(--fg)}
.iqcnt{font-size:.88rem;color:var(--mut);margin:.3rem 0 .7rem}
a.iqcard{position:relative;display:flex;flex-direction:column;gap:.4rem;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:1rem .95rem .85rem;color:var(--fg);text-decoration:none;box-shadow:inset 0 5px 0 var(--tb),0 2px 10px rgba(var(--sh),.12);transition:transform .18s,box-shadow .18s}
a.iqcard:hover{transform:translateY(-4px);box-shadow:inset 0 5px 0 var(--tb),0 12px 26px rgba(var(--sh),.22)}
a.iqcard h3{font-size:1rem;margin:0;line-height:1.38}a.iqcard p{margin:0;font-size:.87rem;color:var(--mut);display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
a.iqcard.read{background:var(--card2)}a.iqcard .rd{position:absolute;top:.8rem;right:.65rem}
.iqk-ly-thuyet{color:var(--iq);background:var(--iqbg)}.iqk-luyen-tap{color:var(--ok);background:var(--okbg)}
.iqk-de-thi-thu,.iqbest,.iqsel{color:var(--goldfg);background:var(--goldbg)}.iqk-on-nhanh{color:var(--neu);background:var(--neubg)}
.iqwrong>summary>.i:first-child{color:var(--bad)}.iqwlist{margin:0;padding-left:1.4rem;display:grid;gap:.35rem}.iqwlist .meta{display:block;font-size:.8rem}
.iqtoc{display:none;background:var(--card);border:1px solid var(--line);border-radius:14px;margin:0 0 1rem}
.iqtoc>summary{cursor:pointer;display:flex;align-items:center;gap:.4rem;padding:.6rem .9rem;font-weight:700}
.iqtoc ul{margin:0;padding:0 1rem .8rem 2rem;font-size:.92rem}.iqtoc li.l3{margin-left:1rem}
.iqscore{margin:0 0 1rem;padding:.5rem .9rem;background:var(--iqbg);border:1px solid var(--iqline);border-radius:14px;font-size:.9rem;font-weight:650;color:var(--fg)}
.iqread{display:inline-flex;align-items:center;gap:.45rem;font:inherit;font-size:.95rem;font-weight:700;border:2px solid var(--acc);background:var(--acc);color:var(--accfg);border-radius:999px;padding:.45rem 1.1rem;cursor:pointer}
.iqread[aria-pressed=true]{color:var(--acc);background:var(--accbg)}
.iqpager .r{text-align:right}
/* câu trắc nghiệm */
fieldset.iqq{border:1.5px solid var(--line);border-radius:18px;background:var(--card);padding:.85rem 1.05rem 1rem;margin:1.1rem 0;box-shadow:5px 5px 0 var(--tt);min-width:0;scroll-margin-top:7rem}
.iqq-h{display:flex;flex-wrap:wrap;align-items:center;gap:.4rem;padding:0;font-weight:700;font-size:.95rem}
.iqq-h .qn{flex:none;display:inline-grid;place-items:center;width:1.9rem;height:1.9rem;border-radius:10px;background:var(--tt);color:var(--tc);font-weight:800}
.iqq-meta{display:inline-flex;gap:.4rem}
.iqq-stem>:first-child{margin-top:.5rem}.iqq-stem p,.iqq-tail p{margin:.5rem 0}
.iqq-opts{display:grid;gap:.45rem;margin:.65rem 0}
.iqo{display:flex;align-items:flex-start;gap:.6rem;border:1.5px solid var(--ctl);border-radius:14px;padding:.55rem .8rem;cursor:pointer;background:var(--card);line-height:1.55;transition:border-color .15s,background-color .15s}
.iqo:hover{border-color:var(--iq)}.iqo:has(input:checked){border-color:var(--iq);background:var(--iqbg);box-shadow:inset 3px 0 0 var(--iq)}
.iqo input{flex:none;width:1.15rem;height:1.15rem;margin:.22rem 0 0;accent-color:var(--iq);cursor:pointer}
.iqo .ol{flex:none;font-weight:800;color:var(--fg);min-width:1rem}.iqo .ot{flex:1;min-width:0}
.iqo:has(input:disabled){cursor:default}.iqo input:disabled{cursor:default}
.iqo.ok,.iqo.ok:has(input:checked){border-color:var(--ok);background:var(--okbg);box-shadow:inset 3px 0 0 var(--ok)}
.iqo.bad,.iqo.bad:has(input:checked){border-color:var(--bad);background:var(--badbg);box-shadow:inset 3px 0 0 var(--bad)}
.iqo .mk{flex:none;align-self:center;margin-left:.4rem;font-size:.8rem;font-weight:750;white-space:nowrap}.iqo.ok .mk{color:var(--ok)}.iqo.bad .mk{color:var(--bad)}
.iqq-act{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:.4rem}.btn:disabled{opacity:.55;cursor:not-allowed}
.iqq-fb{margin-top:.8rem;border-top:1.5px dashed var(--line);padding-top:.7rem}
.iqq-v{font-weight:750;margin:0 0 .4rem}.iqq-fb.ok .iqq-v{color:var(--ok)}.iqq-fb.bad .iqq-v{color:var(--bad)}
.iqq-ext{font-size:.78rem;font-weight:750;text-transform:uppercase;letter-spacing:.06em;color:var(--mut);margin:.3rem 0 .2rem}
/* thi thử */
.iqx-intro{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:1rem 1.2rem;margin:0 0 1rem}
.iqx-time{border:1px solid var(--line);border-radius:14px;margin:.8rem 0;padding:.4rem .9rem .7rem}.iqx-time legend{font-weight:700;padding:0 .3rem}
.iqx-time label{display:flex;gap:.5rem;align-items:center;margin:.35rem 0;cursor:pointer}.iqx-time input{accent-color:var(--iq);width:1.1rem;height:1.1rem}
.iqx-hist{margin-top:1rem}.iqx-hist h2{font-size:1.1rem;margin:0 0 .4rem;border:0;padding:0}
.iqx-hist li{margin:.25rem 0}.iqx-hist button{margin-left:.4rem}
.iqx-bar{position:sticky;top:4.1rem;z-index:12;display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1rem;background:var(--iqbg);border:1.5px solid var(--iqline);border-radius:16px;padding:.55rem .9rem;margin:0 0 .8rem;box-shadow:0 6px 18px rgba(var(--sh),.12)}
.iqx-tw{display:inline-flex;align-items:center;gap:.4rem;font-weight:700;color:var(--iq)}
.iqx-timer{font:800 1.25rem/1 var(--mono);color:var(--fg);font-variant-numeric:tabular-nums}
.iqx-bar.low .iqx-timer,.iqx-bar.low .iqx-tl{color:var(--bad)}
.iqx-count{font-size:.9rem;font-weight:650;color:var(--fg);margin-right:auto}
.iqx-nav{display:flex;flex-wrap:wrap;gap:.3rem;margin:0 0 1rem}
.iqx-nav a{display:inline-grid;place-items:center;min-width:2.3rem;height:2.3rem;padding:0 .2rem;border-radius:10px;border:1.5px solid var(--ctl);color:var(--fg);text-decoration:none;font-size:.85rem;font-weight:700;background:var(--card)}
.iqx-nav a.done{background:var(--iqbg);border-color:var(--iq);color:var(--iq)}
.iqx-nav a.ok{background:var(--okbg);border-color:var(--ok);color:var(--ok)}.iqx-nav a.bad{background:var(--badbg);border-color:var(--bad);color:var(--bad)}
.iqx-nav a.ok::after{content:"✓";font-size:.7rem}.iqx-nav a.bad::after{content:"✗";font-size:.7rem}
.iqres{border:2px solid var(--ok);background:var(--okbg);border-radius:20px;padding:1rem 1.3rem;margin:0 0 1.2rem}
.iqres.fail{border-color:var(--bad);background:var(--badbg)}
.iqres h2{margin:0 0 .3rem;padding:0;border:0;font:700 1.45rem/1.3 var(--serif);color:var(--ok)}.iqres.fail h2{color:var(--bad)}
.iqres .big{font:800 2.3rem/1.1 var(--font);margin:.1rem 0;color:var(--fg)}.iqres p{margin:.25rem 0;color:var(--fg)}
.iqres+h3,.iqrest h3{font-size:1.1rem;margin:1.2rem 0 .3rem}
.iqhb{display:inline-block;vertical-align:middle;width:6rem;height:.5rem;border-radius:999px;background:var(--neubg);overflow:hidden;margin-left:.4rem}.iqhb>span{display:block;height:100%;background:var(--tc)}
.iqrv{display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0}
.iqexam.review .iqq-fb{display:block}
@media (max-width:1179px){.iqtoc{display:block}.iqlesson>span,.iqexam>span{display:none}}
@media (max-width:800px){
 .iqhero{grid-template-columns:1fr;padding:1.1rem}.iqart{max-width:9rem}.iqhero h1{font-size:1.55rem}
 .iqx-bar{top:0}.iqbar{padding:.5rem .6rem}
 a.iqpromo{grid-template-columns:auto 1fr}.iqpromo .go{display:none}
}
@media print{.iqbar,.iqx-bar,.iqx-nav,.iqq-act,.iqread{display:none!important}}
"""

JS_IQ = r"""
/* ISTQB: khu học riêng. Tiến độ ở ql-istqb, lượt thi đang làm ở ql-istqb-run, ngôn ngữ ở ql-istqb-lang;
   không đọc, không ghi ql-read / ql-grade. Nội dung bài tải từ istqb/<chứng chỉ>.js (cây JSON, dựng bằng createElement) */
var IQ=(function(){
 var M=/*IQM*/,SK='ql-istqb',RK='ql-istqb-run',LK='ql-istqb-lang',SVG='http://www.w3.org/2000/svg';
 var bar=$('#iqbar'),docv=$('#iqv-doc'),nav=$('#iqnav'),shown=null,docId='',loading={},tick=0,RUN=null,said={};
 var S={r:{},p:{},x:{}};
 function fromData(d){var r={};(d.r||[]).forEach(function(i){r[i]=1;});return {r:r,p:d.p||{},x:d.x||{}};}
 try{S=fromData(QLP.iqv(QLP.parseJSON(store.get(SK)||'{}'),{n:0}));}catch(e){}
 try{RUN=JSON.parse(store.get(RK)||'null');if(!RUN||typeof RUN.e!=='string'||!M.exams[RUN.e]||typeof RUN.dl!=='number')RUN=null;else if(!RUN.a||typeof RUN.a!=='object')RUN.a={};}catch(e){RUN=null;}
 function exp(){return {r:Object.keys(S.r).sort(),p:S.p,x:S.x};}
 function save(){return store.set(SK,JSON.stringify(exp()));}
 function saveRun(){if(RUN)store.set(RK,JSON.stringify(RUN));else{try{localStorage.removeItem(RK);}catch(e){}}}
 function say(t){live.textContent='';setTimeout(function(){live.textContent=t;},30);}
 function count(d){var n=(d.r||[]).length+Object.keys(d.p||{}).length;Object.keys(d.x||{}).forEach(function(k){n+=d.x[k].length;});return n;}
 function imp(d,replace){var old=JSON.stringify(exp());if(replace)S={r:{},p:{},x:{}};
  (d.r||[]).forEach(function(i){S.r[i]=1;});Object.keys(d.p||{}).forEach(function(k){S.p[k]=d.p[k];});
  Object.keys(d.x||{}).forEach(function(k){var a=(S.x[k]||[]).slice(),seen={};a.forEach(function(t){seen[t.d+'|'+t.s]=1;});d.x[k].forEach(function(t){if(!seen[t.d+'|'+t.s])a.push(t);});a.sort(function(p,q){return p.d<q.d?-1:1;});S.x[k]=a.slice(-20);});
  if(!save()){S=fromData(JSON.parse(old));return false;}paintAll();return true;}
 /* ngôn ngữ câu hỏi */
 function setLang(v){if(['both','en','vi'].indexOf(v)<0)v='both';if(v==='both')R.removeAttribute('data-iql');else R.setAttribute('data-iql',v);$$('input[name=iql]').forEach(function(i){i.checked=i.value===v;});}
 setLang(store.get(LK)||'both');
 $$('input[name=iql]').forEach(function(i){i.addEventListener('change',function(){if(i.checked){store.set(LK,i.value);setLang(i.value);say('Câu hỏi hiện: '+i.nextElementSibling.textContent+'.');}});});
 /* dựng nội dung từ cây JSON: chỉ createElement / createTextNode, bỏ mọi thuộc tính on* */
 function mk(n,svg){if(typeof n==='string')return D.createTextNode(n);var t=n[0],s=svg||t==='svg',e=s?D.createElementNS(SVG,t):D.createElement(t),a=n[1];
  if(a)Object.keys(a).forEach(function(k){if(/^on/i.test(k)||/^\s*(javascript|data|vbscript):/i.test(a[k])&&(k==='href'||k==='src'))return;e.setAttribute(k==='viewbox'?'viewBox':k,a[k]);});
  for(var i=2;i<n.length;i++)e.appendChild(mk(n[i],s));return e;}
 function load(id,cb){var d=window.IQD&&window.IQD[id];if(d){cb(d);return;}if(loading[id]){loading[id].push(cb);return;}loading[id]=[cb];var s=D.createElement('script');s.src=M.items[id].f;
  s.onload=function(){var q=loading[id]||[],dd=window.IQD&&window.IQD[id];loading[id]=null;if(dd)q.forEach(function(f){f(dd);});else loadFail();};s.onerror=function(){loading[id]=null;loadFail();};D.head.appendChild(s);}
 function loadFail(){docv.textContent='';var b=el('div','empty-state');b.appendChild(el('p',null,'Không tải được nội dung ISTQB.'));b.appendChild(el('p','meta','Kiểm tra kết nối, hoặc giữ nguyên thư mục site/ cùng thư mục istqb/ bên trong rồi tải lại trang.'));docv.appendChild(b);}
 /* thống kê và tô tiến độ */
 /* Mermaid đo kích thước khi vẽ: chỉ vẽ sơ đồ đang hiện (đề thi lúc bắt đầu / xem lại, giải thích lúc mở) */
 function drawVis(root){draw($$('pre.mermaid:not([data-done])',root).filter(function(p){return p.offsetParent!==null;}));}
 function certOf(id){var m=/^istqb-([a-z0-9-]+?)\./.exec(id);return m?m[1]:'';}
 function stats(c){var ls=Object.keys(M.items).filter(function(i){return M.items[i].c===c&&M.items[i].k!=='de-thi-thu';}),rd=ls.filter(function(i){return S.r[i];}).length,pa=0,pk=0,ex=0,best=null;
  Object.keys(S.p).forEach(function(q){if(certOf(q)===c&&M.items[q.replace(/\.q\d+$/,'')]){pa++;if(S.p[q][1])pk++;}});
  Object.keys(M.exams).forEach(function(e){if(M.exams[e].c!==c)return;var a=S.x[e]||[];if(a.length)ex++;a.forEach(function(t){var r=t.s/t.m;if(!best||r>best.r)best={r:r,t:t};});});
  return {ls:ls.length,rd:rd,pa:pa,pk:pk,ex:ex,best:best};}
 function progText(c){var s=stats(c),p=[];if(!s.rd&&!s.pa&&!s.ex)return 'Chưa bắt đầu · '+s.ls+' bài';p.push('Đã đọc '+s.rd+'/'+s.ls+' bài');if(s.pa)p.push('luyện đúng '+s.pk+'/'+s.pa+' câu');
  if(s.best)p.push('thi thử tốt nhất '+s.best.t.s+'/'+s.best.t.m+(s.best.t.ok?' (đỗ)':' (chưa đỗ)'));return p.join(' · ');}
 function paintAll(){$$('.iqprog[data-cert]').forEach(function(p){p.textContent=progText(p.dataset.cert);});
  $$('a.iqcard').forEach(function(a){var id=a.dataset.id,r=!!S.r[id],b=$('.rd',a),bb=$('.iqbest',a),at=S.x[id];a.classList.toggle('read',r);if(b)b.hidden=!r;
   if(bb){if(at&&at.length){var t=at[at.length-1];bb.hidden=false;bb.textContent='Lần gần nhất '+t.s+'/'+t.m+(t.ok?' · đỗ':'');}else bb.hidden=true;}});
  $$('.iqcertv').forEach(function(v){paintWrong(v.dataset.cert,v);});}
 function paintWrong(c,v){var box=$('.iqwrong',v),ol=$('.iqwlist',v),items=[];if(!box)return;ol.textContent='';
  Object.keys(S.p).forEach(function(q){var lid=q.replace(/\.q\d+$/,''),it=M.items[lid];if(certOf(q)!==c||!it||S.p[q][1])return;items.push([lid+'--'+q.slice(lid.length+1),'Câu '+S.p[q][2]+' (luyện tập)',it.t]);});
  Object.keys(M.exams).forEach(function(e){if(M.exams[e].c!==c)return;var a=S.x[e];if(!a||!a.length)return;var t=a[a.length-1];
   if(t.w)items.push([e,'Lượt thi gần nhất sai '+t.w+'/'+t.n+' câu, mở đề để xem lại',M.items[e].t]);});
  items.forEach(function(x){var li=el('li'),a=el('a',null,x[1]);a.href='#'+x[0];li.appendChild(a);li.appendChild(el('span','meta',x[2]));ol.appendChild(li);});
  box.hidden=!items.length;var sm=$('summary',box),rc=$('.rc',sm);if(!rc){rc=el('span','rc');sm.insertBefore(rc,$('.chev',sm));}rc.textContent=items.length+' mục';}
 /* bộ lọc trang chứng chỉ */
 function initCert(v){if(v.dataset.init)return;v.dataset.init='1';var sel={ch:[],k:[],kind:[]},cards=$$('a.iqcard',v);
  function has(list,x){return (' '+list+' ').indexOf(' '+x+' ')>=0;}
  function filt(){var n=0;cards.forEach(function(a){var d=a.dataset,ok=(!sel.ch.length||sel.ch.some(function(x){return has(d.ch,x);}))&&(!sel.k.length||sel.k.some(function(x){return has(d.k,x);}))&&(!sel.kind.length||sel.kind.indexOf(d.kind)>=0);a.hidden=!ok;if(ok)n++;});
   $('.iqcnt',v).textContent='Hiển thị '+n+'/'+cards.length+' mục'+(sel.ch.length+sel.k.length+sel.kind.length?' theo bộ lọc':'');$('.iqnone',v).hidden=n>0;}
  $$('.iqchip',v).forEach(function(b){b.addEventListener('click',function(){var a=sel[b.dataset.g],i=a.indexOf(b.dataset.v);if(i>=0)a.splice(i,1);else a.push(b.dataset.v);b.setAttribute('aria-pressed',i<0);filt();});});
  $('.iqreset',v).addEventListener('click',function(){sel={ch:[],k:[],kind:[]};$$('.iqchip',v).forEach(function(b){b.setAttribute('aria-pressed','false');});filt();});filt();}
 /* câu luyện: chọn, bấm Kiểm tra, hiện đúng/sai và giải thích song ngữ; lưu ql-istqb.p */
 function picked(fs){return $$('input:checked',fs).map(function(i){return i.value;}).sort();}
 function limit(fs,i){var n=+fs.dataset.sel;if(n>1&&i.checked&&picked(fs).length>n){i.checked=false;say('Câu này chọn đúng '+n+' đáp án. Bỏ một lựa chọn trước khi chọn thêm.');}}
 function mark(fs,c,showEx){var ans=fs.dataset.ans.split(','),ch=c?c.split(','):[],ok=c===fs.dataset.ans;
  $$('label.iqo',fs).forEach(function(l){var i=$('input',l),v=i.value,isA=ans.indexOf(v)>=0,isC=ch.indexOf(v)>=0,m=$('.mk',l);i.checked=isC;i.disabled=true;l.classList.toggle('ok',isA);l.classList.toggle('bad',isC&&!isA);
   if(m)m.remove();if(isA||isC)l.appendChild(el('span','mk',isA?(isC?'✓ Đúng, bạn chọn':'✓ Đáp án đúng'):'✗ Bạn chọn'));});
  var fb=$('.iqq-fb',fs);fb.hidden=!showEx;fb.classList.toggle('ok',ok);fb.classList.toggle('bad',!ok);
  $('.iqq-v',fb).textContent=ok?'Đúng rồi!':(ch.length?'Chưa đúng.':'Bỏ trống.')+' Đáp án đúng: '+ans.join(', ')+'.';var mt=$('.iqq-meta',fs);if(mt)mt.hidden=false;return ok;}
 function unmark(fs){$$('label.iqo',fs).forEach(function(l){var i=$('input',l),m=$('.mk',l);i.checked=false;i.disabled=false;l.classList.remove('ok','bad');if(m)m.remove();});$('.iqq-fb',fs).hidden=true;}
 function initPractice(fs,lid){var chk=$('.iqq-check',fs),redo=$('.iqq-redo',fs),n=+fs.dataset.sel,q=fs.dataset.q;
  $$('input',fs).forEach(function(i){i.addEventListener('change',function(){limit(fs,i);chk.disabled=picked(fs).length!==n;});});
  chk.addEventListener('click',function(){var c=picked(fs).join(','),ok=c===fs.dataset.ans;S.p[q]=[c,ok?1:0,+fs.dataset.n];if(!save()){delete S.p[q];toast(FAIL,true);}
   mark(fs,c,true);chk.hidden=true;redo.hidden=false;drawVis(fs);$('.iqq-v',fs).focus();paintScore(lid);paintAll();});
  redo.addEventListener('click',function(){delete S.p[q];save();unmark(fs);chk.hidden=false;chk.disabled=true;redo.hidden=true;$('input',fs).focus();paintScore(lid);paintAll();});
  var st=S.p[q];if(st){mark(fs,st[0],true);chk.hidden=true;redo.hidden=false;}}
 function paintScore(lid){var sc=$('.iqscore',docv);if(!sc)return;var qs=$$('fieldset.iqq',docv),a=0,k=0;qs.forEach(function(fs){var s=S.p[fs.dataset.q];if(s){a++;if(s[1])k++;}});
  sc.textContent='Câu luyện trong bài: đã làm '+a+'/'+qs.length+' · đúng '+k+(a-k?' · sai '+(a-k):'')+'. Chọn đáp án rồi bấm "Kiểm tra" để xem giải thích.';}
 function paintRead(lid){var b=$('.iqread',docv);if(!b)return;var r=!!S.r[lid];b.setAttribute('aria-pressed',r);$('.t',b).textContent=r?'Đã đọc (bấm để bỏ)':'Đánh dấu đã đọc';}
 /* thi thử */
 function fmt(s){s=Math.max(0,Math.round(s));var m=Math.floor(s/60);return (m<10?'0':'')+m+':'+(s%60<10?'0':'')+s%60;}
 function mins(s){var m=Math.ceil(s/60);return m+' phút';}
 function now(){return Date.now();}
 function stamp(){var d=new Date(),p=function(x){return (x<10?'0':'')+x;};return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+' '+p(d.getHours())+':'+p(d.getMinutes());}
 function initExam(box,eid){var E=M.exams[eid],qs=$$('fieldset.iqq',box),intro=$('.iqx-intro',box),run=$('.iqx-run',box),res=$('.iqx-res',box),xb=$('.iqx-bar',box),xn=$('.iqx-nav',box);
  qs.forEach(function(fs,k){var a=el('a',null,String(k+1));a.href='#'+fs.id;a.addEventListener('click',function(e){e.preventDefault();fs.scrollIntoView({block:'start'});var f=$('input:not(:disabled)',fs);if(f)f.focus({preventScroll:true});});xn.appendChild(a);
   $$('input',fs).forEach(function(i){i.addEventListener('change',function(){limit(fs,i);if(RUN&&RUN.e===eid){RUN.a[fs.dataset.n]=picked(fs).join(',');saveRun();paintCount();}});});});
  function paintCount(){var n=0;qs.forEach(function(fs,k){var d=picked(fs).length>0,a=xn.children[k];if(d)n++;a.className=d?'done':'';a.setAttribute('aria-label','Câu '+(k+1)+(d?', đã trả lời':', chưa trả lời'));});$('.iqx-count',box).textContent='Đã trả lời '+n+'/'+qs.length+' câu';return n;}
  function hist(){var h=$('.iqx-hist',box),a=S.x[eid]||[];h.textContent='';if(!a.length)return;h.appendChild(el('h2',null,'Các lượt đã thi'));var ol=el('ol');
   a.slice().reverse().forEach(function(t){var li=el('li',null,t.d+' · '+t.s+'/'+t.m+' điểm · '+(t.ok?'Đỗ':'Chưa đỗ')+' · '+mins(t.u)+' ');var b=el('button','btn','Xem lại');b.type='button';b.addEventListener('click',function(){showResult(t,false);});li.appendChild(b);ol.appendChild(li);});h.appendChild(ol);}
  function resume(){var p=$('.iqx-resume',box),st=$('.iqx-start',box);if(RUN&&RUN.e===eid){var left=(RUN.dl-now())/1000;if(left<=0){finish(true);return;}p.hidden=false;p.textContent='Bạn đang làm dở đề này (còn '+fmt(left)+'). Bấm "Làm tiếp" để quay lại; đồng hồ vẫn chạy khi bạn rời trang.';st.lastChild.textContent='Làm tiếp';}
   else{p.hidden=true;st.lastChild.textContent='Bắt đầu thi';}}
  $('.iqx-start',box).addEventListener('click',function(){if(!(RUN&&RUN.e===eid)){if(RUN&&!confirm('Bạn đang làm dở một đề khác. Bắt đầu đề này sẽ bỏ lượt kia. Tiếp tục?'))return;
    var ext=($('input[value=ext]',intro)||{}).checked,dur=(ext?E.ext:E.min)*60;RUN={e:eid,dl:now()+dur*1000,dur:dur,a:{}};saveRun();said={};}begin();});
  $('.iqx-submit',box).addEventListener('click',function(){var left=qs.length-paintCount();if(left&&!confirm('Còn '+left+' câu chưa trả lời. Nộp bài?'))return;finish(false);});
  $('.iqx-back',box).addEventListener('click',function(){res.scrollIntoView();res.focus({preventScroll:true});});
  function begin(){intro.hidden=true;res.hidden=true;run.hidden=false;box.classList.remove('review');xb.classList.remove('low');$('.iqx-tw',box).hidden=false;$('.iqx-submit',box).hidden=false;$('.iqx-back',box).hidden=true;$('.iqx-count',box).hidden=false;
   qs.forEach(function(fs){unmark(fs);fs.hidden=false;var mt=$('.iqq-meta',fs);if(mt)mt.hidden=true;var c=RUN.a[fs.dataset.n];if(c)c.split(',').forEach(function(v){var i=$('input[value="'+v+'"]',fs);if(i)i.checked=true;});});
   paintCount();drawVis(box);var left=(RUN.dl-now())/1000;say('Bắt đầu làm bài. Còn '+mins(left)+'. Đồng hồ ở thanh trên cùng; trang báo khi còn 10, 5 và 1 phút.');
   clearInterval(tick);tick=setInterval(step,1000);step();window.scrollTo({top:0,behavior:'instant'});$('.iqx-timer',box).parentNode.setAttribute('tabindex','-1');$('.iqx-tw',box).focus({preventScroll:true});}
  function step(){if(!RUN||RUN.e!==eid||!box.isConnected){clearInterval(tick);return;}var left=(RUN.dl-now())/1000,t=$('.iqx-timer',box);t.textContent=fmt(left);
   xb.classList.toggle('low',left<=300);$('.iqx-tl',box).textContent=left<=300?'Sắp hết giờ, còn':'Còn lại';
   [600,300,60].forEach(function(m){if(left<=m&&left>m-5&&!said[m]){said[m]=1;say('Còn '+(m/60)+' phút.');}});
   if(left<=0){clearInterval(tick);finish(true);}}
  function finish(auto){clearInterval(tick);if(!RUN||RUN.e!==eid)return;var a=[],s=0,w=0,ans=RUN.a;
   qs.forEach(function(fs){var c=ans[fs.dataset.n]||'';if(c===fs.dataset.ans)s+=+fs.dataset.pts||1;else w++;a.push(c||'-');});
   var used=Math.min(RUN.dur,Math.round((now()-(RUN.dl-RUN.dur*1000))/1000)),t={d:stamp(),s:s,m:E.m,ok:s>=E.p?1:0,u:Math.max(0,used),a:a.join(';'),w:w,n:qs.length};
   (S.x[eid]=S.x[eid]||[]).push(t);S.x[eid]=S.x[eid].slice(-20);RUN=null;saveRun();if(!save())toast(FAIL,true);paintAll();hist();resume();showResult(t,auto);}
  function showResult(t,auto){var parts=t.a.split(';'),byCh={},byK={};run.hidden=false;intro.hidden=false;box.classList.add('review');$('.iqx-tw',box).hidden=true;$('.iqx-submit',box).hidden=true;$('.iqx-count',box).hidden=true;$('.iqx-back',box).hidden=false;xb.classList.remove('low');
   qs.forEach(function(fs,k){var c=parts[k]==='-'?'':(parts[k]||''),ok=mark(fs,c,true),p=+fs.dataset.pts||1,ch='Chương '+(fs.dataset.ch||'?'),kk=fs.dataset.k||'Không ghi K';
    [[byCh,ch],[byK,kk]].forEach(function(x){var o=x[0][x[1]]=x[0][x[1]]||[0,0,0,0];o[0]+=ok?p:0;o[1]+=p;o[2]+=ok?1:0;o[3]++;});
    var a=xn.children[k];a.className=ok?'ok':'bad';a.setAttribute('aria-label','Câu '+(k+1)+(ok?', đúng':', sai'));});
   res.textContent='';res.hidden=false;var card=el('div','iqres'+(t.ok?'':' fail'));card.appendChild(el('h2',null,(t.ok?'✓ Đỗ':'✗ Chưa đỗ')+(auto?' · hết giờ, bài tự nộp':'')));
   card.appendChild(el('p','big',t.s+'/'+t.m+' điểm'));card.appendChild(el('p',null,'Ngưỡng đỗ '+E.p+'/'+t.m+' điểm ('+Math.floor(100*E.p/t.m)+' %). Đúng '+(t.n-t.w)+'/'+t.n+' câu. Thời gian làm '+mins(t.u)+'. Lượt thi lúc '+t.d+'.'));res.appendChild(card);
   [['Theo chương',byCh],['Theo K-level',byK]].forEach(function(x){res.appendChild(el('h3',null,x[0]));var w=el('div','tblwrap'),tb=el('table'),th=el('thead'),tr=el('tr');w.setAttribute('role','region');w.setAttribute('aria-label','Bảng điểm '+x[0].toLowerCase());w.tabIndex=0;
    ['Nhóm','Câu đúng','Điểm','Tỉ lệ'].forEach(function(h){var c=el('th',null,h);c.scope='col';tr.appendChild(c);});th.appendChild(tr);tb.appendChild(th);var body=el('tbody');
    Object.keys(x[1]).sort().forEach(function(g){var o=x[1][g],r=el('tr'),pc=Math.round(100*o[0]/o[1]);r.appendChild(el('td',null,g));r.appendChild(el('td',null,o[2]+'/'+o[3]));r.appendChild(el('td',null,o[0]+'/'+o[1]));
     var td=el('td',null,pc+' %'+(pc<70?' · nên ôn lại':'')),hb=el('span','iqhb'),f=el('span');hb.setAttribute('aria-hidden','true');f.style.width=pc+'%';hb.appendChild(f);td.appendChild(hb);r.appendChild(td);body.appendChild(r);});
    tb.appendChild(body);w.appendChild(tb);res.appendChild(w);});
   var rv=el('div','iqrv'),b1=el('button','btn pri','Xem lại từng câu'),b2=el('button','btn','Chỉ hiện câu sai'),b3=el('button','btn','Thi lại đề này');[b1,b2,b3].forEach(function(b){b.type='button';rv.appendChild(b);});b2.setAttribute('aria-pressed','false');
   b1.addEventListener('click',function(){var f=qs[0];if(f){f.scrollIntoView();$('legend',f).setAttribute('tabindex','-1');$('legend',f).focus({preventScroll:true});}});
   b2.addEventListener('click',function(){var on=b2.getAttribute('aria-pressed')!=='true';b2.setAttribute('aria-pressed',on);b2.textContent=on?'Hiện mọi câu':'Chỉ hiện câu sai';qs.forEach(function(fs,k){fs.hidden=on&&xn.children[k].className==='ok';});say(on?'Đang chỉ hiện câu sai.':'Đang hiện mọi câu.');});
   b3.addEventListener('click',function(){qs.forEach(function(fs){fs.hidden=false;unmark(fs);});box.classList.remove('review');res.hidden=true;run.hidden=true;intro.hidden=false;resume();$('.iqx-start',box).focus();});
   res.appendChild(rv);drawVis(box);window.scrollTo({top:0,behavior:'instant'});res.scrollIntoView();res.focus({preventScroll:true});say((t.ok?'Đỗ. ':'Chưa đỗ. ')+t.s+' trên '+t.m+' điểm.');}
  hist();resume();}
 /* điều hướng: #istqb, #istqb-<chứng chỉ>, #istqb-<chứng chỉ>.<bài>[--<mục>] */
 function crumb(parts){var c=$('.iqcrumb',bar);c.textContent='';var a=el('a',null,'ISTQB');a.href='#istqb';c.appendChild(a);
  parts.forEach(function(p,i){c.appendChild(D.createTextNode(' › '));if(i<parts.length-1){var x=el('a',null,p[1]);x.href='#'+p[0];c.appendChild(x);}else c.appendChild(D.createTextNode(p[1]));});}
 function hideAll(){$$('.iqv').forEach(function(v){v.hidden=true;});}
 function leave(){R.classList.remove('iq');bar.hidden=true;hideAll();if(nav)nav.removeAttribute('aria-current');}
 function focusTop(v){window.scrollTo({top:0,behavior:'instant'});var h=$('h1',v);if(h)h.focus({preventScroll:true});}
 function openDoc(lid,h){var it=M.items[lid],c=it.c;crumb([['istqb-'+c,M.certs[c].code],[lid,it.t]]);D.title=it.t+' · ISTQB · QA Learning Notes';
  function go(){var t=h.indexOf('--')>0?D.getElementById(h):null;if(t){if(t.tagName==='DETAILS')t.open=true;t.scrollIntoView({block:'start'});}else focusTop(docv);}
  if(docId===lid&&docv.firstChild){go();return;}
  docv.textContent='';docv.appendChild(el('p','meta','Đang tải nội dung…'));
  load(lid,function(tree){if(location.hash.slice(1).split('--')[0]!==lid&&decodeURIComponent(location.hash.slice(1)).split('--')[0]!==lid)return;
   docv.textContent='';tree.forEach(function(n){docv.appendChild(mk(n));});docId=lid;
   var ex=$('.iqexam',docv);if(ex)initExam(ex,lid);else{$$('fieldset.iqq',docv).forEach(function(fs){initPractice(fs,lid);});paintScore(lid);}
   var rb=$('.iqread',docv);if(rb){paintRead(lid);rb.addEventListener('click',function(){var on=!S.r[lid];if(on)S.r[lid]=1;else delete S.r[lid];if(!save()){if(on)delete S.r[lid];else S.r[lid]=1;toast(FAIL,true);return;}paintRead(lid);paintAll();say(on?'Đã đánh dấu đã đọc. '+progText(c)+'.':'Đã bỏ dấu đã đọc.');});}
   $$('pre',docv).forEach(function(p){if(!p.classList.contains('mermaid')&&p.scrollWidth>p.clientWidth+1){p.tabIndex=0;p.setAttribute('role','region');p.setAttribute('aria-label','Khối mã, cuộn ngang để xem hết');}});
   drawVis(docv);go();});}
 function route(lid,h){if(lid!=='istqb'&&lid.indexOf('istqb-')!==0){if(R.classList.contains('iq'))leave();return false;}
  R.classList.add('iq');bar.hidden=false;hideAll();if(nav)nav.setAttribute('aria-current','page');var c=lid.slice(6),v;
  if(lid==='istqb'){v=$('#iqv-home');crumb([]);D.title='Luyện thi ISTQB · QA Learning Notes';paintAll();v.hidden=false;focusTop(v);}
  else if(M.certs[c]&&lid.indexOf('.')<0){v=$('#iqv-'+c);crumb([[lid,M.certs[c].code]]);D.title=M.certs[c].code+' · ISTQB · QA Learning Notes';initCert(v);paintAll();v.hidden=false;focusTop(v);}
  else if(M.items[lid]){docv.hidden=false;openDoc(lid,h);}
  else{docv.hidden=false;docId='';docv.textContent='';var b=el('div','empty-state');b.appendChild(el('p',null,'Không tìm thấy mục ISTQB này.'));var a=el('a',null,'Về trang ISTQB');a.href='#istqb';b.appendChild(a);docv.appendChild(b);crumb([]);}
  return true;}
 q.addEventListener('input',function(){if(R.classList.contains('iq')&&q.value.trim()){history.pushState(null,'',location.pathname+location.search);route();}});
 paintAll();
 return {route:route,exp:exp,imp:imp,count:count};
})();
"""

# phần kiểm tra trong bộ đọc mã nhập (QLP): mục "iq" của file tiến độ, bỏ qua mục sai và đếm
JS_IQV = r"""
 var IQID=/^istqb-[a-z0-9][a-z0-9.-]{0,150}$/,IQQ=/^istqb-[a-z0-9][a-z0-9.-]{0,150}\.q\d{1,3}$/,ANS=/^[a-h](,[a-h]){0,3}$/;
 function iqv(o,sk){if(!isObj(o))fail('tiến độ ISTQB không đúng dạng');var r=[],p=Object.create(null),x=Object.create(null);
  if(o.r!==undefined){if(!Array.isArray(o.r)||o.r.length>MAXIDS)fail('tiến độ ISTQB không đúng dạng');o.r.forEach(function(i){if(typeof i==='string'&&IQID.test(i)&&r.indexOf(i)<0)r.push(i);else sk.n++;});}
  if(o.p!==undefined){if(!isObj(o.p))fail('tiến độ ISTQB không đúng dạng');var pk=Object.keys(o.p);if(pk.length>5000)fail('quá nhiều mục');
   pk.forEach(function(k){var v=o.p[k];if(IQQ.test(k)&&Array.isArray(v)&&v.length===3&&(v[0]===''||typeof v[0]==='string'&&ANS.test(v[0]))&&(v[1]===0||v[1]===1)&&typeof v[2]==='number'&&v[2]%1===0&&v[2]>0&&v[2]<1000)p[k]=[v[0],v[1],v[2]];else sk.n++;});}
  if(o.x!==undefined){if(!isObj(o.x))fail('tiến độ ISTQB không đúng dạng');var xk=Object.keys(o.x);if(xk.length>500)fail('quá nhiều mục');
   xk.forEach(function(k){var a=o.x[k];if(!IQID.test(k)||!Array.isArray(a)){sk.n++;return;}var ok=[];a.slice(-20).forEach(function(t){var I=function(v,mx){return typeof v==='number'&&v%1===0&&v>=0&&v<=mx;};
    if(isObj(t)&&typeof t.d==='string'&&/^[0-9: -]{10,20}$/.test(t.d)&&I(t.s,999)&&I(t.m,999)&&t.m>0&&(t.ok===0||t.ok===1)&&I(t.u,99999)&&typeof t.a==='string'&&t.a.length<=800&&/^[a-h,;-]*$/.test(t.a)&&I(t.w,999)&&I(t.n,999))
     ok.push({d:t.d,s:t.s,m:t.m,ok:t.ok,u:t.u,a:t.a,w:t.w,n:t.n});else sk.n++;});if(ok.length)x[k]=ok;});}
  return {r:r,p:p,x:x};}
"""

IQ_PARSER_TEST_JS = r"""
(async () => {
  const o = {};
  const iq = {r: ['istqb-ctfl.ly-thuyet.ch01', 'bad id', 'istqb-ctfl.ly-thuyet.ch01'], p: {'istqb-ctfl.ly-thuyet.ch01.q3': ['b,e', 0, 3],
    'istqb-ctfl.x.q1': ['z', 1, 1], '__proto__': ['a', 1, 1]}, x: {'istqb-ctfl.de-thi-thu.de-01': [{d: '2026-12-25 14:30', s: 30, m: 40, ok: 1, u: 2900, a: 'a;b,e;-', w: 10, n: 40},
    {d: '<img>', s: 1, m: 40, ok: 1, u: 1, a: '', w: 0, n: 40}]}};
  const enc = await QLP.encode({r: ['t.a'], w: {}, k: {}, iq: iq});
  const back = await QLP.decode(enc, known);
  o.iqRoundtrip = [back.r, back.iq.r, Object.keys(back.iq.p), Object.keys(back.iq.x), back.iq.x['istqb-ctfl.de-thi-thu.de-01'].length, back.skipped];
  const old = QLP.validate(QLP.parseJSON('{"v":1,"r":["t.a"]}'), known);
  o.iqOld = old.iq === null && old.r.length === 1;
  try { QLP.validate(QLP.parseJSON('{"v":1,"r":[],"iq":[1]}'), known); o.iqBad = 'ok'; } catch (e) { o.iqBad = e.ql ? 'rejected' : 'crash'; }
  console.log(JSON.stringify(o));
})();
"""


def contrast(a: str, b: str) -> float:
    def lum(h: str) -> float:
        cs = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        cs = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in cs]
        return 0.2126 * cs[0] + 0.7152 * cs[1] + 0.0722 * cs[2]
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# cặp (chữ, nền) trong bảng token: chữ cần 4,5:1; cặp viền/vòng focus của điều khiển cần 3:1 (WCAG 1.4.11)
PAIRS = [("fg", "bg"), ("fg", "card"), ("fg", "card2"), ("mut", "card"), ("mut", "bg"), ("mut", "card2"), ("mut", "neubg"),
         ("link", "card"), ("link", "bg"), ("link", "accbg"), ("ok", "okbg"), ("warn", "warnbg"), ("bad", "badbg"),
         ("ok", "card"), ("neu", "neubg"), ("neu", "card"), ("acc", "accbg"), ("acc", "card"), ("acc", "bg"),
         ("accfg", "acc"), ("barfg", "barbg"), ("mut", "barbg"), ("barfg", "bar2"), ("mut", "bar2"), ("fg", "code"), ("fg", "mark"), ("fg", "neubg"),
         ("fg", "accbg"), ("fg", "okbg"), ("case", "casebg"), ("fg", "casebg"), ("op", "opbg"), ("fg", "opbg"),
         ("pit", "pitbg"), ("fg", "pitbg"), ("link", "casebg"), ("link", "opbg"), ("link", "pitbg"),
         ("fg", "hero1"), ("fg", "hero2"), ("acc", "hero1"), ("fg", "warnbg"), ("warn", "card")]
UI_PAIRS = [("ctl", "card"), ("ctl", "bg"), ("ctl", "barbg"), ("ctl", "bar2"), ("focus", "card"), ("focus", "bg"),
            ("focus", "barbg"), ("focus", "bar2"), ("focus", "accbg")]
MM_TEXT = [("primaryTextColor", "primaryColor"), ("secondaryTextColor", "secondaryColor"),
           ("tertiaryTextColor", "tertiaryColor"), ("textColor", "background"), ("textColor", "clusterBkg"),
           ("noteTextColor", "noteBkgColor"), ("actorTextColor", "actorBkg"), ("labelTextColor", "labelBoxBkgColor"),
           ("textColor", "edgeLabelBackground")] + [(f"pieSectionTextColor", f"pie{k}") for k in range(1, 9)] + [
           (f"cScaleLabel{k}", f"cScale{k}") for k in range(12)] + [(f"quadrant{k}TextFill", f"quadrant{k}Fill")
                                                                    for k in range(1, 5)] + [
           # Gantt: chữ trong thanh việc, chữ nằm ngoài thanh đè lên dải ngày nghỉ và nền các hàng mục
           ("taskTextColor", "taskBkgColor"), ("taskTextDarkColor", "activeTaskBkgColor"),
           ("taskTextDarkColor", "doneTaskBkgColor"), ("taskTextDarkColor", "critBkgColor"),
           ("taskTextOutsideColor", "excludeBkgColor"), ("taskTextOutsideColor", "sectionBkgColor"),
           ("taskTextOutsideColor", "altSectionBkgColor"), ("taskTextOutsideColor", "sectionBkgColor2"),
           ("taskTextOutsideColor", "background"), ("titleColor", "background")]


def blend(top: str, under: str, alpha: float) -> str:
    """Màu thấy được khi lớp `top` có độ mờ `alpha` nằm trên `under`."""
    a = [int(top[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(under[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * alpha + y * (1 - alpha)):02x}" for x, y in zip(a, b))


def contrast_pairs() -> list[tuple[str, str, str, float]]:
    """Mọi cặp màu cần đo: (tên, chữ hoặc viền, nền, ngưỡng)."""
    out = []
    for name, pal in (("sáng", LIGHT), ("tối", DARK)):
        out += [(f"{name}: {f} trên {b}", pal[f], pal[b], 4.5) for f, b in PAIRS]
        out += [(f"{name}: {f} trên {b} (viền điều khiển)", pal[f], pal[b], 3.0) for f, b in UI_PAIRS]
    for topic, (_, lt, dk) in list(TOPIC_STYLE.items()) + [("mặc định", TOPIC_DEFAULT)]:
        for name, pal, (tc, tt, _tb) in (("sáng", LIGHT, lt), ("tối", DARK, dk)):
            out += [(f"{name}: chủ đề {topic} chữ trên thẻ", tc, pal["card"], 4.5),
                    (f"{name}: chủ đề {topic} chữ trên nền chủ đề", tc, tt, 4.5),
                    (f"{name}: chủ đề {topic} chữ trên nền trang", tc, pal["bg"], 4.5),
                    (f"{name}: chủ đề {topic} chữ trên thẻ đã đọc", tc, pal["card2"], 4.5),
                    (f"{name}: chủ đề {topic} chữ thường trên nền chủ đề", pal["fg"], tt, 4.5),
                    (f"{name}: chủ đề {topic} link trên nền chủ đề", pal["link"], tt, 4.5),
                    (f"{name}: chủ đề {topic} chữ phụ trên nền chủ đề", pal["mut"], tt, 4.5),
                    (f"{name}: chủ đề {topic} chữ nhấn trên nền chủ đề", pal["acc"], tt, 4.5),
                    # vòng trang trí góc đầu bài: viền chủ đề 35% phủ lên nền chủ đề, tiêu đề có thể chạy qua
                    (f"{name}: chủ đề {topic} tiêu đề trên vòng trang trí", pal["fg"], blend(_tb, tt, .35), 4.5)]
    for name, pal in (("sáng", {**LIGHT, **IQ_LIGHT}), ("tối", {**DARK, **IQ_DARK})):  # khu ISTQB
        out += [(f"{name}: ISTQB {f} trên {b}", pal[f], pal[b], 4.5) for f, b in IQ_PAIRS + [("card", "iq"), ("goldfg", "card")]]
        out += [(f"{name}: ISTQB {f} trên {b} (viền, vòng focus)", pal[f], pal[b], 3.0) for f, b in IQ_UI_PAIRS]
    for _f, (cid, _c, _n, lt, dk) in IQ_CERTS.items():
        for name, pal, (tc, tt, tb) in (("sáng", {**LIGHT, **IQ_LIGHT}, lt), ("tối", {**DARK, **IQ_DARK}, dk)):
            out += [(f"{name}: ISTQB {cid} chữ trên thẻ", tc, pal["card"], 4.5), (f"{name}: ISTQB {cid} chữ trên nền", tc, tt, 4.5),
                    (f"{name}: ISTQB {cid} chữ thường trên nền", pal["fg"], tt, 4.5), (f"{name}: ISTQB {cid} chữ VI trên nền", pal["vi"], tt, 4.5),
                    (f"{name}: ISTQB {cid} link trên nền", pal["link"], tt, 4.5), (f"{name}: ISTQB {cid} chữ phụ trên nền", pal["mut"], tt, 4.5),
                    (f"{name}: ISTQB {cid} tiêu đề trên vòng trang trí", pal["fg"], blend(tb, tt, .35), 4.5)]
    for name, v in (("sáng", MM_VARS["light"]), ("tối", MM_VARS["dark"])):
        out += [(f"{name}: Mermaid {f} trên {b}", v[f], v[b], 4.5) for f, b in MM_TEXT]
        out.append((f"{name}: Mermaid lineColor trên nền", v["lineColor"], v["background"], 3.0))
    return out


def contrast_report() -> list[str]:
    return [f"{label} = {contrast(a, b):.2f} (cần {need:g}:1)" for label, a, b, need in contrast_pairs()
            if contrast(a, b) < need]


def ico(name: str, cls: str = "i") -> str:
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def topic_icon(topic: str) -> str:
    return TOPIC_STYLE.get(topic, TOPIC_DEFAULT)[0]


LEVEL_ICON = {"co-ban": "lv1", "trung-binh": "lv2", "nang-cao": "lv3"}


def badges(les: Lesson) -> str:
    out = []
    if les.level:
        out.append(f'<span class="b lv-{les.level}">{LEVELS[les.level]}</span>')
    for t in les.types:
        out.append(f'<span class="b ty">{TYPES[t]}</span>')
    if les.qa_count and "tu-kiem" in les.types:
        out.append(f'<span class="b ty">{les.qa_count} mục gập</span>')
    if les.expect:
        out.append(f'<span class="b ex" title="Cấp kỳ vọng trong nghề, không phải độ khó bài">Kỳ vọng: {esc(les.expect)}</span>')
    if les.time:
        out.append(f'<span class="b tm">{esc(les.time)}</span>')
    return "".join(out)


READ_BADGE = '<span class="b rd" hidden>Đã đọc</span>'


def load_path(lessons: list[Lesson], path_file: Path = PATH_FILE) -> tuple[dict, list[str]]:
    """Đọc lộ trình học (scripts/lo-trinh.json); bỏ và cảnh báo đường dẫn không còn bài tương ứng."""
    if not path_file.exists():
        return {}, []
    data = json.loads(path_file.read_text(encoding="utf-8"))
    by_src = {les.src: les for les in lessons if not les.src.endswith("README.md")}
    warn, blocks = [], []
    for b in data.get("blocks", []):
        items = [by_src[p] for p in b.get("lessons", []) if p in by_src]
        warn += [f"lộ trình khối {b.get('id')}: không có bài {p}" for p in b.get("lessons", []) if p not in by_src]
        if items:
            blocks.append({**b, "items": items})
    total = sum(len(b["items"]) for b in blocks)
    k = 0
    for b in blocks:
        for les in b["items"]:
            k += 1
            les.path = f"khối {b['id']}, bài {k}/{total}"
    return {**data, "blocks": blocks, "total": total}, warn


def path_html(path: dict) -> str:
    """Mục "Lộ trình học": thứ tự gợi ý theo khối; dấu đã đọc do JS tô theo localStorage."""
    if not path:
        return ""
    parts, k = [], 0
    for b in path["blocks"]:
        lis = []
        for les in b["items"]:
            k += 1
            tl = TOPIC_LABELS.get(les.topic, les.topic)
            lis.append(f'<li data-topic="{les.topic}" data-tl="{esc(tl)}"><span class="cp" aria-hidden="true">'
                       f'<span class="n">{k}</span>{ico("check")}</span>'
                       f'<a href="#{les.id}" data-path="{les.id}">{esc(les.title)}</a> '
                       f'<span class="meta">{esc(tl)}</span>'
                       f'<span class="badges">{badges(les)}{READ_BADGE}</span>'
                       '<span class="here-tag" hidden>Bạn đang ở đây</span></li>')
        parts.append(f'<li class="stage" data-stage><span class="stage-no" aria-hidden="true">{esc(b["id"])}</span>'
                     '<div class="stage-card"><div class="stage-top">'
                     f'<h2 id="lo-trinh--khoi-{esc(b["id"])}">Khối {esc(b["id"])}. {esc(b["title"])}</h2>'
                     f'<span class="stage-prog">{len(b["items"])} bài</span></div>'
                     f'<p class="meta">{ico("clock")} {len(b["items"])} bài, {esc(b.get("time", ""))}</p>'
                     f'<p>{esc(b.get("goal", ""))}</p><ol class="path" role="list">{"".join(lis)}</ol></div></li>')
    parts.append(f'<li class="stage finish"><span class="stage-no" aria-hidden="true">{ico("trophy")}</span>'
                 f'<div class="stage-card">{mascot()}<span>Đích: xong {path["total"]} bài của giai đoạn này. Ôn lại bằng bộ câu hỏi ôn tập nhé!</span></div></li>')
    return (
        '<div class="lesson-view" id="v-lo-trinh"><div class="lesson solo"><article aria-labelledby="h-lo-trinh">'
        f'<header class="lhead">{ico("map", "i wm")}<nav class="crumb" aria-label="Vị trí"><a href="#">Tất cả bài</a> › Lộ trình học</nav>'
        f'<p class="ltopic"><span class="tico">{ico("map")}</span>Bản đồ hành trình</p>'
        f'<h1 id="h-lo-trinh" tabindex="-1">Lộ trình học</h1><p class="lead">{esc(path.get("title", ""))}: '
        f'{path["total"]} bài trong {len(path["blocks"])} khối, đọc theo thứ tự; khối sau dựa trên khối trước.</p></header>'
        f'<p class="meta">{esc(path.get("pace", ""))} Mục Tra cứu nhanh và các bài cơ bản không nằm trong lộ trình; '
        'đọc khi cần ôn lại một khái niệm.</p><p id="pathnext" class="pathbox" hidden></p>'
        f'<ol class="journey" role="list">{"".join(parts)}</ol></article><span></span></div></div>')


def about_html(n_lessons: int, n_topics: int, iq: bool = False) -> str:
    """Mục "Giới thiệu": trang là gì, cách lọc và tìm, quy ước. Chứa đúng một link tới repo."""
    lv = "".join(f'<span class="b lv-{k}">{v}</span> ' for k, v in LEVELS.items())
    return (
        '<div class="lesson-view about" id="v-gioi-thieu"><div class="lesson solo"><article aria-labelledby="h-gioi-thieu">'
        '<header class="lhead"><nav class="crumb" aria-label="Vị trí"><a href="#">Tất cả bài</a> › Giới thiệu</nav>'
        f'<p class="ltopic"><span class="tico">{ico("info")}</span>Về trang học</p>'
        '<h1 id="h-gioi-thieu" tabindex="-1">Giới thiệu</h1>'
        '<p class="lead">Trang học sinh tự động từ bộ ghi chú tự học kiểm thử phần mềm (QA/QC) bằng tiếng Việt.</p></header>'
        '<h2 id="gioi-thieu--trang-nay-la-gi">Trang này là gì</h2>'
        f'<p>Mỗi bài trên trang là một file markdown trong repo ghi chú; trang chỉ trình bày lại nội dung đó, hiện có {n_lessons} bài '
        f'trong {n_topics} chủ đề. Danh mục thực hành kiểm thử hiện đại được tách thành một mục tra cứu nhanh cho mỗi khái niệm. '
        'Thuật ngữ chuyên ngành giữ tiếng Anh. Nếu chưa biết bắt đầu từ đâu, mở <a href="#lo-trinh">Lộ trình học</a>.</p>'
        '<p>Trang là trang tĩnh: không có tài khoản, không gửi dữ liệu đi đâu, không tải gì từ máy chủ khác. Giao diện sáng hoặc tối '
        'danh sách bài đã đọc và câu tự chấm chỉ lưu trong trình duyệt bạn đang dùng (localStorage); xóa dữ liệu trang web là mất. '
        'Xem <a href="#gioi-thieu--tien-do">cách chuyển tiến độ sang máy khác</a>.</p>'
        '<h2 id="gioi-thieu--cach-loc-va-tim">Cách lọc và tìm</h2><ul>'
        '<li><strong>Lọc</strong>: bấm chip ở cột trái theo chủ đề, cấp độ, loại bài hoặc tiến độ. Trong một nhóm, các chip là "hoặc"; '
        'giữa các nhóm là "và". Số trên chip là số bài; "Bỏ mọi bộ lọc" đưa về ban đầu. Trên màn hình hẹp, bộ lọc gập trong nút '
        '"Bộ lọc" phía trên danh sách bài.</li>'
        '<li><strong>Tìm</strong>: gõ <kbd>/</kbd> để vào ô tìm, <kbd>Esc</kbd> để xóa. Tìm trong toàn bộ nội dung bài, không phân biệt dấu '
        '("phan vung" khớp "phân vùng"). Kết quả xếp theo mức liên quan: khớp tiêu đề bài, rồi tiêu đề mục, rồi cả cụm trong thân bài, '
        'cuối cùng là bài chỉ chứa đủ các từ rời. Đặt cụm trong ngoặc kép ("giá trị biên") để chỉ lấy bài có đúng cụm đó. '
        'Thẻ bài hiện đoạn khớp được tô màu và số lần khớp.</li>'
        '<li><strong>Đã đọc</strong>: cuối mỗi bài có nút "Đánh dấu đã đọc". Trang chủ và cột trái đếm số bài đã đọc; chip "Chưa đọc" và "Đã đọc" '
        'lọc theo tiến độ. Lộ trình học hiện thành bản đồ hành trình: bài đã đọc có dấu tích, bài nên học tiếp ghi "Bạn đang ở đây"; '
        'thẻ "Học tiếp" ở trang chủ mở thẳng bài đó.</li>'
        '<li><strong>Câu hỏi và lời giải</strong>: mỗi câu hỏi tự kiểm là một thẻ ghi nhớ, đáp án nằm trong khối gập. Tự trả lời trước rồi mới lật thẻ; '
        'nút "Mở tất cả" mở cả mục. Lật thẻ xong, tự chấm "Đúng" hoặc "Cần ôn"; câu cần ôn hiện thành danh sách "Câu cần ôn" ở trang chủ.</li>'
        '<li><strong>Đọc bài</strong>: thanh màu trên cùng cho biết đã đọc tới đâu. Trên màn hình rộng, cột trái là "Bài trong chủ đề", '
        'cột phải là mục lục tô mục đang đọc; trên màn hình vừa và nhỏ, nút nổi "Mục lục" mở cả hai. Sơ đồ rộng cuộn ngang được; '
        'nút "Phóng to" mở sơ đồ cỡ thật. Khung màu đánh dấu tình huống minh họa, nhận định của tác giả và lỗi hay gặp.</li>'
        '<li><strong>Chuyển bài</strong>: "Bài trước" và "Bài sau" đi theo thứ tự chủ đề, hoặc theo danh sách chip đang lọc '
        '(thanh chuyển bài ghi rõ khi đó); ô tìm không làm đổi thứ tự này. Bài thuộc lộ trình thì "Tiếp theo" đi theo lộ trình; '
        'đánh dấu đã đọc xong, thẻ "Tiếp theo" trỏ đúng bài đó. Mọi thao tác dùng được bằng bàn phím '
        '(<kbd>Tab</kbd>, <kbd>Enter</kbd>, <kbd>Space</kbd>).</li></ul>'
        '<h2 id="gioi-thieu--tien-do">Tiến độ và chuyển sang máy khác</h2>'
        '<p>Bài đã đọc và câu tự chấm chỉ nằm trong trình duyệt của máy này; trang không có tài khoản và không gửi tiến độ đi đâu. '
        'Muốn học tiếp trên máy khác (điện thoại, máy ở công ty), chuyển tiến độ bằng một trong hai cách:</p><ol>'
        '<li><strong>Link hoặc mã</strong>: bấm "Tạo link", rồi mở link đó trên máy kia (gửi cho chính mình qua tin nhắn hoặc email). '
        'Trang hỏi lại trước khi nhập: gộp với tiến độ đang có, hoặc thay thế. Mã nằm sau dấu # nên không gửi tới máy chủ.</li>'
        '<li><strong>File JSON</strong>: bấm "Tải file tiến độ", chép file sang máy kia, rồi "Chọn file để nhập".</li></ol>'
        '<p>Link và mã chứa danh sách bài đã đọc của bạn; ai có link đều nhập được tiến độ đó, nên chỉ gửi cho chính mình.</p>'
        + ('<p>Tiến độ ở khu <a href="#istqb">Luyện thi ISTQB</a> (bài đã đọc, câu luyện, các lượt thi thử) đi kèm trong cùng link và '
           'file; file cũ chưa có phần ISTQB vẫn nhập được và không làm mất tiến độ ISTQB.</p>' if iq else '')
        + 
        '<div class="xfer" id="xfer" hidden><div class="xrow"><button type="button" class="btn pri" id="x-make">Tạo link</button>'
        '<button type="button" class="btn" id="x-file">Tải file tiến độ</button>'
        '<input type="file" id="x-pick" class="sr" accept=".json,application/json"><label class="btn" for="x-pick">Chọn file để nhập</label></div>'
        '<div class="xout" id="x-out" hidden><label for="x-link">Link chuyển tiến độ</label><div class="xrow">'
        '<input id="x-link" readonly><button type="button" class="btn" id="x-copylink">Sao chép link</button></div>'
        '<label for="x-code">Mã (dán vào ô nhập ở máy kia)</label><div class="xrow">'
        '<input id="x-code" readonly><button type="button" class="btn" id="x-copycode">Sao chép mã</button></div></div>'
        '<label for="x-in">Nhập bằng mã hoặc link</label><div class="xrow"><input id="x-in" autocomplete="off" '
        'placeholder="Dán mã QL1… hoặc link có #import=" spellcheck="false"><button type="button" class="btn" id="x-go">Nhập</button></div>'
        '<p class="meta" id="x-msg" role="status" aria-live="polite"></p></div>'
        '<noscript><p class="meta">Cần bật JavaScript để chuyển tiến độ.</p></noscript>'
        '<h2 id="gioi-thieu--quy-uoc">Quy ước</h2><dl>'
        f'<dt>Cấp độ</dt><dd>{lv}độ khó của bài học, kata hoặc bộ câu hỏi (kata ghi là độ khó). Mục tra cứu nhanh không mang cấp độ này; '
        'chúng có nhãn riêng <span class="b ex">Kỳ vọng: Junior</span> là cấp trong nghề được kỳ vọng biết khái niệm, '
        'lấy từ bảng tóm tắt của file tổng quan.</dd>'
        '<dt>Loại bài</dt><dd><strong>Tổng quan</strong> giới thiệu một chủ đề; <strong>Khái niệm</strong> là bài học; '
        '<strong>Kata</strong> là bài luyện có đề và lời giải; <strong>Câu hỏi tự kiểm</strong> là bài có mục câu hỏi tự kiểm '
        'hoặc bộ câu hỏi ôn tập; <strong>Tra cứu nhanh</strong> là mục ngắn 10–15 dòng của danh mục thực hành kiểm thử hiện đại, '
        'xếp sau các chủ đề chính và gập sẵn.</dd>'
        '<dt>Thời gian</dt><dd>"phút đọc" là thời gian đọc bài; "phút làm" là thời gian tự làm kata hoặc bộ câu hỏi trước khi xem đáp án.</dd>'
        '<dt>Nguồn</dt><dd>Sự kiện có ngày tháng, luật, phiên bản chuẩn và chủ sở hữu công cụ đều dẫn link nguồn ngay tại chỗ; '
        'khái niệm ISTQB dẫn theo số mục của syllabus.</dd>'
        '<dt>Nhận định</dt><dd>Câu ghi là "nhận định" là nhận định của tác giả, tổng hợp từ tài liệu đã học và các đồ án thực hành; '
        'không phải số liệu khảo sát hay chuẩn. Tình huống trong bài là minh họa tự dựng.</dd></dl>'
        '<h2 id="gioi-thieu--ma-nguon">Mã nguồn</h2>'
        f'<p>Ghi chú markdown và script sinh trang nằm trong repo <a href="{REPO_URL}" rel="noopener" target="_blank">'
        'qa-learning-notes trên GitHub</a>. Trang được sinh lại mỗi khi repo cập nhật.</p>'
        '</article><span></span></div></div>')


def build(notes: Path, iq: dict | None = None) -> tuple[str, dict, set[str], list[str]]:
    lessons, info = collect(notes)
    files, missing = render_all(lessons, notes)
    path, path_warn = load_path(lessons)
    topics = info["topics"]
    root = info["root"]
    rtitle = re.sub(r"^#\s+", "", root[0]).strip()
    rlead = first_para(root)
    by_topic: dict[str, list[Lesson]] = {}
    for les in lessons:
        by_topic.setdefault(les.topic, []).append(les)
    for t in by_topic:
        by_topic[t].sort(key=lambda x: x.order)
    ordered = [les for t in topics for les in by_topic.get(t, [])]

    js = page_js(iq["manifest"] if iq else None)

    def chip(group: str, value: str, label: str, count: int, topic: str = "") -> str:
        lead = f' data-topic="{topic}">{ico(topic_icon(topic))}' if topic else ">"
        return (f'<button type="button" class="chip" data-g="{group}" data-v="{value}" aria-pressed="false"{lead}'
                f'{ico("check", "i ck")}{esc(label)}<span class="c"><span class="sr">, </span><span class="n">{count}</span>'
                f'<span class="sr"> bài</span></span></button>')

    topic_chips = "".join(chip("topic", t, topics[t]["title"], len(by_topic.get(t, [])), t) for t in topics)
    level_chips = "".join(chip("level", k, v, sum(1 for x in lessons if x.level == k)) for k, v in LEVELS.items())
    type_chips = "".join(chip("type", k, v, sum(1 for x in lessons if k in x.types)) for k, v in TYPES.items())
    read_chip = chip("read", "unread", "Chưa đọc", len(lessons)) + chip("read", "read", "Đã đọc", 0)

    grid, ref = [], []
    for t in topics:
        items = by_topic.get(t, [])
        note = ' <span class="meta empty">chưa có nội dung</span>' if topics[t]["empty"] else ""
        dest = ref if t in REFERENCE_TOPICS else grid
        short = esc(TOPIC_SHORT.get(t, topics[t]["title"]))
        dest.append(f'<h2 class="topic-h" data-topic="{t}"><span class="tico">{ico(topic_icon(t))}</span>'
                    f'{esc(topics[t]["title"])} <span class="meta">{len(items)} bài</span>{note}</h2>')
        for les in items:
            dest.append(
                f'<a class="card" href="#{les.id}" data-id="{les.id}" data-topic="{les.topic}" data-level="{les.level}" '
                f'data-types="{" ".join(les.types)}" data-title="{esc(les.title)}">'
                f'<span class="tchip">{ico(topic_icon(t))}{short}</span><h3>{esc(les.title)}</h3>'
                f'<p>{esc(les.summary)}</p><div class="badges">{badges(les)}{READ_BADGE}</div></a>')

    flat = [les for b in path.get("blocks", []) for les in b["items"]] if path else []
    views = []
    for les in ordered:
        pathbox = ""
        if les.path:  # chỉ ghi vị trí; "bài tiếp theo" duy nhất nằm ở thanh chuyển bài và thẻ sau khi đánh dấu (UX-10)
            last = " Đây là bài cuối của lộ trình." if flat.index(les) + 1 == len(flat) else ""
            pathbox = f'<p class="pathbox"><a href="#lo-trinh">Lộ trình học</a>: {esc(les.path)}.{last}</p>'
        toc = "".join(f'<li class="l{lv}"><a href="#{hid}">{esc(re.sub(r"[`*]", "", tx))}</a></li>' for lv, tx, hid in les.toc)
        group = f' · {esc(les.group)}' if les.group else ""
        tnav = (f'<nav class="toc" aria-label="Mục lục bài"><h2>{ico("list")}Trong bài</h2><ul>{toc}</ul></nav>'
                if toc else "<span></span>")
        views.append(
            f'<div class="lesson-view" id="v-{les.id}" data-topic="{les.topic}"><div class="lesson"><article aria-labelledby="h-{les.id}">'
            f'<header class="lhead">{ico(topic_icon(les.topic), "i wm")}<nav class="crumb" aria-label="Vị trí"><a href="#">Tất cả bài</a> › {esc(topics[les.topic]["title"])}{group}</nav>'
            f'<p class="ltopic"><span class="tico">{ico(topic_icon(les.topic))}</span>{esc(topics[les.topic]["title"])}</p>'
            f'<h1 id="h-{les.id}" tabindex="-1">{esc(les.title)}</h1><div class="badges">{badges(les)}</div></header>'
            f'{les.html}{pathbox}'
            f'<div class="donebox"><div class="dq"><p>Đọc xong bài này? Đánh dấu để theo dõi tiến độ.</p>'
            f'<button type="button" class="readbtn" data-id="{les.id}" aria-pressed="false" hidden>{ico("checkc")}'
            '<span class="t">Đánh dấu đã đọc</span></button></div><div class="nextstep" hidden></div></div>'
            f'<p class="meta src">File trong repo: <code>{esc(les.src)}</code></p>'
            f'<nav class="pager" aria-label="Chuyển bài"></nav></article>{tnav}</div></div>')

    ring = ('<div class="ringbox" id="ringbox" hidden><svg class="ring" viewBox="0 0 84 84" role="img" aria-label="Đã đọc">'
            '<defs><linearGradient id="ringgrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fd7f9a"/>'
            '<stop offset="1" stop-color="#da8bd3"/></linearGradient></defs>'
            '<circle class="tr" cx="42" cy="42" r="34"/><circle class="vl" cx="42" cy="42" r="34"/>'
            '<text x="42" y="47" text-anchor="middle" aria-hidden="true">0%</text></svg>'
            '<div><p class="rt"><strong>Đã đọc 0 bài</strong></p><p class="meta">Lưu trong trình duyệt này · <a href="#gioi-thieu--tien-do">Chuyển sang máy khác</a></p></div></div>')
    page = (
        '<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,">'
        f'<meta http-equiv="Content-Security-Policy" content="{csp(js)}">'
        f'<title>{esc(rtitle)}</title><meta name="description" content="{esc(rlead)}">'
        f'<style>{CSS}{iq_css() if iq else ""}</style></head><body>{sprite()}{iq_sprite() if iq else ""}'
        '<a class="skip" href="#main">Bỏ qua tới nội dung</a><div class="readprog" id="readprog" aria-hidden="true"></div>'
        f'<header class="bar"><a class="brand" href="#"><span class="logo"><svg aria-hidden="true"><use href="#cat"/></svg></span>{esc(rtitle)}</a>'
        f'<div class="search" role="search">{ico("search")}<label class="sr" for="q">Tìm trong toàn bộ bài</label>'
        '<input id="q" type="search" placeholder="Tìm: phân vùng, flaky, verification…" autocomplete="off"><kbd aria-hidden="true">/</kbd>'
        '<button type="button" class="qclear" id="qclear" aria-label="Xóa tìm kiếm" hidden>×</button></div>'
        '<nav class="navs" aria-label="Trang">'
        f'{"<a class=nav href=#lo-trinh>" + ico("map") + "Lộ trình học</a>" if path else ""}'
        f'{"<a class=nav id=iqnav href=#istqb>" + iq_ico("seal") + "ISTQB</a>" if iq else ""}'
        f'<a class="nav" href="#gioi-thieu">{ico("info")}Giới thiệu</a>'
        f'<button type="button" id="theme" data-mode="auto">{ico("auto", "i m-auto")}{ico("sun", "i m-light")}{ico("moon", "i m-dark")}'
        '<span class="t">Giao diện</span></button></nav></header>'
        '<div class="wrap"><aside class="filters" aria-label="Bộ lọc">'
        f'<button type="button" class="ftoggle" id="ftoggle" aria-expanded="false" aria-controls="fbody" hidden>{ico("filter")}Bộ lọc '
        f'<span class="on" hidden></span>{ico("chev", "i chev")}</button><div class="fback" id="fback" hidden></div>'
        '<div class="fbody" id="fbody"><div class="fhead"><h2 id="fhead-t">Bộ lọc</h2>'
        '<button type="button" class="fclose" id="fclose">Đóng</button></div>'
        f'<div class="fg"><h2 id="fg-topic">Chủ đề</h2><div class="chips" role="group" aria-labelledby="fg-topic">{topic_chips}</div></div>'
        f'<div class="fg"><h2 id="fg-level">Cấp độ</h2><div class="chips" role="group" aria-labelledby="fg-level">{level_chips}</div></div>'
        f'<div class="fg"><h2 id="fg-type">Loại bài</h2><div class="chips" role="group" aria-labelledby="fg-type">{type_chips}</div></div>'
        f'<div class="fg" id="fg-read-box" hidden><h2 id="fg-read">Tiến độ</h2><div class="chips" role="group" aria-labelledby="fg-read">{read_chip}</div>'
        '<div class="progress"><p id="readcnt"></p><div class="pbar" id="pbar" role="progressbar" aria-labelledby="readcnt" '
        f'aria-valuemin="0" aria-valuemax="{len(lessons)}" aria-valuenow="0"><span></span></div></div></div>'
        '<button type="button" class="reset" id="reset">Bỏ mọi bộ lọc</button>'
        '<div class="ffoot"><button type="button" class="reset" id="freset">Bỏ lọc</button>'
        '<button type="button" class="fsee" id="fsee">Xem kết quả</button></div></div>'
        '<p id="cnt" role="status" aria-live="polite"></p>'
        f'</aside><main id="main" tabindex="-1">{iq_bar_html() if iq else ""}'
        f'<section id="home"><div id="notfound" class="empty-state" role="alert" hidden>{mascot()}'
        '<p><strong>Không tìm thấy bài này.</strong></p><p class="meta">Link có thể đã cũ hoặc bài đã đổi tên. '
        'Kết quả tìm gần nhất ở dưới; hoặc mở <a href="#lo-trinh">Lộ trình học</a>.</p></div>'
        f'<div class="hero">{mascot()}<div><p class="hello" id="hello">{ico("sparkle")}<span class="t">Chào bạn! Hôm nay mình học gì?</span></p>'
        f'<h1>{esc(rtitle)}</h1><p class="lead">{esc(rlead)}</p>'
        f'<ul class="stats"><li>{ico("book")}{len(lessons)} bài</li><li>{ico("compass")}{len(topics)} chủ đề</li>'
        f'{"<li>" + ico("map") + str(path["total"]) + " bài trong lộ trình</li>" if path else ""}</ul>'
        '<p class="meta">Lọc theo chủ đề, cấp độ, loại bài ở cột trái; gõ <kbd>/</kbd> để tìm. '
        'Cách dùng và quy ước ở mục <a href="#gioi-thieu">Giới thiệu</a>.</p></div>'
        f'<div class="side">{start_html(path)}{newbie_html(lessons)}{ring}</div></div>'
        f'<details class="reviewbox" id="reviewbox" hidden><summary>{ico("card")}<span class="rt">Câu cần ôn</span>'
        f'{ico("chev", "i chev")}</summary><div class="rvbody"><p class="meta">Câu bạn tự chấm "Cần ôn" ở các thẻ tự kiểm. '
        'Ôn lại rồi chấm "Đúng" để bỏ khỏi danh sách.</p><ol id="reviewlist"></ol></div></details>'
        f'{iq_promo_html(iq["certs"]) if iq else ""}'
        '<p class="resline" id="cnt2" aria-hidden="true" hidden></p>'
        f'<div class="grid" id="maingrid">{"".join(grid)}</div>'
        f'{ref_html(ref, sum(1 for x in lessons if x.topic in REFERENCE_TOPICS))}'
        f'<div id="none" class="empty-state" hidden>{mascot()}<p><strong>Mèo tìm mãi chưa thấy bài nào khớp.</strong></p>'
        '<p class="meta">Thử bỏ bớt chip lọc hoặc đổi từ khóa tìm nhé.</p></div></section>'
        f'{"".join(views)}{path_html(path)}{about_html(len(lessons), len(topics), bool(iq))}'
        f'{iq_views_html(iq["certs"]) if iq else ""}</main></div>'
        '<p id="live" class="sr" role="status" aria-live="polite"></p>'
        f'{overlays_html()}'
        f'<footer>Sinh tự động từ ghi chú markdown ngày {date.today().isoformat()} · Sơ đồ vẽ bằng Mermaid {MERMAID_VERSION} (bản kèm theo, chạy offline) · '
        'Nội dung chỉ để tự học.</footer>'
        f'<script>{js}</script></body></html>')
    stats = {"lessons": len(lessons), "topics": len(topics), "mermaid": page.count('class="mermaid"'),
             "collapsible": page.count('class="ans'), "selfcheck": sum(1 for x in lessons if "tu-kiem" in x.types)}
    stats["types"] = {TYPES[k]: sum(1 for x in lessons if k in x.types) for k in TYPES}
    stats["levels"] = {v: sum(1 for x in lessons if x.level == k) for k, v in LEVELS.items()}
    stats["levels"]["không ghi"] = sum(1 for x in lessons if not x.level)
    stats["by_topic"] = {topics[t]["title"]: len(by_topic.get(t, [])) for t in topics}
    stats["path"] = path.get("total", 0) if path else 0
    stats["path_warn"] = path_warn
    return page, stats, files, missing


def newbie_html(lessons: list[Lesson]) -> str:
    """Gợi ý cho người mới (0 bài đã đọc): lộ trình bắt đầu ở mức nâng cao, nên chỉ đường về bài nền tảng (UX-21)."""
    base = [les for les in lessons if les.topic == "qa-fundamentals" and les.order > 0][:2]
    if not base:
        return ""
    links = " và ".join(f'<a href="#{les.id}">{esc(les.title)}</a>' for les in base)
    return (f'<p class="newbie" id="newbie" hidden>{ico("info")}<span>Mới bắt đầu? Lộ trình dành cho người đã có nền tảng. '
            f'Chưa chắc thì đọc {links} trước (khoảng 1 giờ), rồi quay lại thẻ trên.</span></p>')


def overlays_html() -> str:
    """Hộp thoại và nút nổi do JS điều khiển: mục lục trên màn hình vừa và nhỏ, phóng to sơ đồ, nhập tiến độ, thông báo.
    Dùng <dialog> mở bằng showModal(): trình duyệt giữ focus trong hộp thoại và Esc đóng hộp thoại."""
    close = '<button type="button" class="dclose" data-close>Đóng</button>'
    return (
        '<div class="fab" id="fab" hidden><button type="button" id="fabtoc" aria-haspopup="dialog" aria-controls="tocdlg">'
        f'{ico("list")}<span>Mục lục</span></button><button type="button" id="fabtop" aria-label="Lên đầu trang">'
        f'{ico("chev", "i up")}</button></div>'
        '<dialog class="sheet" id="tocdlg" aria-labelledby="tocdlg-t"><div class="dhead">'
        f'<h2 id="tocdlg-t">Mục lục</h2>{close}</div><div class="dbody" id="tocdlg-b"></div></dialog>'
        '<dialog class="zoom" id="zoomdlg" aria-labelledby="zoomdlg-t"><div class="dhead"><h2 id="zoomdlg-t">Sơ đồ</h2>'
        '<div class="ztools" role="group" aria-label="Cỡ sơ đồ"><button type="button" data-z="-1" aria-label="Thu nhỏ">−</button>'
        '<button type="button" data-z="0">Vừa khung</button><button type="button" data-z="1" aria-label="Phóng to thêm">+</button></div>'
        f'{close}</div><div class="dbody zbody" id="zoomdlg-b" tabindex="0" role="region" aria-label="Sơ đồ phóng to, cuộn được"></div></dialog>'
        '<dialog class="confirm" id="impdlg" aria-labelledby="impdlg-t" aria-describedby="impdlg-d"><div class="dhead">'
        f'<h2 id="impdlg-t">Nhập tiến độ từ máy khác</h2></div><div class="dbody"><p id="impdlg-d"></p>'
        '<div class="dact"><button type="button" class="btn pri" id="imp-merge">Gộp với tiến độ máy này</button>'
        '<button type="button" class="btn" id="imp-replace">Thay thế tiến độ máy này</button>'
        '<button type="button" class="btn ghost" data-close>Hủy</button></div></div></dialog>'
        '<div class="toast" id="toast" role="status" aria-live="polite" hidden><span class="tt"></span>'
        '<button type="button" class="tclose" aria-label="Đóng thông báo">×</button></div>')


def start_html(path: dict) -> str:
    """Thẻ "Học tiếp" ở trang chủ: không có JS thì trỏ bài đầu lộ trình; JS đổi sang bài đầu tiên chưa đọc."""
    if not path:
        return ""
    first = path["blocks"][0]["items"][0]
    tl = esc(TOPIC_LABELS.get(first.topic, first.topic))
    return (f'<a class="next" id="nextcard" href="#{first.id}" data-topic="{first.topic}">'
            f'<span class="k">{ico("sparkle")}<span class="t">Bắt đầu học</span></span>'
            f'<span class="ntop">{tl}</span><span class="nt">{esc(first.title)}</span>'
            f'<span class="ns">Lộ trình: bài 1/{path["total"]}</span>'
            f'<span class="go" aria-hidden="true">{ico("arrow")}</span></a>')


def ref_html(ref: list[str], n: int) -> str:
    """Danh mục tra cứu nhanh: đứng sau các chủ đề chính, gập mặc định; JS mở khi tìm hoặc lọc trúng mục bên trong."""
    if not ref:
        return ""
    t = next(iter(REFERENCE_TOPICS))
    return (f'<details class="refbox" id="refbox" data-topic="{t}"><summary>{ico("chev", "i chev")}'
            f'<span class="tico">{ico(topic_icon(t))}</span><span>Tra cứu nhanh</span> <span class="meta">'
            f'{n} mục ngắn về thực hành kiểm thử hiện đại, mỗi mục 10–15 dòng; không phải bài học, không nằm trong lộ trình</span>'
            f'</summary><div class="grid">{"".join(ref)}</div></details>')


# ---------------------------------------------------------------- ISTQB: khu học riêng, chỉ có khi build với --istqb
# Nội dung lấy từ repo istqb-study (mỗi chứng chỉ một thư mục). Phần này không đụng tới bài, bộ lọc, lộ trình
# và tiến độ của trang chính: id bắt đầu bằng "istqb", thẻ và nút dùng lớp riêng (iqcard, iqchip, iqread),
# tiến độ lưu ở khóa riêng (ql-istqb, ql-istqb-run, ql-istqb-lang). Nội dung bài nằm ở file istqb/<chứng chỉ>.js
# cùng thư mục (tải khi mở chứng chỉ), dạng cây JSON dựng bằng createElement, không có HTML chuỗi.
IQ_REPO_URL = "https://github.com/MyHanhYuuki/istqb-study"
IQ_CERTS = {  # thư mục -> id, mã, tên, màu (chữ, nền nhạt, viền) sáng / tối (cùng họ màu chủ đề, đã đo tương phản)
    "foundation": ("ctfl", "CTFL v4.0.1", "Certified Tester Foundation Level",
                   ("#5a3d9e", "#eee8fb", "#c3b2ef"), ("#cdbdf7", "#2f2649", "#8e78d0")),
    "ct-ai": ("ct-ai", "CT-AI v2.0", "Certified Tester AI Testing",
              ("#1f6b52", "#e2f5ee", "#9fd8c2"), ("#a6e6cf", "#183a30", "#4ba586")),
    "ctal-ta": ("ctal-ta", "CTAL-TA v4.0", "Advanced Level Test Analyst",
                ("#9e2a5a", "#fdeaf1", "#f5b3c9"), ("#ffb8d0", "#45202f", "#c2577e")),
    "ctal-tae": ("ctal-tae", "CTAL-TAE v2.0", "Advanced Level Test Automation Engineering",
                 ("#9c3d18", "#ffeadd", "#ffbb98"), ("#ffc4a6", "#452530", "#c97752")),
}
IQ_TYPES = {"ly-thuyet": "Lý thuyết", "luyen-tap": "Luyện tập", "de-thi-thu": "Đề thi thử", "on-nhanh": "Ôn nhanh"}
IQ_FOLDER_TYPE = {"ly-thuyet": "ly-thuyet", "bai-hoc": "ly-thuyet", "luyen-tap": "luyen-tap", "de-thi-thu": "de-thi-thu",
                  "on-tap-nhanh": "on-nhanh", "kinh-nghiem": "on-nhanh"}
IQ_ORDER = ["00-thong-tin-ky-thi.md", "ke-hoach-on-thi.md", "ly-thuyet", "bai-hoc", "luyen-tap", "on-tap-nhanh", "kinh-nghiem",
            "de-thi-thu"]
# không đưa lên trang: mục lục thư mục, sổ tay và tiến độ cá nhân, ghi chú kiểm định nội bộ, checklist tự đánh dấu
IQ_SKIP = {"README.md", "tien-do.md", "so-tay-loi-sai.md", "kiem-dinh.md"}
IQ_SKIP_DIRS = {"lo-trinh"}
# token màu riêng của khu ISTQB: tím "giấy chứng nhận" và vàng con dấu; vàng chỉ trang trí, chữ vàng dùng goldfg trên goldbg
IQ_LIGHT = {"iq": "#4a2d86", "iqbg": "#f1ebfb", "iqline": "#cdbdf0", "vi": "#6a4a78", "gold": "#d9a43a",
            "goldfg": "#6e4c00", "goldbg": "#fff3c4"}
IQ_DARK = {"iq": "#d4c4fa", "iqbg": "#2b2140", "iqline": "#5d4a86", "vi": "#dcc6e8", "gold": "#e0b44c",
           "goldfg": "#ffe08a", "goldbg": "#40292c"}
IQ_PAIRS = [("iq", "card"), ("iq", "bg"), ("iq", "iqbg"), ("iq", "card2"), ("fg", "iqbg"), ("mut", "iqbg"), ("link", "iqbg"),
            ("vi", "card"), ("vi", "card2"), ("vi", "bg"), ("vi", "iqbg"), ("vi", "okbg"), ("vi", "badbg"),
            ("goldfg", "goldbg"), ("ok", "okbg"), ("bad", "badbg"), ("fg", "okbg"), ("fg", "badbg"), ("acc", "iqbg")]
IQ_UI_PAIRS = [("ctl", "iqbg"), ("focus", "iqbg"), ("iq", "iqbg"), ("ok", "card"), ("bad", "card")]
IQ_ICONS = {
    "seal": '<circle cx="12" cy="9.5" r="5.8"/><circle cx="12" cy="9.5" r="2.7"/><path d="M8.4 14.2 7 21l5-2.7 5 2.7-1.4-6.8"/>',
    "timer": '<circle cx="12" cy="13.5" r="7.2"/><path d="M12 13.5V9.8M9.8 3h4.4M12 3v3.3M18.4 7.4l1.4-1.4"/>',
    "lang": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.4 2.5 3.5 5.5 3.5 8.5s-1.1 6-3.5 8.5c-2.4-2.5-3.5-5.5-3.5-8.5s1.1-6 3.5-8.5z"/>',
    "xmark": '<path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>',
}
# minh họa tự vẽ cho đầu khu ISTQB: tờ giấy chứng nhận có viền kép, dòng chữ và con dấu ruy băng
IQ_ART = ('<svg class="iqart" viewBox="0 0 200 150" aria-hidden="true">'
          '<g style="stroke:var(--iq);stroke-width:2.4;stroke-linejoin:round;stroke-linecap:round">'
          '<rect x="10" y="14" width="160" height="112" rx="10" style="fill:var(--card)"/>'
          '<rect x="19" y="23" width="142" height="94" rx="6" style="fill:none;stroke-dasharray:4 4;stroke-width:1.6"/>'
          '<path d="M44 44h92M58 58h64M44 76h70M44 88h52" style="fill:none;stroke-width:3;opacity:.45"/>'
          '<path d="M140 104l-6 34 14-8 14 8-6-34" style="fill:var(--pink)"/>'
          '<circle cx="148" cy="96" r="20" style="fill:var(--gold)"/><circle cx="148" cy="96" r="12" style="fill:var(--goldbg)"/>'
          '<path d="m141 96 5 5 9-10" style="fill:none;stroke-width:3"/></g>'
          '<path d="M182 30c.6 4.4 2.7 6.5 7 7-4.3.6-6.4 2.7-7 7-.6-4.3-2.7-6.4-7-7 4.3-.5 6.4-2.6 7-7z" style="fill:var(--m-star)"/>'
          '<path d="M24 136c-3-3.4-6.8-.8-4.9 2.4L24 144l4.9-5.6c1.9-3.2-1.9-5.8-4.9-2.4z" style="fill:var(--pink)"/></svg>')

Q_HEAD = re.compile(r"^\*\*Câu\s+(\d+)\*\*(?!\s*:)(.*)$")
OPT_RE = re.compile(r"^([a-h])\)\s+(.*)$")
VI_RE = re.compile(r"^\*(?![*\s])(.*?)(?<![\s*])\*$")
SEL_RE = re.compile(r"Select\s+(ONE|TWO|THREE)\b", re.I)
LO_RE = re.compile(r"\b([A-Z]{2,4}-\d+(?:\.\d+)+)\b")
K_RE = re.compile(r"\bK([1-6])\b")
ANS_LINE = re.compile(r"\*\*Đáp án(?:\s*/\s*Answer)?\s*:\s*([^*]+?)\s*\*\*(.*)$")
ANS_CAU = re.compile(r"^\*\*Câu\s+(\d+)\s*:\s*([^*]+?)\s*\*\*(.*)$|^\*\*Câu\s+(\d+)\*\*\s*:\s*([a-h](?:\s*(?:,|và|and)\s*[a-h])*)\b(.*)$")


class IqError(Exception):
    """Đề thi thử không đọc được: thông báo có file và dòng; đề đó bị bỏ, không chấm sai."""


def iq_ext_ok(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return host == "istqb.org" or host.endswith(".istqb.org")


def iq_bi(para: list[str], ctx: Ctx) -> str | None:
    """Đoạn có dòng tiếng Anh kết thúc bằng <br> và dòng tiếng Việt in nghiêng ngay sau: trả HTML hai khối EN / VI.
    Đoạn không có <br> (nội dung chưa chuyển song ngữ) trả None để render như cũ, tức hiện tiếng Anh."""
    rows = [s.strip() for s in para]
    if not any(r.endswith("<br>") for r in rows):
        return None
    out, i = [], 0
    while i < len(rows):
        s = rows[i]
        m = VI_RE.match(rows[i + 1]) if s.endswith("<br>") and i + 1 < len(rows) else None
        if m and not rows[i + 1].startswith("**"):
            out.append(f'<span class="en" lang="en">{inline(s[:-4].rstrip(), ctx)}</span><span class="vi" lang="vi">'
                       f'<span class="vt" aria-hidden="true">VI</span>{inline(m.group(1), ctx)}</span>')
            i += 2
        else:
            out.append(f'<span class="tx">{inline(re.sub(r"<br>$", "", s), ctx)}</span>')
            i += 1
    return "".join(out)


def iq_line(lines: list[str], ctx: Ctx) -> str:
    """Một lựa chọn (1 dòng EN, có thể kèm dòng VI) thành nội dung inline."""
    return iq_bi(lines, ctx) or inline(re.sub(r"<br>\s*$", "", " ".join(x.strip() for x in lines)), ctx)


def iq_letters(cell: str, where: str) -> list[str]:
    toks = [t for t in re.split(r"\s*(?:,|/|\+|&|\bva\b|\band\b)\s*|\s+", fold(cell).replace("*", "").strip()) if t]
    if not toks or any(not re.fullmatch(r"[a-h]", t) for t in toks):
        raise IqError(f"{where}: đáp án không đọc được: {cell.strip()!r}")
    return sorted(set(toks))


def iq_question(body: list[str], where: str, line0: int) -> dict:
    """Thân một câu (sau dòng **Câu n**): phần dẫn, các lựa chọn a) b) …, phần đuôi (Select ONE option)."""
    stem, opts, tail, state = [], [], [], "stem"
    for k, raw in enumerate(body):
        s = raw.strip()
        m = OPT_RE.match(s) if state != "tail" and raw[:1] not in (" ", "\t") else None
        if m:
            opts.append([m.group(1), [m.group(2)], line0 + k])
            state = "opt"
            continue
        if state == "opt":
            if not s:
                continue
            if VI_RE.match(s) and not s.startswith("**") and len(opts[-1][1]) == 1:
                opts[-1][1].append(re.sub(r"^\*[a-h]\)\s*", "*", s))
                continue
            state = "tail"
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", s):
            continue
        (stem if state == "stem" else tail).append(raw)
    if len(opts) < 2:
        raise IqError(f"{where}:{line0}: câu có {len(opts)} lựa chọn dạng a) b) …")
    letters = [o[0] for o in opts]
    if letters != list("abcdefgh"[:len(opts)]):
        raise IqError(f"{where}:{opts[0][2]}: lựa chọn không theo thứ tự a, b, c…: {', '.join(letters)}")
    sm = SEL_RE.search(" ".join(stem + tail))
    sel = {"ONE": 1, "TWO": 2, "THREE": 3}[sm.group(1).upper()] if sm else 1
    while stem and not stem[-1].strip():
        stem.pop()
    return {"stem": stem, "opts": [(o[0], o[1]) for o in opts], "tail": tail, "sel": sel}


def iq_head_meta(rest: str) -> tuple[str, str]:
    k, lo = K_RE.search(rest), LO_RE.search(rest)
    return (f"K{k.group(1)}" if k else ""), (lo.group(1) if lo else "")


def iq_chapter(lo: str) -> int:
    m = re.search(r"-(\d+)\.", lo or "")
    return int(m.group(1)) if m else 0


def iq_strip_details(lines: list[str]) -> list[str]:
    return [x for x in lines if not re.match(r"^\s*(?:</?details\b|<summary\b)", x)]


def iq_exam_questions(lines: list[str], src: str) -> list[dict]:
    qs, chapter, cur = [], 0, None

    def close() -> None:
        if cur:
            q = iq_question(cur["body"], src, cur["line"] + 1)
            k, lo = iq_head_meta(cur["rest"])
            q.update(n=cur["n"], line=cur["line"], ch=cur["ch"], k=k, lo=lo)
            qs.append(q)

    for i, line in enumerate(lines, 1):
        s = line.strip()
        m = re.match(r"^##\s+Chương\s+(\d+)", s)
        if m or s.startswith("#"):
            close()
            cur = None
            if m:
                chapter = int(m.group(1))
            continue
        m = Q_HEAD.match(s)
        if m:
            close()
            cur = {"n": int(m.group(1)), "rest": m.group(2), "line": i, "body": [], "ch": chapter}
        elif cur is not None:
            if s.startswith("<details"):  # đề thi không được kèm đáp án trong file câu hỏi
                raise IqError(f"{src}:{i}: file câu hỏi có khối <details>, đáp án phải nằm ở file -dap-an.md")
            cur["body"].append(line)
    close()
    seen = set()
    for k, q in enumerate(qs, 1):
        if q["n"] in seen:
            raise IqError(f"{src}:{q['line']}: câu {q['n']} lặp lại")
        if q["n"] != k:
            raise IqError(f"{src}:{q['line']}: số câu không liên tục (gặp câu {q['n']}, chờ câu {k})")
        seen.add(q["n"])
    if not qs:
        raise IqError(f"{src}:1: không tìm thấy câu hỏi dạng **Câu n**")
    return qs


def iq_exam_answers(lines: list[str], src: str) -> tuple[dict, dict]:
    """Trả (bảng đáp án {n: {...}}, mục giải thích {n: {...}}) từ file -dap-an.md."""
    table: dict[int, dict] = {}
    table_total: list = [None]  # (tổng điểm ghi ở dòng "Tổng", số dòng)
    for i, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        head = [fold(c).replace("*", "").strip() for c in split_row(line)]
        if "cau" in head and any(c.startswith("dap an") for c in head) and i + 1 < len(lines) \
                and re.match(r"^\|?\s*:?-{3,}", lines[i + 1].strip()):
            ci, ai = head.index("cau"), next(k for k, c in enumerate(head) if c.startswith("dap an"))
            lo_i = next((k for k, c in enumerate(head) if c in ("lo", "learning objective")), None)
            k_i = next((k for k, c in enumerate(head) if c in ("k", "k-level", "muc k")), None)
            p_i = next((k for k, c in enumerate(head) if c in ("diem", "points", "so diem")), None)
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = split_row(lines[j])
                where = f"{src}:{j + 1}"
                num = re.sub(r"[*\s]", "", cells[ci]) if ci < len(cells) else ""
                if fold(num) in ("tong", "total", "tongcong"):  # dòng tổng điểm: dùng để kiểm lại tổng cột Điểm
                    tm = re.search(r"\d+", cells[p_i]) if p_i is not None and p_i < len(cells) else None
                    table_total[0] = (int(tm.group(0)) if tm else None, j + 1)
                    j += 1
                    continue
                if not num.isdigit():
                    raise IqError(f"{where}: ô số câu không phải số: {num!r}")
                n = int(num)
                if n in table:
                    raise IqError(f"{where}: câu {n} có hai dòng đáp án")
                row = {"ans": iq_letters(cells[ai] if ai < len(cells) else "", where), "line": j + 1, "lo": "", "k": "", "pts": 1}
                if lo_i is not None and lo_i < len(cells):
                    row["lo"] = (LO_RE.search(cells[lo_i]) or re.match("()", "")).group(1) or ""
                if k_i is not None and k_i < len(cells):
                    row["k"] = iq_head_meta(cells[k_i])[0]
                if p_i is not None and p_i < len(cells):
                    pm = re.search(r"\d+", cells[p_i])
                    if not pm:
                        raise IqError(f"{where}: ô điểm không phải số: {cells[p_i]!r}")
                    row["pts"] = int(pm.group(0))
                table[n] = row
                j += 1
            break
    secs: dict[int, dict] = {}
    heads = [(i, re.match(r"^###\s+Câu\s+(\d+)\b(.*)$", x.strip())) for i, x in enumerate(lines)]
    heads = [(i, m) for i, m in heads if m]
    if not heads:  # dạng song ngữ: **Câu n** rồi khối <details> chứa **Đáp án: x**
        heads = [(i, m) for i, m in ((i, Q_HEAD.match(x.strip())) for i, x in enumerate(lines)) if m]
    for k, (i, m) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        for j in range(i + 1, end):
            if re.match(r"^##\s", lines[j]):
                end = j
                break
        body = iq_strip_details(lines[i + 1:end])
        n = int(m.group(1))
        sec = {"line": i + 1, "body": body, "ans": None, "k": "", "lo": ""}
        sec["k"], sec["lo"] = iq_head_meta(m.group(2))
        for j, x in enumerate(body):
            am = ANS_LINE.search(x)
            if am:
                sec["ans"] = iq_letters(am.group(1), f"{src}:{i + 2 + j}")
                k2, lo2 = iq_head_meta(am.group(2))
                sec["k"], sec["lo"] = sec["k"] or k2, sec["lo"] or lo2
                break
        if n in secs:
            raise IqError(f"{src}:{i + 1}: mục giải thích câu {n} lặp lại")
        secs[n] = sec
    if table and table_total[0]:
        table["total"] = table_total[0]
    return table, secs


def iq_exam(qlines: list[str], alines: list[str], qsrc: str, asrc: str) -> dict:
    """Ghép file câu hỏi với file đáp án. Lỗi nào cũng dừng đề này (IqError có file:dòng), không đoán đáp án."""
    qs = iq_exam_questions(qlines, qsrc)
    table, secs = iq_exam_answers(alines, asrc)
    total_row = table.pop("total", None)
    if not table and not any(s["ans"] for s in secs.values()):
        raise IqError(f"{asrc}:1: không thấy bảng đáp án (cột Câu, Đáp án) hay dòng **Đáp án: x**")
    if table and len(table) != len(qs):
        raise IqError(f"{asrc}:{min(r['line'] for r in table.values())}: số câu không khớp: đề có {len(qs)} câu, "
                      f"bảng đáp án có {len(table)} dòng")
    extra = sorted(set(table) - {q["n"] for q in qs})
    if extra:
        raise IqError(f"{asrc}:{table[extra[0]]['line']}: bảng đáp án có câu {extra[0]} không có trong đề")
    for q in qs:
        row, sec = table.get(q["n"]), secs.get(q["n"])
        ans = row["ans"] if row else (sec["ans"] if sec else None)
        if row and sec and sec["ans"] and sec["ans"] != row["ans"]:
            raise IqError(f"{asrc}:{sec['line']}: câu {q['n']}: bảng ghi {', '.join(row['ans'])}, "
                          f"phần giải thích ghi {', '.join(sec['ans'])}")
        if not ans:
            raise IqError(f"{qsrc}:{q['line']}: câu {q['n']} thiếu đáp án trong {asrc}")
        letters = [o[0] for o in q["opts"]]
        bad = [a for a in ans if a not in letters]
        if bad:
            raise IqError(f"{asrc}:{(row or sec)['line']}: câu {q['n']}: đáp án {bad[0]} không có trong các lựa chọn "
                          f"{', '.join(letters)}")
        if len(ans) != q["sel"]:
            raise IqError(f"{asrc}:{(row or sec)['line']}: câu {q['n']} yêu cầu chọn {q['sel']} đáp án nhưng đáp án có "
                          f"{len(ans)} ({', '.join(ans)})")
        q["ans"] = ans
        q["k"] = (row or {}).get("k") or (sec or {}).get("k") or q["k"]
        q["lo"] = (row or {}).get("lo") or (sec or {}).get("lo") or q["lo"]
        q["ch"] = iq_chapter(q["lo"]) or q["ch"]
        q["pts"] = (row or {}).get("pts", 1)
        q["expl"] = sec["body"] if sec else []
    total = sum(q["pts"] for q in qs)
    if total_row and total_row[0] is not None and total_row[0] != total:
        raise IqError(f"{asrc}:{total_row[1]}: dòng Tổng ghi {total_row[0]} điểm, cột Điểm cộng lại được {total}")
    return {"qs": qs, "max": total}


def iq_det_answers(det: list[str]) -> tuple[str, object] | None:
    """Khối <details> ngay sau một câu: một đáp án (**Đáp án: x**) hay đáp án cả nhóm (bảng hoặc **Câu n: x**)."""
    body = iq_strip_details(det)
    multi = iq_answer_map(body)
    if len(multi) >= 2:
        return "multi", multi
    for x in body:
        am = ANS_LINE.search(x)
        if am:
            try:
                return "single", (iq_letters(am.group(1), "bài"), body)
            except IqError:
                return None
    return ("multi", multi) if multi else None


def iq_answer_map(body: list[str]) -> dict[int, tuple[list[str], list[str]]]:
    out: dict[int, tuple[list[str], list[str]]] = {}
    for i, line in enumerate(body):  # bảng | Câu | Đáp án |
        head = [fold(c).replace("*", "").strip() for c in split_row(line)] if line.strip().startswith("|") else []
        if "cau" in head and any(c.startswith("dap an") for c in head):
            ci, ai = head.index("cau"), next(k for k, c in enumerate(head) if c.startswith("dap an"))
            for row in body[i + 2:]:
                if not row.strip().startswith("|"):
                    break
                cells = split_row(row)
                try:
                    num = re.sub(r"[*\s]", "", cells[ci])
                    if num.isdigit():
                        out[int(num)] = (iq_letters(cells[ai], "bài"), [])
                except (IqError, IndexError):
                    pass
            break
    cur = None
    for line in body:  # **Câu n: x** (giải thích theo sau tới câu kế)
        m = ANS_CAU.match(line.strip())
        if m:
            n = int(m.group(1) or m.group(4))
            try:
                letters = iq_letters(m.group(2) or m.group(5), "bài")
            except IqError:
                cur = None
                continue
            rest = (m.group(3) or m.group(6) or "").strip()
            cur = (letters, [rest] if rest else [])
            out[n] = cur
        elif cur is not None and not line.strip().startswith("|"):
            cur[1].append(line)
    return out


def iq_practice(lines: list[str], src: str) -> tuple[list[str], list[dict]]:
    """Câu luyện trong bài: câu nào tìm được đáp án thì thay bằng chỗ giữ để vẽ thành câu tương tác.
    Một nhóm (các câu trong cùng mục ##) chỉ tương tác khi mọi câu trong nhóm đều có đáp án; thiếu thì giữ nguyên markdown."""
    n = len(lines)

    def det_end(j: int) -> int:
        depth = 0
        for k in range(j, n):
            t = lines[k].strip()
            if t.startswith("<details"):
                depth += 1
            if "</details>" in t:
                depth -= 1
                if depth <= 0:
                    return k + 1
        return n

    blocks, shared, group, i = [], [], 0, 0
    while i < n:
        s = lines[i].strip()
        if re.match(r"^#{1,2}\s", s):
            group += 1
        m = Q_HEAD.match(s)
        if m:
            j = i + 1
            while j < n:
                t = lines[j].strip()
                if Q_HEAD.match(t) or re.match(r"^#{1,6}\s", t) or t.startswith("<details") or re.match(r"^(-{3,}|\*{3,})$", t):
                    break
                j += 1
            k, lo = iq_head_meta(m.group(2))
            blk = {"start": i, "end": j, "n": int(m.group(1)), "k": k, "lo": lo, "body": lines[i + 1:j], "group": group,
                   "line": i + 1, "ans": None, "expl": []}
            if j < n and lines[j].strip().startswith("<details"):
                e = det_end(j)
                got = iq_det_answers(lines[j:e])
                if got and got[0] == "single":
                    blk["ans"], blk["expl"] = got[1]
                    blk["end"] = j = e
            blocks.append(blk)
            i = j
            continue
        if s.startswith("<details"):
            e = det_end(i)
            got = iq_det_answers(lines[i:e])
            if got and got[0] == "multi":
                shared.append({"start": i, "end": e, "ans": got[1], "group": group})
            i = e
            continue
        i += 1
    for sh in shared:
        for blk in blocks:
            if blk["group"] == sh["group"] and blk["ans"] is None and blk["n"] in sh["ans"]:
                blk["ans"], blk["expl"] = sh["ans"][blk["n"]]
                blk["shared"] = sh
    ok_groups = set()
    for g in {b["group"] for b in blocks}:
        gb = [b for b in blocks if b["group"] == g]
        good = True
        for b in gb:
            try:
                b["q"] = iq_question(b["body"], src, b["line"] + 1)
            except IqError:
                good = False
                continue
            if not b["ans"] or any(a not in [o[0] for o in b["q"]["opts"]] for a in b["ans"]) or len(b["ans"]) != b["q"]["sel"]:
                good = False
        if good:
            ok_groups.add(g)
    drop: dict[int, int] = {}
    qs = []
    for b in blocks:
        if b["group"] in ok_groups:
            drop[b["start"]] = b["end"]
            q = b["q"]
            q.update(n=b["n"], k=b["k"], lo=b["lo"], ans=b["ans"], expl=b["expl"], idx=len(qs))
            qs.append(q)
    for sh in shared:
        if sh["group"] in ok_groups and any(b.get("shared") is sh for b in blocks):
            drop[sh["start"]] = sh["end"]
    out, i, k = [], 0, 0
    while i < n:
        if i in drop:
            if any(b["start"] == i for b in blocks if b["group"] in ok_groups):
                out += ["", f"\ue000Q{k}\ue000", ""]
                k += 1
            i = drop[i]
            continue
        out.append(lines[i])
        i += 1
    return out, qs


def iq_quiz(q: dict, anchor: str, qid: str, ctx: Ctx, exam: bool) -> str:
    """Một câu trắc nghiệm: fieldset có radio (chọn 1) hoặc checkbox (chọn 2, 3). Đáp án nằm ở data-ans (trang tự học)."""
    n, sel = q["n"], q["sel"]
    typ = "checkbox" if sel > 1 else "radio"
    tags = "".join(f'<span class="b ty">{esc(x)}</span>' for x in (q.get("k"), q.get("lo")) if x)
    if exam:
        tags = f'<span class="iqq-meta" hidden>{tags}</span>' if tags else ""
    seltag = f'<span class="b iqsel">Chọn {sel} đáp án</span>' if sel > 1 else ""
    opts = []
    for letter, olines in q["opts"]:
        iid = f"{anchor}-{letter}"
        opts.append(f'<label class="iqo" for="{iid}"><input type="{typ}" id="{iid}" name="{anchor}" value="{letter}">'
                    f'<span class="ol">{letter}<span class="sr">)</span></span><span class="ot">{iq_line(olines, ctx)}</span></label>')
    ex = render_blocks(q.get("expl") or [], ctx) if q.get("expl") else ""
    data = f'data-q="{qid}" data-n="{n}" data-ans="{",".join(q["ans"])}" data-sel="{sel}"'
    if exam:
        data += f' data-ch="{q.get("ch", 0)}" data-k="{q.get("k") or ""}" data-pts="{q.get("pts", 1)}"'
    act = "" if exam else ('<div class="iqq-act"><button type="button" class="btn pri iqq-check" disabled>Kiểm tra</button>'
                           '<button type="button" class="btn iqq-redo" hidden>Làm lại câu này</button></div>')
    exh = f'<div class="iqq-ex"><p class="iqq-ext">Giải thích</p>{ex}</div>' if ex else ""
    return (f'<fieldset class="iqq" id="{anchor}" {data}><legend class="iqq-h"><span class="qn" aria-hidden="true">{n}</span>'
            f'<span class="sr">Câu {n}. </span>{tags}{seltag}</legend>'
            f'<div class="iqq-stem">{render_blocks(q["stem"], ctx)}</div><div class="iqq-opts">{"".join(opts)}</div>'
            f'<div class="iqq-tail">{render_blocks(q["tail"], ctx)}</div>{act}'
            f'<div class="iqq-fb" hidden><p class="iqq-v" tabindex="-1"></p>{exh}</div></fieldset>')


@dataclass
class IqItem:
    id: str
    cert: str          # id chứng chỉ, vd ctfl
    src: str           # đường dẫn trong repo istqb-study, vd foundation/ly-thuyet/ch01.md
    title: str
    kind: str          # khóa IQ_TYPES
    lines: list[str]
    chapters: list[int] = field(default_factory=list)
    ks: list[str] = field(default_factory=list)
    time: str = ""
    summary: str = ""
    nq: int = 0
    exam: dict | None = None
    alines: list[str] = field(default_factory=list)
    html: str = ""
    order: int = 0


def iq_sources(args: list[str]) -> tuple[dict[str, Path], list[str]]:
    """Mỗi --istqb là gốc repo (có foundation/, ct-ai/…) hoặc chính một thư mục chứng chỉ.
    Một chứng chỉ có ở nhiều nơi: thư mục chứng chỉ chỉ định thẳng thắng gốc repo; cùng loại thì tham số sau thắng."""
    found: dict[str, tuple[int, int, Path]] = {}
    warn = []
    for k, a in enumerate(args):
        p = Path(a)
        if not p.is_dir():
            warn.append(f"--istqb {Path(a).name}: không phải thư mục, bỏ qua")
            continue
        if p.name in IQ_CERTS and (p / "00-thong-tin-ky-thi.md").is_file():
            cand = [(p.name, p, 2)]
        else:
            cand = [(c, p / c, 1) for c in IQ_CERTS if (p / c / "00-thong-tin-ky-thi.md").is_file()]
            if not cand:
                warn.append(f"--istqb {p.name}: không có thư mục chứng chỉ nào ({', '.join(IQ_CERTS)}), bỏ qua")
        for c, path, prio in cand:
            if c not in found or (prio, k) >= found[c][:2]:
                found[c] = (prio, k, path)
    return {c: found[c][2] for c in IQ_CERTS if c in found}, warn


def iq_facts(lines: list[str]) -> dict:
    meta = meta_bullets(lines)
    exam = meta.get("bai thi", "")
    f: dict = {"q": 0, "pts": 0, "pass": 0, "of": 0, "min": 0, "ext": 0, "chapters": [], "official": ""}
    m = re.search(r"(\d+)\s*câu", exam)
    f["q"] = int(m.group(1)) if m else 0
    m = re.search(r"(\d+)\s*điểm", exam)
    f["pts"] = int(m.group(1)) if m else f["q"]
    m = re.search(r"đạt\s*(\d+)\s*/\s*(\d+)", exam)
    if m:
        f["pass"], f["of"] = int(m.group(1)), int(m.group(2))
    mins = [int(x) for x in re.findall(r"(\d+)\s*phút", exam)]
    if mins:
        f["min"] = mins[0]
        f["ext"] = mins[1] if len(mins) > 1 and mins[1] > mins[0] else round(mins[0] * 1.25)
    for i, line in enumerate(lines):
        head = [fold(c).strip() for c in split_row(line)] if line.strip().startswith("|") else []
        if head and head[0] == "chuong" and i + 1 < len(lines):
            qi = next((k for k, c in enumerate(head) if c == "so cau"), None)
            for row in lines[i + 2:]:
                if not row.strip().startswith("|"):
                    break
                cells = split_row(row)
                if cells and cells[0].strip().isdigit():
                    cnt = re.sub(r"\D", "", cells[qi]) if qi is not None and qi < len(cells) else ""
                    f["chapters"].append((int(cells[0]), re.sub(r"[`*]", "", cells[1]) if len(cells) > 1 else "",
                                          int(cnt) if cnt else 0))
            break
    for line in lines:
        m = re.search(r"https://istqb\.org/certifications/[^\s)>]+", line)
        if m:
            f["official"] = m.group(0).rstrip(".,")
            break
    return f


def iq_meta_item(it: IqItem) -> None:
    meta = meta_bullets(it.lines)
    loai = slug(meta.get("loai", ""))
    if loai in IQ_TYPES:
        it.kind = loai
    chs = [int(x) for x in re.findall(r"\d+", meta.get("chuong", ""))]
    if not chs:
        m = re.match(r"ch(\d+)", Path(it.src).name)
        chs = [int(m.group(1))] if m else []
    lo_text = " ".join(meta.get(k, "") for k in ("lo", "learning objective", "learning objectives"))
    if not chs:
        chs = sorted({iq_chapter(x) for x in LO_RE.findall(lo_text)} - {0})
    it.chapters = sorted(set(chs))
    ks = set(f"K{x}" for x in K_RE.findall(lo_text))
    for line in it.lines:
        m = Q_HEAD.match(line.strip())
        if m:
            ks |= set(f"K{x}" for x in K_RE.findall(m.group(2)))
    it.ks = sorted(ks)
    m = re.search(r"(\d+(?:\s*[–-]\s*\d+)?)\s*phút", meta.get("thoi gian", "") or meta.get("thoi luong", ""))
    if m:
        it.time = re.sub(r"\s+", "", m.group(1)) + " phút"
    it.summary = first_para(it.lines)


def iq_read(path: Path) -> list[str]:
    """Đọc file nội dung, chuẩn hóa Unicode NFC (một số file có dấu tổ hợp rời, font serif vẽ lệch dấu)."""
    return unicodedata.normalize("NFC", path.read_text(encoding="utf-8")).splitlines()


def iq_collect(sources: dict[str, Path]) -> tuple[list[dict], list[str]]:
    certs, warn = [], []
    for folder, root in sources.items():
        cid, code, name, _l, _d = IQ_CERTS[folder]
        info_lines = iq_read(root / "00-thong-tin-ky-thi.md")
        cert = {"folder": folder, "id": cid, "code": code, "name": name, "facts": iq_facts(info_lines), "items": [],
                "skipped": [], "en_only": []}
        files = []
        for p in sorted(root.rglob("*.md")):
            rel = p.relative_to(root).as_posix()
            parts = rel.split("/")
            if len(parts) > 2 or p.name in IQ_SKIP or parts[0] in IQ_SKIP_DIRS or p.name.endswith("-dap-an.md"):
                continue
            if parts[0] == "de-thi-thu" and not re.match(r"de-\d+\.md$", p.name):
                continue
            if len(parts) == 2 and parts[0] not in IQ_FOLDER_TYPE:
                continue
            top = parts[0] if len(parts) == 2 else p.name
            files.append(((IQ_ORDER.index(top) if top in IQ_ORDER else len(IQ_ORDER)), rel, p))
        for k, (_, rel, p) in enumerate(sorted(files)):
            lines = iq_read(p)
            if not any(x.strip() for x in lines):
                continue
            parts = rel.split("/")
            kind = IQ_FOLDER_TYPE.get(parts[0], "on-nhanh") if len(parts) == 2 else "on-nhanh"
            lid = f"istqb-{cid}." + ".".join(slug(x) for x in rel[:-3].split("/"))
            it = IqItem(lid, cid, f"{folder}/{rel}", re.sub(r"^#+\s*", "", lines[0]).strip() if lines[0].startswith("#") else p.stem,
                        kind, lines, order=k)
            iq_meta_item(it)
            if kind == "de-thi-thu":
                ans = p.with_name(p.stem + "-dap-an.md")
                if not ans.is_file():
                    msg = f"{folder}/{rel}:1: thiếu file đáp án {ans.name}"
                    warn.append(f"bỏ đề thi thử {msg}")
                    cert["skipped"].append(msg)
                    continue
                it.alines = iq_read(ans)
                try:
                    it.exam = iq_exam(lines, it.alines, f"{folder}/{rel}", f"{folder}/{rel[:-3]}-dap-an.md")
                except IqError as e:
                    warn.append(f"bỏ đề thi thử {e}")
                    cert["skipped"].append(str(e))
                    continue
                it.chapters = sorted({q["ch"] for q in it.exam["qs"]} - {0})
                it.ks = sorted({q["k"] for q in it.exam["qs"] if q["k"]})
                it.nq = len(it.exam["qs"])
                if f := cert["facts"]:
                    it.time = f"{f['min']} phút" if f["min"] else ""
            if not any(x.rstrip().endswith("<br>") for x in lines + it.alines) and (
                    kind in ("luyen-tap", "de-thi-thu") or any(Q_HEAD.match(x.strip()) for x in lines)):
                cert["en_only"].append(f"{folder}/{rel}")
            cert["items"].append(it)
        certs.append(cert)
    return certs, warn


def iq_badges(it: IqItem) -> str:
    out = [f'<span class="b iqk-{it.kind}">{IQ_TYPES[it.kind]}</span>']
    if it.chapters:
        out.append(f'<span class="b ty">Chương {", ".join(str(c) for c in it.chapters)}</span>'
                   if len(it.chapters) <= 3 else '<span class="b ty">Nhiều chương</span>')
    if it.ks and it.kind != "de-thi-thu":
        out.append(f'<span class="b ty">{" ".join(it.ks)}</span>')
    if it.nq:
        out.append(f'<span class="b ty">{it.nq} câu{" luyện" if it.kind != "de-thi-thu" else ""}</span>')
    if it.time:
        out.append(f'<span class="b tm">{esc(it.time)}</span>')
    return "".join(out)


def iq_render(certs: list[dict]) -> list[str]:
    """Render nội dung mọi bài ISTQB thành HTML (chưa chuyển sang cây). Trả cảnh báo."""
    link_map: dict[str, str] = {}
    for c in certs:
        for it in c["items"]:
            link_map[it.src] = it.id
            if it.exam:
                link_map[it.src[:-3] + "-dap-an.md"] = it.id
    anchor_map: dict[tuple[str, str], str] = {}
    for c in certs:
        for it in c["items"]:
            cx = Ctx(it.src, {}, {}, it.id)
            for line in it.lines:
                m = re.match(r"^(#{1,6})\s+(.*?)\s*#*$", line.strip())
                if m:
                    anchor_map.setdefault((it.src, slug(m.group(2))), cx.heading_id(m.group(2)))
    for c in certs:
        items = c["items"]
        for k, it in enumerate(items):
            ctx = Ctx(it.src, link_map, anchor_map, it.id)
            ctx.bilingual, ctx.ext_ok = True, iq_ext_ok
            body = it.lines[1:] if it.lines and it.lines[0].startswith("#") else it.lines
            top, kept = True, []
            for line in body:  # khối metadata đầu bài đã thành nhãn: bỏ dòng Chứng chỉ / Chương / Loại / Thời gian
                if line.startswith("## "):
                    top = False
                mm = re.match(r"^-\s+\*\*(.+?)\*\*:", line.strip()) if top else None
                if mm and fold(mm.group(1)) in ("chung chi", "chuong", "loai", "thoi gian"):
                    continue
                kept.append(line)
            if it.exam:
                it.html = iq_exam_html(c, it, ctx, kept)
                continue
            lines2, qs = iq_practice(kept, it.src)
            it.nq = len(qs)
            html_body = render_blocks(lines2, ctx)
            for q in qs:
                anchor = f"{it.id}--q{q['idx'] + 1}"
                html_body = html_body.replace(f"<p>\ue000Q{q['idx']}\ue000</p>",
                                              iq_quiz(q, anchor, f"{it.id}.q{q['idx'] + 1}", ctx, False), 1)
            html_body = iq_xp(html_body)
            if "\ue000" in html_body:
                html_body = re.sub(r"\ue000Q\d+\ue000", "", html_body)
            toc = [h for h in ctx.headings if h[0] in (2, 3)]
            it.html = iq_doc_html(c, it, html_body, toc, items[k - 1] if k else None, items[k + 1] if k + 1 < len(items) else None)
    return []


XP_RE = re.compile(r"<blockquote><p><strong>Kinh nghiệm thực tế \(không phải nội dung syllabus\):?</strong>:?\s*(.*?)</blockquote>", re.S)


def iq_xp(html_s: str) -> str:
    """Ghi chú kinh nghiệm (> **Kinh nghiệm thực tế (không phải nội dung syllabus):** …) thành khung riêng, khác hẳn nội dung
    syllabus: nền kẻ sọc, nhãn "Ngoài syllabus", để người học không nhầm là kiến thức thi."""
    def rep(m: re.Match) -> str:
        body = m.group(1)
        if body[:1].islower():
            body = body[0].upper() + body[1:]
        return (f'<aside class="callout co-xp" aria-label="Kinh nghiệm thực tế, không phải nội dung syllabus">'
                f'<p class="co-t">{ico("bulb")}Kinh nghiệm thực tế <span class="xptag">Ngoài syllabus · không dùng để trả lời đề</span></p>'
                f'<p>{body}</aside>')
    return XP_RE.sub(rep, html_s)


def iq_doc_html(c: dict, it: IqItem, body: str, toc: list, prev: IqItem | None, nxt: IqItem | None) -> str:
    tlinks = "".join(f'<li class="l{lv}"><a href="#{hid}">{esc(re.sub(r"[`*]", "", tx))}</a></li>' for lv, tx, hid in toc)
    tnav = (f'<nav class="toc" aria-label="Mục lục bài"><h2>{ico("list")}Trong bài</h2><ul>{tlinks}</ul></nav>'
            if tlinks else "<span></span>")
    mtoc = (f'<details class="iqtoc"><summary>{ico("list")}Mục lục bài</summary><ul>{tlinks}</ul></details>' if tlinks else "")
    score = f'<p class="iqscore" aria-live="off"></p>' if it.nq else ""
    pager = []
    for lab, x, cls in (("← Bài trước", prev, ""), ("Bài sau →", nxt, " r")):
        pager.append(f'<a class="pg{cls}" href="#{x.id}"><span class="meta">{lab}</span>{esc(x.title)}</a>' if x else "<span></span>")
    return (f'<div class="lesson iqlesson" data-topic="istqb-{c["id"]}"><article aria-labelledby="h-{it.id}">'
            f'<header class="lhead">{iq_ico("seal", "i wm")}'
            f'<p class="ltopic"><span class="tico">{iq_ico("seal")}</span>{esc(c["code"])} · {IQ_TYPES[it.kind]}</p>'
            f'<h1 id="h-{it.id}" tabindex="-1">{esc(it.title)}</h1><div class="badges">{iq_badges(it)}</div></header>'
            f'{mtoc}{score}{body}'
            f'<div class="donebox iqdone"><div class="dq"><p>Đọc xong bài này? Đánh dấu để theo dõi tiến độ {esc(c["code"])}.</p>'
            f'<button type="button" class="iqread" data-id="{it.id}" aria-pressed="false">{ico("checkc")}'
            '<span class="t">Đánh dấu đã đọc</span></button></div></div>'
            f'<p class="meta src">File trong repo istqb-study: <code>{esc(it.src)}</code></p>'
            f'<nav class="pager iqpager" aria-label="Chuyển bài">{"".join(pager)}</nav></article>{tnav}</div>')


def iq_exam_html(c: dict, it: IqItem, ctx: Ctx, kept: list[str]) -> str:
    f, ex = c["facts"], it.exam
    total = ex["max"]
    pass_pts = iq_pass(f, total)
    qs = "".join(iq_quiz(q, f"{it.id}--q{q['n']}", f"{it.id}.q{q['n']}", ctx, True) for q in ex["qs"])
    pts_note = f" · {total} điểm" if total != len(ex["qs"]) else ""
    mins, ext = f["min"] or 60, f["ext"] or round((f["min"] or 60) * 1.25)
    return (f'<div class="lesson solo iqexam" data-topic="istqb-{c["id"]}" data-exam="{it.id}"><article aria-labelledby="h-{it.id}">'
            f'<header class="lhead">{iq_ico("timer", "i wm")}'
            f'<p class="ltopic"><span class="tico">{iq_ico("timer")}</span>{esc(c["code"])} · Đề thi thử</p>'
            f'<h1 id="h-{it.id}" tabindex="-1">{esc(it.title)}</h1><div class="badges">{iq_badges(it)}</div></header>'
            '<div class="iqx-res" tabindex="-1" hidden></div><div class="iqx-intro"><ul class="iqfacts">'
            f'<li>{len(ex["qs"])} câu{pts_note}</li><li>Đỗ khi đạt {pass_pts}/{total} điểm</li>'
            f'<li>{mins} phút, {ext} phút nếu chọn +25 %</li></ul>'
            '<p>Làm như thi thật: chọn đáp án cho mọi câu, không xem giải thích, hết giờ thì bài tự nộp. Câu "Select TWO options" '
            'phải chọn đúng cả hai lựa chọn mới được điểm. Nộp xong mới thấy điểm, đỗ hay chưa, điểm theo chương và K-level, '
            'rồi xem lại từng câu kèm giải thích.</p>'
            '<fieldset class="iqx-time"><legend>Thời gian làm bài</legend>'
            f'<label><input type="radio" name="iqx-time-{it.id}" value="std" checked> {mins} phút</label>'
            f'<label><input type="radio" name="iqx-time-{it.id}" value="ext"> {ext} phút (+25 %, khi thi bằng ngôn ngữ không phải '
            'tiếng mẹ đẻ)</label></fieldset><p class="iqx-resume meta" hidden></p>'
            f'<div class="dact"><button type="button" class="btn pri iqx-start">{iq_ico("timer")}Bắt đầu thi</button></div>'
            '<div class="iqx-hist"></div></div>'
            '<div class="iqx-run" hidden><div class="iqx-bar" role="region" aria-label="Thời gian và nộp bài">'
            f'<span class="iqx-tw">{iq_ico("timer")}<span class="iqx-tl">Còn lại</span> '
            '<span class="iqx-timer" role="timer" aria-live="off" aria-atomic="true">--:--</span></span>'
            '<span class="iqx-count"></span><button type="button" class="btn pri iqx-submit">Nộp bài</button>'
            '<button type="button" class="btn iqx-back" hidden>Về kết quả</button></div>'
            '<nav class="iqx-nav" aria-label="Chuyển nhanh tới câu"></nav>'
            f'<div class="iqx-qs">{qs}</div></div>'
            f'<p class="meta src">File trong repo istqb-study: <code>{esc(it.src)}</code> và '
            f'<code>{esc(it.src[:-3])}-dap-an.md</code></p></article><span></span></div>')


def iq_pass(f: dict, total: int) -> int:
    """Điểm cần để đỗ: theo tỉ lệ của bài thi thật (vd 26/40, 29/44), quy ra số điểm của đề này."""
    if f["pass"] and f["of"]:
        if total == f["of"]:
            return f["pass"]
        return -(-f["pass"] * total // f["of"])
    return -(-65 * total // 100)


def iq_ico(name: str, cls: str = "i") -> str:
    return f'<svg class="{cls}" aria-hidden="true"><use href="#iqi-{name}"/></svg>'


def iq_sprite() -> str:
    return ('<svg class="sprite" aria-hidden="true" focusable="false"><defs>'
            + "".join(f'<symbol id="iqi-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in IQ_ICONS.items())
            + "</defs></svg>")


def iq_views_html(certs: list[dict]) -> str:
    """Trang chủ ISTQB, trang từng chứng chỉ (tĩnh, JS chỉ lọc và tô tiến độ) và khung bài (JS dựng từ file dữ liệu)."""
    cards = []
    for c in certs:
        f = c["facts"]
        exams = [x for x in c["items"] if x.exam]
        lessons = [x for x in c["items"] if not x.exam]
        pts = f" · {f['pts']} điểm" if f["pts"] and f["pts"] != f["q"] else ""
        facts = (f'<li>{f["q"]} câu{pts}</li><li>Đỗ: {f["pass"]}/{f["of"]} ({100 * f["pass"] // f["of"]} %)</li>'
                 if f["of"] else "") + (f'<li>{f["min"]} phút · {f["ext"]} phút (+25 %)</li>' if f["min"] else "")
        cards.append(
            f'<article class="iqcert" data-topic="istqb-{c["id"]}"><span class="iqseal">{iq_ico("seal")}</span>'
            f'<h2><a href="#istqb-{c["id"]}"><span class="iqcode">{esc(c["code"])}</span>'
            f'<span class="iqname">{esc(c["name"])}</span></a></h2><ul class="iqfacts">{facts}</ul>'
            f'<p class="iqmeta">{len(lessons)} bài · {len(exams)} đề thi thử'
            f'{" · đang soạn nội dung" if len(lessons) <= 1 and not exams else ""}</p>'
            f'<p class="iqprog" data-cert="{c["id"]}">Chưa bắt đầu</p></article>')
    official = " · ".join(f'<a href="{esc(c["facts"]["official"])}" rel="noopener" target="_blank">{esc(c["code"])} trên istqb.org</a>'
                          for c in certs if c["facts"]["official"])
    home = (f'<section class="iqv" id="iqv-home" hidden><div class="iqhero">{IQ_ART}<div>'
            f'<p class="iqkick">{iq_ico("seal")}Khu luyện thi riêng</p><h1 id="iqh-home" tabindex="-1">Luyện thi chứng chỉ ISTQB</h1>'
            '<p class="lead">Lý thuyết theo learning objective, câu luyện có giải thích và đề thi thử bấm giờ cho từng chứng chỉ. '
            'Câu hỏi viết song ngữ: tiếng Anh như đề thật, tiếng Việt ngay dưới. Khu này tách khỏi các bài QA: '
            'không tính vào lộ trình học và số bài đã đọc ở trang chính.</p></div></div>'
            f'<div class="iqcerts">{"".join(cards)}</div>'
            f'<p class="meta iqsrc">Nội dung lấy từ repo <a href="{IQ_REPO_URL}" rel="noopener" target="_blank">istqb-study trên GitHub</a>; '
            f'câu hỏi tự soạn theo learning objective, không chép đề chính thức. Trang chính thức: {official}.</p></section>')
    views = [home]
    for c in certs:
        f = c["facts"]
        items = c["items"]
        chs = [ch for ch in f["chapters"]] or [(n, "", 0) for n in sorted({x for it in items for x in it.chapters})]
        ks = sorted({k for it in items for k in it.ks})
        kinds = [k for k in IQ_TYPES if any(it.kind == k for it in items)]

        def chip(g: str, v: str, label: str, cnt: int) -> str:
            return (f'<button type="button" class="iqchip" data-g="{g}" data-v="{v}" aria-pressed="false">{ico("check", "i ck")}'
                    f'{esc(label)}<span class="c"><span class="sr">, </span>{cnt}<span class="sr"> mục</span></span></button>')
        ch_chips = "".join(chip("ch", str(n), f"Chương {n}", sum(1 for it in items if n in it.chapters)) for n, _t, _q in chs)
        k_chips = "".join(chip("k", k, k, sum(1 for it in items if k in it.ks)) for k in ks)
        t_chips = "".join(chip("kind", k, IQ_TYPES[k], sum(1 for it in items if it.kind == k)) for k in kinds)
        cards = []
        for it in items:
            cards.append(f'<a class="iqcard" href="#{it.id}" data-id="{it.id}" data-ch="{" ".join(map(str, it.chapters))}" '
                         f'data-k="{" ".join(it.ks)}" data-kind="{it.kind}"><h3>{esc(it.title)}</h3>'
                         f'<p>{esc(it.summary)}</p><div class="badges">{iq_badges(it)}'
                         '<span class="b rd" hidden>Đã đọc</span><span class="b iqbest" hidden></span></div></a>')
        chap_rows = "".join(f'<li><span class="qn" aria-hidden="true">{n}</span><span>Chương {n}{": " + esc(t) if t else ""}</span>'
                            f'{f"<span class=meta>{q} câu</span>" if q else ""}</li>' for n, t, q in f["chapters"])
        groups = "".join(f'<div class="fg"><h2 id="iqfg-{c["id"]}-{g}">{lab}</h2><div class="chips" role="group" '
                         f'aria-labelledby="iqfg-{c["id"]}-{g}">{chips}</div></div>'
                         for g, lab, chips in (("ch", "Chương", ch_chips), ("k", "K-level", k_chips), ("kind", "Loại", t_chips)) if chips)
        skipped = (f'<p class="meta iqskip">{len(c["skipped"])} đề thi thử đang tạm ẩn vì file đề hoặc đáp án chưa đọc được.</p>'
                   if c["skipped"] else "")
        pts = f" · {f['pts']} điểm" if f["pts"] and f["pts"] != f["q"] else ""
        facts = (f'<span class="b iqfact">{f["q"]} câu{pts}</span>' if f["q"] else "") + (
            f'<span class="b iqfact">Đỗ {f["pass"]}/{f["of"]}</span>' if f["of"] else "") + (
            f'<span class="b tm">{f["min"]} phút · +25 %: {f["ext"]} phút</span>' if f["min"] else "")
        off = (f'<p class="iqoff"><a href="{esc(f["official"])}" rel="noopener" target="_blank">Trang chính thức {esc(c["code"])} '
               'trên istqb.org</a> (syllabus, đề mẫu, cấu trúc đề)</p>' if f["official"] else "")
        views.append(
            f'<section class="iqv iqcertv" id="iqv-{c["id"]}" data-cert="{c["id"]}" data-topic="istqb-{c["id"]}" hidden>'
            f'<header class="lhead">{iq_ico("seal", "i wm")}<p class="ltopic"><span class="tico">{iq_ico("seal")}</span>{esc(c["name"])}</p>'
            f'<h1 id="iqh-{c["id"]}" tabindex="-1">{esc(c["code"])}</h1><div class="badges">{facts}</div>{off}'
            f'<p class="iqprog" data-cert="{c["id"]}"></p></header>'
            f'<details class="reviewbox iqwrong" hidden><summary>{iq_ico("xmark")}<span class="rt">Câu sai cần xem lại</span>'
            f'{ico("chev", "i chev")}</summary><div class="rvbody"><p class="meta">Câu luyện bạn trả lời sai và câu sai ở lượt thi thử '
            'gần nhất. Làm lại đúng thì câu luyện tự rời danh sách.</p><ol class="iqwlist"></ol></div></details>'
            + (f'<details class="iqchap"><summary>Cấu trúc đề theo chương</summary><ol role="list">{chap_rows}</ol></details>'
               if chap_rows else "")
            + f'<div class="iqfilters">{groups}<button type="button" class="reset iqreset">Bỏ lọc</button></div>'
            f'<p class="iqcnt" role="status" aria-live="polite"></p>{skipped}'
            f'<div class="grid iqgrid">{"".join(cards)}</div>'
            f'<div class="empty-state iqnone" hidden>{mascot()}<p><strong>Chưa có mục nào khớp bộ lọc.</strong></p></div></section>')
    views.append('<section class="iqv" id="iqv-doc" hidden></section>')
    return "".join(views)


def iq_bar_html() -> str:
    return ('<div class="iqbar" id="iqbar" hidden><nav class="iqcrumb" aria-label="Khu ISTQB"></nav>'
            f'<fieldset class="iqlang"><legend>{iq_ico("lang")}Câu hỏi</legend>'
            '<label><input type="radio" name="iql" value="both" checked><span>EN + VI</span></label>'
            '<label><input type="radio" name="iql" value="en"><span>Chỉ EN</span></label>'
            '<label><input type="radio" name="iql" value="vi"><span>Chỉ VI</span></label></fieldset></div>')


def iq_promo_html(certs: list[dict]) -> str:
    codes = ", ".join(c["code"].split(" ")[0] for c in certs)
    return (f'<a class="iqpromo" href="#istqb"><span class="iqseal">{iq_ico("seal")}</span><span class="iqpt">'
            f'<span class="k">Khu riêng</span><strong>Luyện thi ISTQB</strong>'
            f'<span class="meta">{codes} · đề thi thử bấm giờ · câu hỏi song ngữ Anh–Việt</span></span>'
            f'<span class="go" aria-hidden="true">{ico("arrow")}</span></a>')


class _Tree(HTMLParser):
    """HTML do chính generator sinh ra -> cây JSON [tag, {thuộc tính} | 0, con…] để JS dựng bằng createElement."""
    VOID = {"br", "img", "hr", "input", "wbr", "col", "source"}
    BANNED = {"script", "style", "iframe", "object", "embed", "form", "base", "meta", "link", "frame"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root: list = ["#", 0]
        self.stack = [self.root]

    def _node(self, tag: str, attrs: list) -> list:
        if tag in self.BANNED:
            raise SystemExit(f"LỖI: nội dung ISTQB sinh ra thẻ <{tag}>")
        a = {}
        for k, v in attrs:
            v = v or ""
            if k.startswith("on") or re.match(r"\s*(?:javascript|data|vbscript):", v, re.I) and k in ("href", "src"):
                raise SystemExit(f"LỖI: nội dung ISTQB có thuộc tính không an toàn {k}={v[:40]}")
            a[k] = v
        return [tag, a or 0]

    def handle_starttag(self, tag, attrs):
        node = self._node(tag, attrs)
        self.stack[-1].append(node)
        if tag not in self.VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].append(self._node(tag, attrs))

    def handle_endtag(self, tag):
        for k in range(len(self.stack) - 1, 0, -1):
            if self.stack[k][0] == tag:
                del self.stack[k:]
                return

    def handle_data(self, data):
        if not data:
            return
        top = self.stack[-1]
        if len(top) > 2 and isinstance(top[-1], str):
            top[-1] += data
        else:
            top.append(data)


def iq_tree(html_s: str) -> list:
    t = _Tree()
    t.feed(html_s)
    t.close()
    return t.root[2:]


def iq_build(sources: dict[str, Path]) -> tuple[dict, list[str]]:
    """Gom, render, chia file dữ liệu cho mục ISTQB. Trả {certs, views, manifest, files {đường dẫn: nội dung}, html_all}."""
    certs, warn = iq_collect(sources)
    iq_render(certs)
    manifest = {"certs": {}, "items": {}, "exams": {}}
    files, html_all = {}, []
    for c in certs:
        f = c["facts"]
        manifest["certs"][c["id"]] = {"code": c["code"]}
        for it in c["items"]:
            it.html = iq_xp(it.html)
            rel = f"istqb/{c['id']}/{it.id.split('.', 1)[1]}.js"  # mỗi bài một file nhỏ: mở bài nào tải bài đó
            body = json.dumps(iq_tree(it.html), ensure_ascii=False, separators=(",", ":"))
            files[rel] = f'window.IQD=window.IQD||{{}};window.IQD["{it.id}"]={body};\n'
            html_all.append(it.html)
            manifest["items"][it.id] = {"c": c["id"], "t": it.title, "k": it.kind, "n": it.nq, "f": rel}
            if it.exam:
                total = it.exam["max"]
                manifest["exams"][it.id] = {"c": c["id"], "n": len(it.exam["qs"]), "m": total, "p": iq_pass(f, total),
                                            "min": f["min"] or 60, "ext": f["ext"] or round((f["min"] or 60) * 1.25)}
    return {"certs": certs, "manifest": manifest, "files": files, "html": "".join(html_all), "warn": warn}


def runon_paras(page: str) -> list[str]:
    """Đoạn văn chứa danh sách bị dính (mẫu "Rủi ro: - a - b"): dấu hiệu bộ chuyển markdown bỏ sót danh sách."""
    out = []
    for p in re.findall(r"<p>(.*?)</p>", page, re.S):
        t = html.unescape(re.sub(r"<[^>]+>", "", p))
        if len(re.findall(r"(?:^|\s)-\s", t)) >= 2 or re.search(r"(?:^|\s)1\.\s.*\s2\.\s", t):
            out.append(t[:90])
    return out


def csp(js: str | None = None) -> str:
    # style 'unsafe-inline': Mermaid chèn <style> vào SVG; script chỉ cho JS nội tuyến (băm), file vendor và istqb/*.js cùng nguồn
    return (f"default-src 'none'; script-src '{sha(js if js is not None else page_js(None))}' 'self'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; font-src 'self' data:; base-uri 'none'; form-action 'none'")


PRIVATE = [r"[A-Za-z]:[\\/]Users", r"/Users/", r"/home/", r"AppData", r"file:/",
           r"[\w.+-]+@(?:gmail|yahoo|outlook|hotmail|icloud)\.com"]
TEXT_EXT = {".sql", ".svg", ".txt", ".csv", ".json", ".yml", ".yaml", ".md"}


# trang chạy được dưới đường dẫn con (vd GitHub Pages /qa-learning-notes/): không đường dẫn tuyệt đối, không file:, không máy local
ABS_REFS = [r'(?:src|href|action)\s*=\s*"/', r"url\(\s*['\"]?/(?!/)", r"\bfile:/", r"\blocalhost\b", r"127\.0\.0\.1",
            r"\.src\s*=\s*'/"]
# mã nhập từ link hoặc file không bao giờ được chạy: JS của trang không dùng các API biến chuỗi thành mã hoặc HTML
JS_FORBIDDEN = ["eval(", "new Function", "innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "setTimeout('",
                'setTimeout("', "srcdoc"]


def absolute_refs(page: str) -> list[str]:
    return [p for p in ABS_REFS if re.search(p, page)]


def js_forbidden(js: str) -> list[str]:
    return [p for p in JS_FORBIDDEN if p in js]


def privacy_hits(page: str) -> list[str]:
    return [p for p in PRIVATE if re.search(p, page)]


def copy_files(notes: Path, out_dir: Path, files: set[str]) -> list[str]:
    """Chép ảnh và file đính kèm được bài trỏ tới sang site/, giữ nguyên đường dẫn tương đối; trả lỗi riêng tư nếu có."""
    hits = []
    for rel in sorted(files):
        src = notes / rel
        if src.suffix.lower() in TEXT_EXT:
            found = privacy_hits(src.read_text(encoding="utf-8", errors="replace"))
            if found:
                hits.append(f"{rel}: {', '.join(found)}")
                continue
        dst = out_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    return hits


def copy_vendor(out_dir: Path) -> str:
    src = VENDOR_SRC / "mermaid.min.js"
    if not src.exists():
        return "thiếu vendor/mermaid.min.js: sơ đồ sẽ hiện dạng mã"
    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    if digest != MERMAID_SHA256:
        raise SystemExit(f"LỖI: mermaid.min.js sai checksum ({digest}), không ghi file")
    (out_dir / "vendor").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, out_dir / "vendor" / "mermaid.min.js")
    lic = VENDOR_SRC / "mermaid-LICENSE.txt"
    if lic.exists():
        shutil.copyfile(lic, out_dir / "vendor" / "mermaid-LICENSE.txt")
    return f"mermaid {MERMAID_VERSION} sha256 khớp"


PARSER_TEST_JS = r"""
const known = Object.assign(Object.create(null), {'t.a': 1, 't.b': 1});
const b = s => Buffer.from(s).toString('base64url');
const out = {};
const T = async (name, code) => {
  try { await QLP.decode(code, known); out[name] = 'ok'; } catch (e) { out[name] = e && e.ql ? 'rejected' : 'crash: ' + e; }
};
(async () => {
  const enc = await QLP.encode({r: ['t.a'], w: {'t.b': [2, 0]}, k: {'t.a': [1]}});
  const rt = await QLP.decode(enc, known);
  out.roundtrip = [enc.slice(0, 4), rt.r, rt.w, rt.k, rt.skipped];
  const link = 'https://example.github.io/qa-learning-notes/#import=' + enc;
  out.fromLink = (await QLP.decode('  ' + link + '  ', known)).r;
  await T('empty', '');
  await T('garbage', 'hello world');
  await T('oversized', 'QL0.' + 'A'.repeat(30000));
  await T('html', 'QL0.<script>alert(1)</script>');
  await T('jsurl', 'javascript:alert(1)');
  await T('badb64', 'QL0.@@@@');
  await T('notjson', 'QL0.' + b('{not json'));
  await T('wrongtype', 'QL0.' + b('{"v":1,"r":"<img src=x onerror=alert(1)>"}'));
  await T('badversion', 'QL0.' + b('{"v":2,"r":[]}'));
  await T('array', 'QL0.' + b('[1,2]'));
  await T('toomany', 'QL0.' + b(JSON.stringify({v: 1, r: Array(5000).fill('t.a')})));
  await T('badzip', 'QL1.' + b('not deflate data at all'));
  const big = new TextEncoder().encode('{"v":1,"r":["' + ' '.repeat(1000000) + '"]}');
  const z = new Uint8Array(await new Response(new Blob([big]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer());
  const bomb = 'QL1.' + Buffer.from(z).toString('base64url');
  out.bombSmall = bomb.length < 20000;
  await T('bomb', bomb);
  const p = await QLP.decode('QL0.' + b('{"v":1,"r":["__proto__","t.a","t.zz","T.A","constructor"],'
    + '"w":{"__proto__":[1],"constructor":[1],"t.a":[1.5,-1,2,2,"3",1000]}}'), known);
  out.proto = [p.r, Object.assign({}, p.w), p.skipped, ({}).polluted === undefined && Object.getPrototypeOf(p.w) === null];
  try { QLP.validate(QLP.parseJSON('{"app":"khac","v":1,"r":[]}'), known); out.otherApp = 'ok'; } catch (e) { out.otherApp = e.ql ? 'rejected' : 'crash'; }
  const f = QLP.validate(QLP.parseJSON('{"app":"qa-learning-notes","v":1,"r":["t.b"],"k":{"t.a":[0,3]},"w":{"t.a":[0]}}'), known);
  out.file = [f.r, Object.assign({}, f.w), Object.assign({}, f.k)];
  console.log(JSON.stringify(out));
})().catch(e => console.log(JSON.stringify({fatal: String(e && e.stack || e)})));
"""


def parser_selftest() -> list[tuple]:
    """Chạy đúng đoạn JS đọc mã chuyển tiến độ (giữa /*PARSE*/ và /*ENDPARSE*/) bằng node với dữ liệu thường, độc hại và quá cỡ.
    Không có node thì bỏ qua và báo (script vẫn chỉ cần thư viện chuẩn)."""
    import subprocess
    node = shutil.which("node")
    if not node:
        print("bỏ qua kiểm bộ đọc mã nhập: không có node trong PATH")
        return []
    js = page_js(IQ_DUMMY)  # bản có ISTQB: phần đọc mã nhập gồm cả mục "iq"; phần cũ phải chạy như trước
    code = js[js.index("/*PARSE*/"):js.index("/*ENDPARSE*/")]
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "parser_test.js"
        f.write_text(code + PARSER_TEST_JS, encoding="utf-8")
        f2 = Path(tmp) / "iq_parser_test.js"
        f2.write_text(code + "const known = Object.assign(Object.create(null), {'t.a': 1});\n" + IQ_PARSER_TEST_JS, encoding="utf-8")
        res2 = subprocess.run([node, str(f2)], capture_output=True, text=True, encoding="utf-8", timeout=60)
        res = subprocess.run([node, str(f)], capture_output=True, text=True, encoding="utf-8", timeout=60)
    try:
        got = json.loads(res.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return [((res.stdout + res.stderr)[:300], "node chạy bộ đọc mã nhập")]
    rej = "rejected"
    exp = {"roundtrip": ["QL1.", ["t.a"], {"t.b": [0, 2]}, {"t.a": [1]}, 0], "fromLink": ["t.a"],
           "empty": rej, "garbage": rej, "oversized": rej, "html": rej, "jsurl": rej, "badb64": rej, "notjson": rej,
           "wrongtype": rej, "badversion": rej, "array": rej, "toomany": rej, "badzip": rej, "bombSmall": True, "bomb": rej,
           "proto": [["t.a"], {"t.a": [2]}, 11, True], "otherApp": rej,
           "file": [["t.b"], {"t.a": [0]}, {"t.a": [3]}]}
    try:
        got2 = json.loads(res2.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        got2 = {"fatal": (res2.stdout + res2.stderr)[:300]}
    exp2 = {"iqRoundtrip": [["t.a"], ["istqb-ctfl.ly-thuyet.ch01"], ["istqb-ctfl.ly-thuyet.ch01.q3"], ["istqb-ctfl.de-thi-thu.de-01"], 1, 4],
            "iqOld": True, "iqBad": "rejected"}
    return ([((k, got.get(k, got.get("fatal"))), (k, v)) for k, v in exp.items()]
            + [((k, got2.get(k, got2.get("fatal"))), (k, v)) for k, v in exp2.items()])


IQ_DUMMY = {"certs": {}, "items": {}, "exams": {}}


def iq_selftest() -> list[tuple]:
    """Bộ đọc đề thi thử ISTQB: một đáp án, chọn hai, thiếu đáp án, lệch số câu; song ngữ; khung kinh nghiệm; link ngoài."""
    def q(n: int, opts: str = "abcd", sel: str = "ONE") -> list[str]:
        out = [f"**Câu {n}**", "", f"Question {n}?<br>", f"*Câu hỏi {n}?*", ""]
        for o in opts:
            out += [f"{o}) Option {o}<br>", f"*Lựa chọn {o}*", ""]
        return out + [f"Select {sel} option{'s' if sel != 'ONE' else ''}.<br>", "*Chọn đáp án.*", ""]

    def table(rows: list[tuple]) -> list[str]:
        return ["# Đáp án", "", "| Câu | Đáp án | LO | K |", "|---|---|---|---|"] + [f"| {n} | {a} | FL-{n}.1.1 | K2 |" for n, a in rows]

    def run(qs: list[str], ans: list[str]) -> object:
        try:
            e = iq_exam(["# Đề", "## Chương 1: A"] + qs, ans, "de-99.md", "de-99-dap-an.md")
            return [(x["n"], x["ans"], x["sel"], x["ch"], x["k"]) for x in e["qs"]]
        except IqError as err:
            return "lỗi: " + str(err)
    out = [
        (run(q(1) + q(2), table([(1, "c"), (2, "a")])), [(1, ["c"], 1, 1, "K2"), (2, ["a"], 1, 2, "K2")]),
        (run(q(1, "abcde", "TWO"), table([(1, "b, e")])), [(1, ["b", "e"], 2, 1, "K2")]),
    ]
    miss = run(q(1) + q(2), table([(1, "c")]))
    out.append((isinstance(miss, str) and miss.startswith("lỗi: de-99-dap-an.md:5: số câu không khớp"), True))
    miss2 = run(q(1) + q(2), ["### Câu 1 (FL-1.1.1, K1)", "**Đáp án: c**"])
    out.append((isinstance(miss2, str) and "de-99.md:" in miss2 and "câu 2 thiếu đáp án" in miss2, True))
    more = run(q(1), table([(1, "a"), (2, "b")]))
    out.append((isinstance(more, str) and "đề có 1 câu, bảng đáp án có 2 dòng" in more, True))
    two_one = run(q(1, "abcde", "TWO"), table([(1, "b")]))
    out.append((isinstance(two_one, str) and "yêu cầu chọn 2" in two_one, True))
    conflict = run(q(1), table([(1, "a")]) + ["", "### Câu 1 (FL-1.1.1, K2)", "", "**Đáp án: b**"])
    out.append((isinstance(conflict, str) and "bảng ghi a, phần giải thích ghi b" in conflict, True))
    # điểm theo câu (cột Điểm) và dòng Tổng ở cuối bảng, như đề CTAL-TA / CTAL-TAE
    wt = ["| Câu | Đáp án | K | LO | Điểm |", "|---|---|---|---|---|", "| 1 | c | K3 | TA-3.1.1 | 2 |", "| 2 | a | K2 | TA-1.1.1 | 1 |"]
    try:
        e = iq_exam(q(1) + q(2), wt + ["| **Tổng** | | | | **3** |"], "de-99.md", "de-99-dap-an.md")
        out.append(((e["max"], [x["pts"] for x in e["qs"]], [x["ch"] for x in e["qs"]]), (3, [2, 1], [3, 1])))
    except IqError as err:
        out.append((str(err), "đọc được đề có cột Điểm"))
    bad_total = run(q(1) + q(2), wt + ["| Tổng | | | | 5 |"])
    out.append((isinstance(bad_total, str) and "dòng Tổng ghi 5 điểm, cột Điểm cộng lại được 3" in bad_total, True))
    ctx = Ctx("foundation/x.md", {}, {}, "t")
    ctx.bilingual, ctx.ext_ok = True, iq_ext_ok
    out.append((render_blocks(["Which one?<br>", "*Cái nào?*"], ctx),
                '<p class="bi"><span class="en" lang="en">Which one?</span><span class="vi" lang="vi">'
                '<span class="vt" aria-hidden="true">VI</span>Cái nào?</span></p>'))
    out.append((render_blocks(["Only English here."], ctx), "<p>Only English here.</p>"))
    out.append((inline("[đề](https://istqb.org/a) [riêng](https://github.com/x/y)", ctx),
                '<a href="https://istqb.org/a" rel="noopener" target="_blank">đề</a> <span class="xl">riêng</span>'))
    xp = iq_xp(render_blocks(["> **Kinh nghiệm thực tế (không phải nội dung syllabus):** chọn recall khi bỏ sót đắt."], ctx))
    out.append(('class="callout co-xp"' in xp and "Ngoài syllabus" in xp and "Chọn recall" in xp, True))
    lines, qs = iq_practice(["## Luyện", ""] + q(1) + ["<details><summary>Đáp án / Answer</summary>", "", "**Đáp án: b** · K2 · FL-1.1.1",
                                                    "", "b) đúng.", "</details>"], "x.md")
    out.append(([(x["n"], x["ans"]) for x in qs], [(1, ["b"])]))
    out.append((iq_tree('<p class="a">x &amp; y<br>z</p>'), [["p", {"class": "a"}, "x & y", ["br", 0], "z"]]))
    return out


def selftest() -> int:
    bad = contrast_report()
    ctx = Ctx("a/b.md", {"a/c.md": "a.c", "README.md": ""}, {}, "t")
    les = make_lesson(QUESTION_BANKS, f"{QUESTION_BANKS}/01.md",
                      ["# Ôn tập", "", "- **Cấp độ**: nâng cao", "- **Thời gian làm**: khoảng 120 phút"], "x", "khai-niem", 1)
    kata = make_lesson("k", "k/kata-01.md", ["# Kata", "- **Độ khó**: cơ bản", "- **Thời gian gợi ý**: 20–30 phút",
                                             "## Lời giải"], "y", "kata", 1)
    checks = [
        (inline("[về đầu](../README.md) ![sơ đồ](https://ex.am/a.png)", ctx),
         '<a href="#">về đầu</a> <span class="meta">[Hình: sơ đồ]</span>'),
        ((les.types, les.level, les.time), (["tu-kiem"], "nang-cao", "120 phút làm")),
        ((kata.types, kata.level, kata.time), (["kata"], "co-ban", "20–30 phút làm")),
        (inline("**đậm** và `x|y` [c](c.md) https://ex.am/p.", ctx),
         '<strong>đậm</strong> và <code>x|y</code> <a href="#a.c">c</a> <a href="https://ex.am/p" rel="noopener" target="_blank">https://ex.am/p</a>.'),
        (inline("<script>", ctx), "&lt;script&gt;"),
        (split_row("| a | `b|c` | d\\|e |"), ["a", "`b|c`", "d|e"]),
        # SR-A-06: danh sách ngay sau dòng chữ, không có dòng trống (như GitHub)
        (render_blocks(["Rủi ro:", "- a", "- b"], ctx), "<p>Rủi ro:</p>\n<ul><li>a</li><li>b</li></ul>"),
        (render_blocks(["Các bước:", "1. x", "2. y"], ctx), "<p>Các bước:</p>\n<ol><li>x</li><li>y</li></ol>"),
        (render_blocks(["Ra mắt năm", "2026. Sau đó"], ctx), "<p>Ra mắt năm 2026. Sau đó</p>"),
        (render_blocks(["<details><summary>Đáp án</summary>", "", "Lý do:", "- a", "- b", "</details>"], ctx),
         '<details class="ans"><summary>Đáp án</summary><div class="ansbody"><p>Lý do:</p>\n<ul><li>a</li><li>b</li></ul></div></details>'),
        (render_blocks(["- ý chính", "  Giải thích:", "  - ý con"], ctx),
         "<ul><li>ý chính Giải thích:\n<ul><li>ý con</li></ul></li></ul>"),
        (runon_paras("<p>Rủi ro: - a - b</p><p>Bước 1. x 2. y</p><p>A - B</p>"), ["Rủi ro: - a - b", "Bước 1. x 2. y"]),
        # SR-A-09: mục tra cứu nhanh không mang cấp độ bài học, cấp kỳ vọng thành nhãn riêng
        ([(x.types, x.level, x.expect) for x in split_concepts(
            "modern-testing-practices", "m/README.md",
            ["# M", "| # | Khái niệm | Cấp độ kỳ vọng |", "|---|---|---|", "| 1 | Shift-left | Junior biết, Mid làm |",
             "## 1. Nhóm", "### 1. Shift-left", "- **Là gì**: x"])[1:]], [(["tra-cuu"], "", "Junior biết, Mid làm")]),
        (drop_badge_meta(["- **Cấp độ**: nâng cao", "- **Cập nhật**: 2026", "## A", "- **Cấp độ**: giữ"],
                         Lesson("x", "t", "t/a.md", "T", [], level="nang-cao")),
         ["- **Cập nhật**: 2026", "## A", "- **Cấp độ**: giữ"]),
    ]
    # lộ trình: đường dẫn không còn bài thì bỏ và cảnh báo, số thứ tự đếm trên bài có thật
    with tempfile.TemporaryDirectory() as tmp:
        pf = Path(tmp) / "lo-trinh.json"
        pf.write_text(json.dumps({"blocks": [{"id": "1a", "title": "A", "lessons": ["t/a.md", "t/khong-co.md", "t/b.md"]}]}),
                      encoding="utf-8")
        ls = [Lesson("t.a", "t", "t/a.md", "A", []), Lesson("t.b", "t", "t/b.md", "B", [])]
        pth, warn = load_path(ls, pf)
        checks.append(((pth["total"], len(warn), ls[1].path), (2, 1, "khối 1a, bài 2/2")))
    # bảo vệ trang khi đưa lên GitHub Pages: đường dẫn tương đối, JS không có API chạy chuỗi thành mã/HTML
    checks.append((absolute_refs('<a href="#x"></a><img src="assets/a.png"><script src="vendor/m.js"></script>'), []))
    checks.append((len(absolute_refs('<img src="/a.png"> file:///c http://localhost:8000')), 3))
    checks.append((js_forbidden(page_js(None)), []))
    checks.append((js_forbidden(page_js(IQ_DUMMY)), []))
    # không có --istqb: JS không còn chỗ đánh dấu nào (trang giống bản trước khi có mục ISTQB)
    checks.append((re.findall(r"/\*IQ[A-Z-]*\*/", page_js(None)), []))
    checks += iq_selftest()
    parser = parser_selftest()
    checks += parser
    fails = [f"{got!r} != {exp!r}" for got, exp in checks if got != exp]
    for line in bad + fails:
        print("LỖI:", line)
    n_pairs = len(contrast_pairs())
    print(f"tương phản: {n_pairs - len(bad)}/{n_pairs} cặp đạt ngưỡng WCAG AA (chữ 4,5:1, viền điều khiển 3:1; "
          f"token, {len(TOPIC_STYLE)} chủ đề, khu ISTQB, Mermaid; cả hai chế độ); markdown, bảo vệ đường dẫn, bộ đọc mã nhập "
          f"và bộ đọc đề ISTQB: {len(checks) - len(fails)}/{len(checks)}")
    return 1 if bad or fails else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--notes", default=str(DEFAULT_NOTES))
    ap.add_argument("--out", default=str(DEFAULT_NOTES / "site" / "index.html"))
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--istqb", action="append", default=[], metavar="DIR",
                    help="gốc repo istqb-study hoặc một thư mục chứng chỉ (foundation, ct-ai, ctal-ta, ctal-tae); lặp lại được")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if a.selftest:
        return selftest()
    if contrast_report():  # màu dưới ngưỡng tương phản: dừng build, không ghi file
        print("LỖI: có cặp màu dưới ngưỡng tương phản WCAG AA, không sinh trang", file=sys.stderr)
        selftest()
        return 1
    notes = Path(a.notes).resolve()
    iq = None
    if a.istqb:
        srcs, iq_warn = iq_sources(a.istqb)
        for w in iq_warn:
            print(f"CẢNH BÁO: {w}")
        if srcs:
            iq = iq_build(srcs)
        else:
            print("CẢNH BÁO: --istqb không có chứng chỉ nào, trang không có mục ISTQB")
    page, stats, files, missing = build(notes, iq)
    every = page + (iq["html"] + "".join(iq["files"].values()) if iq else "")
    hits = privacy_hits(every)
    if hits:
        print("LỖI: HTML chứa đường dẫn máy hoặc dữ liệu cá nhân: " + ", ".join(hits), file=sys.stderr)
        return 1
    # nội dung ISTQB có ví dụ mã (vd BASE_URL = "http://localhost:8000"): chữ trong <pre>/<code> không phải link, không tính;
    # thuộc tính src/href và văn bản thường vẫn bị kiểm
    absr = absolute_refs(page + (re.sub(r"<pre\b.*?</pre>|<code\b.*?</code>", "", iq["html"], flags=re.S) if iq else ""))
    if absr:  # GitHub Pages phục vụ trang dưới /<tên repo>/: mọi đường dẫn phải tương đối
        print("LỖI: HTML có đường dẫn tuyệt đối hoặc máy local: " + ", ".join(absr), file=sys.stderr)
        return 1
    runon = runon_paras(page + (iq["html"] if iq else ""))
    if runon:  # SR-A-06: danh sách viết ngay sau dòng chữ phải thành <ul>/<ol>, không dính vào đoạn văn
        print(f"LỖI: {len(runon)} đoạn văn chứa danh sách bị dính, vd: " + " | ".join(runon[:3]), file=sys.stderr)
        return 1
    if page.count(REPO_URL + '"') != 1:  # quyết định: chỉ một link tới repo, nằm ở mục Giới thiệu
        print(f"LỖI: trang có {page.count(REPO_URL + chr(34))} link tới repo, cần đúng 1", file=sys.stderr)
        return 1
    n_iq = (page + (iq["html"] if iq else "")).count(IQ_REPO_URL + '"')
    if n_iq != (1 if iq else 0):  # khu ISTQB được thêm đúng một link tới repo istqb-study (trang chủ ISTQB)
        print(f"LỖI: trang có {n_iq} link tới repo istqb-study, cần {1 if iq else 0}", file=sys.stderr)
        return 1
    out = Path(a.out)
    if out.parent.exists() and out.parent.name == "site":  # dọn bản cũ để không sót ảnh đã xóa
        shutil.rmtree(out.parent)
    out.parent.mkdir(parents=True, exist_ok=True)
    file_hits = copy_files(notes, out.parent, files)
    if file_hits:
        print("LỖI: file đính kèm chứa đường dẫn máy hoặc dữ liệu cá nhân: " + "; ".join(file_hits), file=sys.stderr)
        return 1
    vend = copy_vendor(out.parent)
    out.write_bytes(page.encode("utf-8"))
    if iq:
        for rel, body in iq["files"].items():
            dst = out.parent / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(body.encode("utf-8"))
        for w in iq["warn"]:
            print(f"CẢNH BÁO: {w}")
        for c in iq["certs"]:
            f = c["facts"]
            kinds = ", ".join(f"{IQ_TYPES[k]} {sum(1 for x in c['items'] if x.kind == k)}" for k in IQ_TYPES)
            sizes = [len(v.encode("utf-8")) for k, v in iq["files"].items() if k.startswith(f"istqb/{c['id']}/")]
            size = f"{sum(sizes) // 1024} KB trong {len(sizes)} file, file lớn nhất {max(sizes or [0]) // 1024} KB"
            print(f"ISTQB {c['code']}: {len(c['items'])} mục ({kinds}); {sum(x.nq for x in c['items'] if not x.exam)} câu luyện tương tác; "
                  f"đề {f['q']} câu, đỗ {f['pass']}/{f['of']}, {f['min']} phút; dữ liệu istqb/{c['id']}/: {size}")
            if c["en_only"]:
                print(f"  chưa song ngữ (hiện tiếng Anh): {', '.join(x.split('/', 1)[1] for x in c['en_only'])}")
    for w in stats["path_warn"]:
        print(f"CẢNH BÁO: {w}")
    for m in missing:
        print(f"CẢNH BÁO: ảnh không tìm thấy, hiện chữ thay thế: {m}")
    n_img = sum(1 for f in files if Path(f).suffix.lower() in IMAGE_EXT)
    print(f"đã ghi {out.parent.name}/{out.name}: {len(page.encode('utf-8')) // 1024} KB; {stats['lessons']} bài, {stats['topics']} chủ đề, "
          f"{stats['selfcheck']} bài tự kiểm, {stats['collapsible']} mục gập, {stats['mermaid']} sơ đồ, "
          f"{n_img} ảnh, {len(files) - n_img} file đính kèm; lộ trình {stats['path']} bài; đoạn danh sách dính 0; {vend}")
    print("loại: " + ", ".join(f"{k} {v}" for k, v in stats["types"].items()))
    print("cấp độ: " + ", ".join(f"{k} {v}" for k, v in stats["levels"].items()))
    print("chủ đề: " + ", ".join(f"{k} {v}" for k, v in stats["by_topic"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
