#!/usr/bin/env python3
"""Append top-level keys to a JSON file without reformatting the rest.

    python3 tools/json_append_keys.py FILE NEW_KEYS.json [--replace]

NEW_KEYS.json holds an object; each key is added at the end of FILE's
top-level object, indented two spaces. A key FILE already has is an
error unless --replace, which rewrites only that key's value (found by
re-parsing, so the rest of the file keeps its layout only when the key
is new). The result must parse, or nothing is written.
"""
import json
import sys


def main() -> int:
    path, keys_path = sys.argv[1], sys.argv[2]
    replace = "--replace" in sys.argv
    text = open(path, encoding="utf-8").read()
    data = json.loads(text)
    new = json.load(open(keys_path, encoding="utf-8"))
    # Match the file's own escaping: an all-ASCII file keeps \uXXXX.
    ascii_only = all(ord(ch) < 128 for ch in text)
    clash = [k for k in new if k in data]
    if clash and not replace:
        print(f"already has {clash}; pass --replace to rewrite them", file=sys.stderr)
        return 1
    if clash:
        data.update(new)
        out = json.dumps(data, indent=2, ensure_ascii=ascii_only) + "\n"
    else:
        body = text.rstrip()
        assert body.endswith("}"), "top level must be an object"
        body = body[:-1].rstrip()
        parts = []
        for k, v in new.items():
            val = json.dumps(v, indent=2, ensure_ascii=ascii_only).replace("\n", "\n  ")
            parts.append(f"  {json.dumps(k)}: {val}")
        out = body + ",\n" + ",\n".join(parts) + "\n}\n"
    json.loads(out)
    open(path, "w", encoding="utf-8").write(out)
    print(f"{path}: +{', '.join(new)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
