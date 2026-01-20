#!/usr/bin/env python3
import argparse
import os
import sys


def read_lines(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return f.read().splitlines()


def write_lines(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        if lines:
            f.write("\n".join(lines) + "\n")
        else:
            f.write("")


def normalize_line(line):
    return line.strip()


def has_pattern(lines, pattern):
    normalized = [normalize_line(l) for l in lines]
    return pattern in normalized


def enable_pattern(lines, pattern):
    if has_pattern(lines, pattern):
        return lines
    return lines + [pattern]


def disable_pattern(lines, pattern):
    new_lines = []
    for line in lines:
        if normalize_line(line) == pattern:
            continue
        new_lines.append(line)
    return new_lines


def main():
    parser = argparse.ArgumentParser(description="Manage local-only git exclude entry.")
    parser.add_argument("--mode", required=True, choices=["enable", "disable", "status"])
    parser.add_argument("--pattern", default=".local_tools/")
    args = parser.parse_args()

    pattern = args.pattern
    if pattern != ".local_tools/":
        print("ERROR: v1 policy only allows pattern .local_tools/", file=sys.stderr)
        sys.exit(2)

    git_dir = os.path.join(os.getcwd(), ".git")
    exclude_path = os.path.join(git_dir, "info", "exclude")

    lines = read_lines(exclude_path)
    present = has_pattern(lines, pattern)

    if args.mode == "status":
        status = "enabled" if present else "disabled"
        print(f"pattern={pattern}")
        print(f"status={status}")
        return

    if args.mode == "enable":
        updated = enable_pattern(lines, pattern)
        write_lines(exclude_path, updated)
        print("result=enabled")
        return

    if args.mode == "disable":
        updated = disable_pattern(lines, pattern)
        write_lines(exclude_path, updated)
        print("result=disabled")
        return


if __name__ == "__main__":
    main()
