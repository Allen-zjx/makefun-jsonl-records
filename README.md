# JSONL Records: Validate and Summarize

A newline-delimited JSON validator and summarizer for make.fun's
[“JSONL Records: Validate and Summarize” bounty](https://make.fun/bounty/u-anhtan7d123-jsonl-records-validate-and-summarize-5c0b0bda).

`main.py` (Python 3.13, standard library only) reads one record per line from
`/input/<id>.in` — the only file in the input directory, with the directory
taken from `MAKEFUN_INPUT_DIR` where set — and writes one answer line per
input line to `/output/<id>.out` (`MAKEFUN_OUTPUT_DIR` where set).

## What it does

A valid record is a strict RFC 8259 JSON object whose keys are exactly `id`,
`kind`, `amount` and `tags`, in any order, where:

- `id` — 1 to 32 ASCII letters and digits (compared exactly, case-sensitive);
- `kind` — one of `"add"`, `"remove"`, `"update"`;
- `amount` — an integer from 0 to 1,000,000, read by value (`7.0`, `7e0`,
  `0.7e1` and `-0` are integers; `true` is not), printed as plain digits;
- `tags` — at most 8 ASCII strings of 1 to 16 characters each (counting the
  array as written, repeats included).

For a line that passes every check the answer is
`{"line":N,"id":ID,"kind":KIND,"amount":AMOUNT,"tags":TAGS,"status":"ok"}`
with TAGS deduplicated and sorted by byte value; otherwise
`{"line":N,"status":"error","code":CODE}` naming the first failed check in the
order `bad_json`, `bad_record`, `bad_id`, `bad_kind`, `bad_amount`,
`bad_tags`, `duplicate_id`. An id counts as seen only once its line printed
`ok`. Lines are cut at LF alone; JSON is strict (no `NaN`/`Infinity`, no raw
control characters in strings, only spaces and tabs around tokens); the answer
uses JSON's standard escapes and compact form.

## Run

    python3 -P -s main.py

with `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` pointing at the input and
output directories (falling back to `/input` and `/output`).

## Test locally

Against every public example, byte for byte:

    K=kit/u-anhtan7d123-jsonl-records-validate-and-summarize-5c0b0bda-kit
    mkdir -p /tmp/jnlin /tmp/jnlout
    for f in "$K"/examples/input/*.in; do
      name=$(basename "$f" .in)
      rm -f /tmp/jnlin/* /tmp/jnlout/*
      cp "$f" "/tmp/jnlin/$name.in"
      MAKEFUN_INPUT_DIR=/tmp/jnlin MAKEFUN_OUTPUT_DIR=/tmp/jnlout \
        python3.13 -P -s main.py
      diff "$K/examples/reference/$name.out" "/tmp/jnlout/$name.out" \
        && echo "$name PASS" || echo "$name FAIL"
    done

With the kit unpacked beside this repository, the official local grader is:

    node "$K"/cli/makefun.mjs grade-local --kit "$K" --bot . --driver process

## License

MIT — see [LICENSE](LICENSE).
