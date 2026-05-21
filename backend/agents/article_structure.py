"""Extract structural cues from a fetched corpus post and format them
for injection into a content-generation prompt.

Stateless, no LLM, no IO. Operates on `PostDetailRecord` (returned by
`library.index.LibraryIndex.post_detail`). Mirrors the sibling repo's
`content_agent._extract_article_structure` + `_get_article_context`
but uses our markdown corpus rather than scraped HTML.

The functions are exposed at module level so both `ContentAgent.generate_article`
and `ContentAgent.process_topic` can pull the same context without
duplicating extraction logic.
"""

import re

from library.index import PostDetailRecord

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
_CODE_BLOCK_RE = re.compile(r"```(\w*)\n(.*?)```", re.DOTALL)

_MAX_HEADINGS = 10
_OPENING_CHARS = 200
_TOP_LANG_DISPLAY = 3


def extract_article_structure(detail: PostDetailRecord) -> dict:
    body = detail.body_md or ""
    lines = body.split("\n")

    headings: list[dict] = []
    for line in lines:
        stripped = line.lstrip()
        if not stripped.startswith("#"):
            continue
        m = _HEADING_RE.match(stripped)
        if not m:
            continue
        level = len(m.group(1))
        text = m.group(2).strip()
        if text:
            headings.append({"level": level, "text": text})

    code_blocks: list[dict] = []
    for match in _CODE_BLOCK_RE.finditer(body):
        lang = match.group(1) or "unknown"
        code = match.group(2).strip()
        preview = code[:100] + "..." if len(code) > 100 else code
        code_blocks.append({"language": lang, "preview": preview})

    opening = ""
    for line in lines:
        candidate = line.strip()
        if not candidate or candidate.startswith("#") or candidate.startswith("```"):
            continue
        opening = candidate[:_OPENING_CHARS]
        break

    structure_summary = f"見出し{len(headings)}個、コードブロック{len(code_blocks)}個"
    langs = sorted({cb["language"] for cb in code_blocks if cb["language"] != "unknown"})
    if langs:
        structure_summary += f"（{', '.join(langs[:_TOP_LANG_DISPLAY])}）"

    return {
        "title": detail.title,
        "url": detail.url,
        "publisher": detail.publisher,
        "headings": headings[:_MAX_HEADINGS],
        "code_blocks": code_blocks[:5],
        "opening": opening,
        "structure_summary": structure_summary,
    }


def build_related_article_context(details: list[PostDetailRecord]) -> str:
    if not details:
        return ""
    parts = ["\n【関連する人気記事の構造分析】\n"]
    for i, detail in enumerate(details[:3], 1):
        struct = extract_article_structure(detail)
        part = f"\n■ 参考記事{i}: {struct['title']}\n"
        part += f"  構造: {struct['structure_summary']}\n"
        if struct["opening"]:
            part += f"  書き出し: {struct['opening'][:120]}...\n"
        if struct["headings"]:
            part += "  見出し構成:\n"
            for h in struct["headings"][:6]:
                indent = "    " + "  " * (max(h["level"], 1) - 1)
                part += f"{indent}- {h['text']}\n"
        langs = sorted({
            cb["language"] for cb in struct["code_blocks"] if cb["language"] != "unknown"
        })
        if langs:
            part += f"  使用言語: {', '.join(langs)}\n"
        parts.append(part)
    return "".join(parts)
