"""sexoz - percent case for URLs, in Python"""
import sys

def run(args: list[str]) -> int:
    print("sexoz: percent-case ok", len(args))
    return 0

if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
