#!/usr/bin/env python3
"""Compares <nds/text> with the Tallgrass extraction tools (tools/nds/text4.py, text5.py
and charset4.py), message by message, over every file of a ROM's message NARC:

    python3 tools/compare_text.py --tools TALLGRASS/tools --esk build/text_dump \\
        --gen 4 ROM.nds msgdata/pl_msg.narc

build/text_dump is tools/text_dump.esk built with eskiuc. Both sides write the control
codes. In Gen 4, text_dump reads the characters through charset4.py's table, given to it
as a file; the codes that table names in braces have no single character, so text_dump
writes them as \\xHHHH and so does the reference here. Nothing is committed from the ROM:
files go to a temporary directory.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

# where text4.py is asked to put each game code, to tell them from the rest of the text
PLANE = 0xF0000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tools", required=True)
    ap.add_argument("--esk", required=True)
    ap.add_argument("--gen", choices=("4", "5"), default="4")
    ap.add_argument("rom")
    ap.add_argument("narc")
    a = ap.parse_args()
    sys.path.insert(0, a.tools)
    from nds import charset4, text4, text5
    from nds.fs import NdsFs, narc_files

    single = {c: s for c, s in charset4.CHARS.items() if len(s) == 1}
    breaks = {charset4.NEWLINE: "\\n", charset4.PAGE: "\\r", charset4.SCROLL: "\\f"}

    def command(m):
        kind = int(m[1], 16)
        args = [int(v, 16) for v in m[2].split(",") if v]
        if a.gen == "4":
            return charset4._command(kind, args)
        return "{" + ":".join(["orden", m[1], *map(str, args)]) + "}"

    def code(m):
        c = ord(m[0]) - PLANE
        return breaks.get(c) or single.get(c) or f"\\x{c:04X}"

    def reference(blob):
        if a.gen == "4":
            texts = text4.messages(blob, {c: chr(PLANE + c) for c in range(0x10000)}, codes=True)
        else:
            texts = [t.replace("\n", "\\n") for t in text5.strings(blob, codes=True)]
        out = []
        for t in texts:
            t = re.sub(r"\[VAR ([0-9A-F]{4})\(([0-9A-F,]*)\)\]", command, t)
            out.append(re.sub("[\U000F0000-\U000FFFFF]", code, t) if a.gen == "4" else t)
        return out

    tmp = tempfile.mkdtemp()
    try:
        table = os.path.join(tmp, "chars.txt")
        with open(table, "w", encoding="utf-8") as f:
            f.writelines(f"{c:04X}={s}\n" for c, s in single.items())
        files = narc_files(NdsFs(a.rom).read(a.narc))
        paths = []
        for i, blob in enumerate(files):
            paths.append(os.path.join(tmp, f"{i}.bin"))
            with open(paths[-1], "wb") as f:
                f.write(blob)
        r = subprocess.run([a.esk, "-c", "-m", table, *paths], capture_output=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    mine = []
    for line in r.stdout.decode("utf-8").split("\n"):
        if line.startswith("== "):
            mine.append([])
        elif line:
            mine[-1].append(line.partition(" ")[2])
    msgs = codes = bad = 0
    for i, blob in enumerate(files):
        want = reference(blob)
        # the glyphs Gen 5's font keeps at two code points of their own
        got = [t.replace("\u2486", "PK").replace("\u2487", "MN") for t in mine[i]] if a.gen == "5" else mine[i]
        msgs += len(want)
        codes += sum("{" in t for t in want)
        diff = [(w, g) for w, g in zip(want, got) if w != g]
        bad += len(diff) + abs(len(want) - len(got))
        if diff or len(want) != len(got):
            print(f"{a.narc}/{i}: {len(diff)} messages differ, {len(got)} vs {len(want)}")
            for w, g in diff[:3]:
                print(f"   ref  {w!r}\n   mine {g!r}")
    print(f"{len(files)} files, {msgs} messages ({codes} with control codes): {bad} differ")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
