#!/usr/bin/env python3
"""Apply the work text note to a release build/ (11 VO lines + 6 product taglines).
Supports both the HyperFrames engine (data-composition-variables + compositions/*.html)
and the legacy Canvas 2D engine (P[] array in index.html).
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

EXPECTED_SCENES = ["cold", "thesis", "six", "spid3r", "yamos", "ysbase", "ide", "yconnect", "web", "one", "closing"]
EXPECTED_PRODUCTS = ["spid3r", "yamos", "ysbase", "ide", "yconnect", "web"]
PRODUCT_COMPS = {
    "spid3r": "03-spid3r.html",
    "yamos": "04-yamos.html",
    "ysbase": "05-ysbase.html",
    "ide": "06-ide.html",
    "yconnect": "07-yconnect.html",
    "web": "08-web.html",
}


def parse_note(note_text):
    meta = {}
    for line in note_text.splitlines():
        m = re.match(r"^(title|slug)\s*:\s*(.+?)\s*$", line)
        if m:
            meta[m.group(1)] = m.group(2)
    if "slug" not in meta:
        raise ValueError("Text note is missing 'slug:' metadata")

    vo_section = re.search(r"^## VOICEOVER\s*$(.*?)(?=^## |\Z)", note_text, re.M | re.S)
    if not vo_section:
        raise ValueError("Text note is missing a '## VOICEOVER' section")
    vo, current, buf = {}, None, []
    for line in vo_section.group(1).splitlines():
        m = re.match(r"^\[([a-z0-9_]+)\]\s*$", line.strip())
        if m:
            if current:
                vo[current] = " ".join(buf).strip()
            current, buf = m.group(1), []
        elif current and line.strip():
            buf.append(line.strip())
    if current:
        vo[current] = " ".join(buf).strip()
    if list(vo) != EXPECTED_SCENES:
        raise ValueError(f"Expected 11 scenes {EXPECTED_SCENES}, found {list(vo)}")
    if any(not value for value in vo.values()):
        raise ValueError("One or more voiceover scenes are empty")

    tag_section = re.search(r"^## PRODUCT TAGLINES\s*$(.*?)(?=^## |\Z)", note_text, re.M | re.S)
    tags = {}
    if tag_section:
        for line in tag_section.group(1).splitlines():
            m = re.match(r"^([a-z0-9_]+)\s*:\s*(.+?)\s*$", line.strip())
            if m:
                tags[m.group(1)] = m.group(2)
    if list(tags) != EXPECTED_PRODUCTS:
        raise ValueError(f"Expected 6 product taglines {EXPECTED_PRODUCTS}, found {list(tags)}")
    return meta, vo, tags


def read_text_preserve_newlines(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write_text_preserve_newlines(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def apply_audio(build_dir, vo):
    path = build_dir / "audio.py"
    lines = read_text_preserve_newlines(path).splitlines(keepends=True)
    current_id, updated = None, 0
    out = []
    for line in lines:
        m_id = re.search(r'"id"\s*:\s*"([a-z0-9_]+)"', line)
        if m_id:
            current_id = m_id.group(1)
        if '"text"' in line and current_id in vo:
            escaped = json.dumps(vo[current_id], ensure_ascii=False)[1:-1]
            line, n = re.subn(r'("text"\s*:\s*")(.*?)(")', lambda m: m.group(1) + escaped + m.group(3), line, count=1)
            if n:
                updated += 1
        out.append(line)
    if updated != len(EXPECTED_SCENES):
        raise ValueError(f"Updated {updated} VO lines in audio.py, expected {len(EXPECTED_SCENES)}")
    write_text_preserve_newlines(path, "".join(out))
    return updated


def apply_taglines(build_dir, tags, meta=None):
    path = build_dir / "index.html"
    text = read_text_preserve_newlines(path)

    # HyperFrames engine: data-composition-variables JSON + sub-composition fallbacks
    m_vars = re.search(r"(data-composition-variables=')(.*?)(')", text, re.S)
    if m_vars:
        variables = json.loads(m_vars.group(2))
        updated_vars = []
        for item in variables:
            vid = item.get("id", "")
            if vid.startswith("tagline_"):
                pid = vid.replace("tagline_", "", 1)
                if pid in tags:
                    item["default"] = tags[pid]
                    updated_vars.append(pid)
            elif vid == "film_title" and meta and meta.get("title"):
                item["default"] = meta["title"]
        if sorted(updated_vars) != sorted(EXPECTED_PRODUCTS):
            raise ValueError(f"Updated {updated_vars} tagline vars in index.html, expected {EXPECTED_PRODUCTS}")
        new_json = json.dumps(variables, indent=4, ensure_ascii=False)
        # Keep single-quoted attribute clean
        new_json = new_json.replace("'", "&#39;")
        text = text[:m_vars.start(2)] + new_json + text[m_vars.end(2):]
        write_text_preserve_newlines(path, text)

        # Also update fallback text inside each sub-composition HTML
        comps_dir = build_dir / "compositions"
        if comps_dir.exists():
            for pid, fname in PRODUCT_COMPS.items():
                cpath = comps_dir / fname
                if not cpath.exists():
                    continue
                ctext = read_text_preserve_newlines(cpath)
                var_name = f"tagline_{pid}"
                safe = html.escape(tags[pid], quote=False)
                ctext, n = re.subn(
                    rf'(data-var-text="{var_name}"[^>]*>)(.*?)(</)',
                    lambda m: m.group(1) + safe + m.group(3),
                    ctext,
                    count=1,
                    flags=re.S,
                )
                if n:
                    write_text_preserve_newlines(cpath, ctext)
        return len(updated_vars)

    # Legacy Canvas 2D fallback
    updated = []

    def repl(m):
        pid = m.group(2)
        if pid not in tags:
            return m.group(0)
        escaped = tags[pid].replace("\\", "\\\\").replace("'", "\\'")
        updated.append(pid)
        return m.group(1) + escaped + m.group(4)

    text = re.sub(r"(\{id:'([a-z0-9_]+)',.*?line:')(.*?)(')", repl, text, flags=re.S)
    if sorted(updated) != sorted(EXPECTED_PRODUCTS):
        raise ValueError(f"Updated {updated} taglines in index.html, expected {EXPECTED_PRODUCTS}")
    write_text_preserve_newlines(path, text)
    return len(updated)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("note", type=Path)
    parser.add_argument("build_dir", type=Path)
    args = parser.parse_args()
    meta, vo, tags = parse_note(args.note.read_text(encoding="utf-8"))
    vo_count = apply_audio(args.build_dir, vo)
    tag_count = apply_taglines(args.build_dir, tags, meta=meta)
    print(f"Applied work text note: {vo_count} voiceover lines, {tag_count} product taglines -> {args.build_dir}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"TEXT NOTE ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
