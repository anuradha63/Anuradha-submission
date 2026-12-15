#!/usr/bin/env python3
"""
prep_corpus.py -- build the Part A eval corpus from FLORES-200 devtest (plain text).

Standard library only. Run from the repo root:
    .venv/Scripts/python partA/prep_corpus.py

What it does:
  1. Downloads the plain-text FLORES-200 release tarball into downloads/ (gitignored),
     unless it is already there. Prints the tarball's SHA-256.
  2. Reads ONLY the five devtest members listed in LANGS straight from the tarball
     (no extractall; each member must be a regular file) and writes them byte-for-byte
     to partA/corpus/<short>.txt. No preprocessing of any kind.
  3. Prints the SHA-256 of each output file and checks it equals the tarball member's bytes.
  4. Verifies parallelism: every file has exactly 1012 lines and no empty lines, then prints
     3 example rows across all five languages.

Source: https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz  (CC BY-SA 4.0)
"""

import hashlib
import os
import sys
import tarfile
import urllib.request

URL = "https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz"
TARBALL = os.path.join("downloads", "flores200_dataset.tar.gz")
OUT_DIR = os.path.join("partA", "corpus")
SPLIT = "devtest"
EXPECTED_LINES = 1012
LANGS = {  # short name -> FLORES-200 code
    "eng": "eng_Latn",
    "hin": "hin_Deva",
    "kan": "kan_Knda",
    "tam": "tam_Taml",
    "tel": "tel_Telu",
}
EXAMPLE_ROWS = [0, 505, 1011]  # 0-based line indices


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def download():
    if os.path.exists(TARBALL):
        print(f"tarball already present: {TARBALL}")
        return
    os.makedirs(os.path.dirname(TARBALL), exist_ok=True)
    print(f"downloading {URL} -> {TARBALL}")
    req = urllib.request.Request(URL, headers={"User-Agent": "prep_corpus.py (python-urllib)"})
    tmp = TARBALL + ".part"
    with urllib.request.urlopen(req, timeout=60) as resp, open(tmp, "wb") as f:
        total = resp.headers.get("Content-Length")
        print(f"HTTP {resp.status}, Content-Length: {total}")
        done = 0
        while True:
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
    os.replace(tmp, TARBALL)
    print(f"downloaded {done} bytes")


def extract():
    os.makedirs(OUT_DIR, exist_ok=True)
    # member names in this tarball start with "./" (checked by listing it; see NOTEBOOK)
    wanted = {f"./flores200_dataset/{SPLIT}/{code}.{SPLIT}": short for short, code in LANGS.items()}
    found = {}
    with tarfile.open(TARBALL, "r:gz") as tar:
        for member in tar:
            if member.name in wanted:
                if not member.isfile():
                    sys.exit(f"ERROR: {member.name} is not a regular file in the tarball")
                data = tar.extractfile(member).read()
                found[wanted[member.name]] = (member.name, data)
    missing = [n for n, s in wanted.items() if s not in found]
    if missing:
        sys.exit(f"ERROR: not found in tarball: {missing}")

    print(f"\n{'file':<22}{'source member':<45}{'bytes':>9}  sha256")
    for short in LANGS:
        name, data = found[short]
        path = os.path.join(OUT_DIR, f"{short}.txt")
        with open(path, "wb") as f:
            f.write(data)
        with open(path, "rb") as f:
            written = f.read()
        assert sha256(written) == sha256(data), f"{path}: written bytes differ from tarball member"
        print(f"{path.replace(os.sep, '/'):<22}{name:<45}{len(data):>9}  {sha256(data)}")


def verify():
    print("\n## Parallelism check")
    rows = {}
    ok = True
    for short in LANGS:
        path = os.path.join(OUT_DIR, f"{short}.txt")
        with open(path, "rb") as f:
            raw = f.read()
        text = raw.decode("utf-8")  # raises if not valid UTF-8
        lines = text.split("\n")
        trailing_newline = lines[-1] == ""
        if trailing_newline:
            lines = lines[:-1]
        n_empty = sum(1 for l in lines if l.strip() == "")
        n_cr = raw.count(b"\r")
        has_bom = raw.startswith(b"\xef\xbb\xbf")  # kept outside the f-string: backslashes in f-string
        status = "OK" if len(lines) == EXPECTED_LINES and n_empty == 0 else "FAIL"  # expressions need Python 3.12+
        ok &= status == "OK"
        print(f"{short}: {len(lines)} lines, {n_empty} empty/blank, trailing newline: {trailing_newline}, "
              f"\\r bytes: {n_cr}, BOM: {has_bom} -> {status}")
        rows[short] = lines
    if not ok:
        sys.exit("ERROR: parallelism check failed")
    print(f"\nAll {len(LANGS)} files have exactly {EXPECTED_LINES} non-empty lines.")
    for i in EXAMPLE_ROWS:
        print(f"\n### row {i + 1} (line {i + 1} of each file)")
        for short in LANGS:
            print(f"  {short}: {rows[short][i]}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    download()
    with open(TARBALL, "rb") as f:
        print(f"tarball sha256: {sha256(f.read())}  ({os.path.getsize(TARBALL)} bytes)")
    extract()
    verify()


if __name__ == "__main__":
    main()
