"""Command line entry point: python -m ai_meta ..."""
import argparse
import json
import sys

from . import scan_image_metadata


def _text(value):
    """'-' reads stdin, '@path' reads a file, anything else is used as given."""
    if value is None:
        return None
    if value == "-":
        return sys.stdin.read()
    if value.startswith("@"):
        with open(value[1:], encoding="utf-8", newline="") as fh:
            return fh.read()
    return value


def _json(value):
    return json.loads(value)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ai-meta", description='AI-generated image metadata scanner (C2PA, PNG text, IPTC)')
    parser.add_argument('file', help='path to a PNG or JPEG')
    args = parser.parse_args(argv)
    with open(args.file, "rb") as fh:
        file_data = fh.read()
    result = scan_image_metadata(file_data)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
