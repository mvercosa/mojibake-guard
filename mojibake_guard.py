"""Check for common encoding damage before sending Unicode text."""
import argparse
from pathlib import Path
import re
import sys


_UTF8_LEADS_AS_WINDOWS_1252 = re.compile(r"[\u00c2-\u00f4]")


def _mojibake_start(text: str) -> int | None:
    for match in _UTF8_LEADS_AS_WINDOWS_1252.finditer(text):
        start = match.start()
        lead = ord(match[0])
        if lead < 0xE0:
            width = 2
        elif lead < 0xF0:
            width = 3
        else:
            width = 4

        candidate = text[start : start + width]
        if len(candidate) < width:
            continue
        try:
            candidate.encode("cp1252").decode("utf-8")
        except UnicodeError:
            continue
        return start
    return None


def _check_text(text: str) -> None:
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError(f"Cannot encode as UTF-8 at character {error.start}.") from None

    replacement = text.find("\ufffd")
    if replacement != -1:
        raise ValueError(f"Unicode replacement character at character {replacement}.")

    start = _mojibake_start(text)
    if start is not None:
        raise ValueError(f"Possible Windows-1252 mojibake at character {start}.")


def ensure_clean(value: object) -> None:
    """Raise ValueError for suspicious strings in text or a JSON-like value."""
    if isinstance(value, str):
        _check_text(value)
    elif isinstance(value, dict):
        for key, item in value.items():
            ensure_clean(key)
            ensure_clean(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            ensure_clean(item)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check UTF-8 text for common encoding damage.")
    parser.add_argument("file", nargs="?", default="-", help="text file or - for standard input")
    args = parser.parse_args(argv)

    try:
        data = sys.stdin.buffer.read() if args.file == "-" else Path(args.file).read_bytes()
        text = data.decode("utf-8")
    except UnicodeDecodeError as error:
        print(f"Invalid UTF-8 at byte {error.start}.", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Could not read input ({error.strerror}).", file=sys.stderr)
        return 2

    try:
        ensure_clean(text)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
