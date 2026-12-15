"""Append usage rows from a remote copy of usage.jsonl (ub, Colab, cluster) that are not already in the live log or
the archives. Usage: .venv/bin/python -m analysis.merge_usage <remote usage.jsonl>"""
import sys

from trustsim.llm import USAGE_LOG, _usage_lines


def main(path):
    have = {line.strip() for line in _usage_lines()}
    new = [line.strip() for line in open(path) if line.strip() and line.strip() not in have]
    with open(USAGE_LOG, "a") as f:
        f.write("".join(line + "\n" for line in new))
    print("usage rows added", len(new))


if __name__ == "__main__":
    main(sys.argv[1])
