"""sexoz - percent case for URLs, in Python"""
import re
import sys
from urllib.parse import urlsplit

NAME = "sexoz"
NOUN = "URL"


def split_units(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


def _parts(unit):
    try:
        return urlsplit(unit)
    except ValueError:
        return None


def check_no_scheme(unit, n, units):
    parts = _parts(unit)
    if not parts or not parts.scheme or not parts.netloc:
        return "%r has no scheme and host" % unit
    return None


_PCT = re.compile(r"%[0-9A-Fa-f]{2}")


def check_percent_case(unit, n, units):
    low = [m for m in _PCT.findall(unit) if m != m.upper()]
    if low:
        return "lowercase percent escapes: " + " ".join(low)
    return None


def fix_percent_case(unit):
    return _PCT.sub(lambda m: m.group(0).upper(), unit)


_DEFAULT_PORTS = {"http": "80", "https": "443"}


def check_default_port(unit, n, units):
    parts = _parts(unit)
    if parts and parts.netloc.endswith(":" + _DEFAULT_PORTS.get(parts.scheme.lower(), "-")):
        return "port %s is the default for %s and can be dropped" % (parts.netloc.rsplit(":", 1)[1], parts.scheme)
    return None


def fix_default_port(unit):
    parts = _parts(unit)
    if parts and check_default_port(unit, 0, [unit]):
        return parts._replace(netloc=parts.netloc.rsplit(":", 1)[0]).geturl()
    return unit


RULES = [
    ("unparsed_url", check_no_scheme),
    ("percent_case", check_percent_case),
    ("default_port", check_default_port),
]


def read_source(path):
    if path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def run(args: list[str]) -> int:
    paths = []
    for arg in args:
        if arg.startswith("-") and arg != "-":
            print("%s: unknown option %s" % (NAME, arg), file=sys.stderr)
            return 2
        paths.append(arg)
    if len(paths) != 1:
        print("usage: sexoz [options] <file | ->", file=sys.stderr)
        return 2
    try:
        text = read_source(paths[0])
    except OSError as exc:
        print("%s: cannot read %s: %s" % (NAME, paths[0], exc.strerror or exc), file=sys.stderr)
        return 2
    units = split_units(text)
    found = 0
    for n, unit in enumerate(units):
        for rule_id, check in RULES:
            message = check(unit, n, units)
            if message:
                found += 1
                print("%s [note] %s #%d: %s" % (NAME, NOUN, n + 1, message))
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
