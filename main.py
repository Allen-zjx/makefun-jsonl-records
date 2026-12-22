#!/usr/bin/env python3
"""JSONL Records: Validate and Summarize — make.fun code bounty entry.

Reads /input/<id>.in (the only file in the input directory) and writes
/output/<id>.out. The grader may pass the two directories through
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR (grade-local process driver); a
container sets them to /input and /output, so env-var-then-fallback is
correct on both drivers.

Rules that shape this implementation:
- Lines are cut at LF alone (never str.splitlines(); U+2028/U+2029/U+0085,
  form feed and vertical tab are ordinary characters inside a line).
- "Parses as JSON" is strict RFC 8259: no NaN/Infinity (Python accepts them
  unless parse_constant says otherwise), no raw control characters inside
  strings, no leading zeros, only space and tab around tokens.
- A record must be an object whose keys are exactly id, kind, amount, tags
  (checked right after the object check, before bad_id).
- Checks run in order: bad_json, bad_record, bad_id, bad_kind, bad_amount,
  bad_tags, duplicate_id; an id counts as seen only once its line printed ok.
- Amounts are integers by value (7.0, 7e0, 0.7e1 and -0 are integers) in
  0..1_000_000 and print as plain digits; booleans are never numbers.
- ASCII means U+0000..U+007F only: ids are 1..32 ASCII letters/digits, tags
  are 1..16 ASCII characters; tag counts and lengths are read after escapes
  are decoded.
- The answer is compact JSON with fixed key order; strings use JSON's
  standard escapes only, and tags are deduplicated and sorted by byte value.
"""

import json
import os
import sys

KEYS = frozenset(("id", "kind", "amount", "tags"))
KINDS = ("add", "remove", "update")
AMOUNT_MAX = 1_000_000


def _no_constants(_name):
    """Reject NaN / Infinity / -Infinity, which strict RFC 8259 forbids."""
    raise ValueError("not a JSON constant")


def check_record(rec):
    """Validate a parsed JSON value; return the ok fields or an error code.

    Returns (fields, None) on success, where fields is
    (id, kind, amount, tags), or (None, code) on failure.
    """
    if not isinstance(rec, dict):
        return None, "bad_record"
    if set(rec) != KEYS:
        return None, "bad_record"

    rec_id = rec["id"]
    if not (isinstance(rec_id, str)
            and 1 <= len(rec_id) <= 32
            and rec_id.isascii()
            and rec_id.isalnum()):
        return None, "bad_id"

    kind = rec["kind"]
    if kind not in KINDS:  # tuple scan: == only, safe for unhashable values
        return None, "bad_kind"

    amount = rec["amount"]
    if isinstance(amount, bool):
        return None, "bad_amount"
    if isinstance(amount, int):
        if not 0 <= amount <= AMOUNT_MAX:
            return None, "bad_amount"
    elif isinstance(amount, float):
        if not (amount.is_integer() and 0 <= amount <= AMOUNT_MAX):
            return None, "bad_amount"
        amount = int(amount)
    else:
        return None, "bad_amount"

    tags = rec["tags"]
    if not isinstance(tags, list) or len(tags) > 8:  # count as written
        return None, "bad_tags"
    for tag in tags:
        if not (isinstance(tag, str) and 1 <= len(tag) <= 16 and tag.isascii()):
            return None, "bad_tags"

    return (rec_id, kind, amount, tags), None


def ok_line(line_no, rec_id, kind, amount, tags):
    tags_out = ",".join(json.dumps(t) for t in sorted(set(tags)))
    return ('{"line":%d,"id":%s,"kind":%s,"amount":%d,"tags":[%s],'
            '"status":"ok"}' % (line_no, json.dumps(rec_id), json.dumps(kind),
                                amount, tags_out))


def error_line(line_no, code):
    return '{"line":%d,"status":"error","code":"%s"}' % (line_no, code)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    names = sorted(os.listdir(in_dir))
    in_name = next((n for n in names if n.endswith(".in")), None)
    if in_name is None:
        in_name = names[0]
    stem = in_name[:-3] if in_name.endswith(".in") else \
        os.path.splitext(in_name)[0]

    with open(os.path.join(in_dir, in_name), "rb") as fh:
        data = fh.read().decode("utf-8")

    # LF-only line cutting: the empty text after the final LF is not a line.
    lines = data.split("\n")
    if lines and lines[-1] == "":
        lines.pop()

    seen = set()
    out_lines = []
    for line_no, line in enumerate(lines, 1):
        try:
            rec = json.loads(line, parse_constant=_no_constants)
        except ValueError:
            out_lines.append(error_line(line_no, "bad_json"))
            continue
        fields, code = check_record(rec)
        if code is not None:
            out_lines.append(error_line(line_no, code))
            continue
        rec_id, kind, amount, tags = fields
        if rec_id in seen:
            out_lines.append(error_line(line_no, "duplicate_id"))
            continue
        seen.add(rec_id)
        out_lines.append(ok_line(line_no, rec_id, kind, amount, tags))

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w",
              encoding="utf-8", newline="\n") as fh:
        if out_lines:
            fh.write("\n".join(out_lines))
            fh.write("\n")


if __name__ == "__main__":
    main()
