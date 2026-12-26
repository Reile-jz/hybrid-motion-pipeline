#!/usr/bin/env python3
"""Extract real text per page from planova-deck.pdf (full ToUnicode CMap decoding).

Handles both (..) Tj literal strings and <HEX> Tj hex strings (Identity-H 2-byte codes).
Writes projects\\planova-launch\\text-pages.json with one entry per page in page-tree order.
"""
import re
import zlib
import json

PDF = r"C:\Users\Alfred\Motion Design\projects\planova-launch\input\planova-deck.pdf"
OUT = r"C:\Users\Alfred\Motion Design\projects\planova-launch\text-pages.json"

data = open(PDF, "rb").read()

obj_pat = re.compile(rb"(\d+)\s+0\s+obj(.*?)endobj", re.S)
objs = {}
for m in obj_pat.finditer(data):
    objs[int(m.group(1))] = m.group(2)


def stream_of(body):
    sm = re.search(rb"stream\r?\n", body)
    if not sm:
        return None
    try:
        return zlib.decompress(body[sm.end():body.find(b"endstream", sm.end())])
    except Exception:
        return None


def parse_cmap(c):
    mapping = {}
    for m in re.finditer(rb"beginbfchar(.*?)endbfchar", c, re.S):
        for mm in re.finditer(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", m.group(1)):
            mapping[int(mm.group(1), 16)] = int(mm.group(2), 16)
    for m in re.finditer(rb"beginbfrange(.*?)endbfrange", c, re.S):
        for mm in re.finditer(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", m.group(1)):
            lo, hi, st = int(mm.group(1), 16), int(mm.group(2), 16), int(mm.group(3), 16)
            for off in range(hi - lo + 1):
                mapping[lo + off] = st + off
    return mapping


cmaps = {}
for n, body in objs.items():
    if b"/Type /Font" in body and b"/ToUnicode" in body:
        tm = re.search(rb"/ToUnicode\s+(\d+)\s+0\s+R", body)
        c = stream_of(objs.get(int(tm.group(1)), b""))
        if c:
            cmaps[n] = parse_cmap(c)

font_dicts = {}
for n, body in objs.items():
    pairs = re.findall(rb"/(F\d+)\s+(\d+)\s+0\s+R", body)
    if pairs and b"stream" not in body and b"/BaseFont" not in body:
        font_dicts[n] = {f.decode(): int(fo) for f, fo in pairs}

TOKEN = re.compile(
    rb"/(F\d+)\s+[\d.]+\s+Tf"          # font switch
    rb"|\(((?:[^()\\]|\\.)*)\)\s*Tj"    # literal string Tj
    rb"|<([0-9A-Fa-f]+)>\s*Tj"          # hex string Tj
    rb"|\[((?:[^\[\]\\]|\\.)*?)\]\s*TJ" # TJ array
)


def decode_tokens(c, fmap):
    cur = None
    out = []
    for m in TOKEN.finditer(c):
        if m.group(1):                       # font switch
            cur = fmap.get(m.group(1).decode())
            continue
        cmap = cmaps.get(cur, {})
        if m.group(2) is not None:           # literal
            cb = m.group(2)
            cb = cb.replace(b"\\(", b"(").replace(b"\\)", b")").replace(b"\\\\", b"\\")
        elif m.group(3) is not None:         # hex
            cb = bytes.fromhex(m.group(3).decode())
        else:                                 # TJ array
            inner = m.group(4)
            cb = b"".join(
                (mm.group(1) if mm.group(1) is not None else bytes.fromhex(mm.group(2).decode()))
                for mm in re.finditer(rb"\(((?:[^()\\]|\\.)*)\)|<([0-9A-Fa-f]+)>", inner)
            )
        if len(cb) % 2 == 1:
            cb = b"\x00" + cb
        txt = ""
        for i in range(0, len(cb), 2):
            v = cmap.get(int.from_bytes(cb[i:i + 2], "big"))
            if v:
                try:
                    txt += chr(v)
                except Exception:
                    pass
        out.append(txt)
    return "".join(out)


kids_m = re.search(rb"/Type\s*/Pages[^>]*?/Kids\s*\[(.*?)\]", data, re.S)
kid_nums = [int(x) for x in re.findall(rb"(\d+)\s+0\s+R", kids_m.group(1))] if kids_m else []
print(f"page tree kids: {len(kid_nums)}")

pages_text = {}
for pnum, kobj in enumerate(kid_nums, 1):
    body = objs.get(kobj, b"")
    parts = []

    def walk(objnum):
        xbody = objs.get(objnum, b"")
        frm = re.search(rb"/Font\s+(\d+)\s+0\s+R", xbody)
        fmap = font_dicts.get(int(frm.group(1)), {}) if frm else {}
        c = stream_of(xbody)
        if not c:
            return
        if b"Tj" in c or b"TJ" in c:
            parts.append(decode_tokens(c, fmap))
        for xo in re.findall(rb"/(\w+)\s+Do", c):
            src = body + (objs.get(int(re.search(rb'/Resources\s+(\d+)\s+0\s+R', body).group(1)), b'')
                          if re.search(rb'/Resources\s+(\d+)\s+0\s+R', body) else b'')
            xo_ref = re.search(rb"/" + xo + rb"\s+(\d+)\s+0\s+R", src)
            if xo_ref:
                walk(int(xo_ref.group(1)))

    cm = re.search(rb"/Contents\s+(\d+)\s+0\s+R", body)
    if cm:
        walk(int(cm.group(1)))
    pages_text[f"page_{pnum:02d}"] = " ".join(" ".join(parts).split())

json.dump(pages_text, open(OUT, "w", encoding="utf-8"), indent=1)
print("wrote", OUT)
for k, v in pages_text.items():
    print(f"{k}: {v[:170]}")
