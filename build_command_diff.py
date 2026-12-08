"""Compare two C/C++ compilation databases."""

import argparse
from collections import defaultdict
import json
import posixpath
from pathlib import Path


def normalize(path, directory=""):
    path = path.replace("\\", "/")
    directory = directory.replace("\\", "/")
    if not path.startswith("/") and not (len(path) > 1 and path[1] == ":"):
        path = posixpath.join(directory, path)
    return posixpath.normpath(path)


def read_database(path, root):
    with path.open(encoding="utf-8-sig") as source:
        entries = json.load(source)
    if not isinstance(entries, list):
        raise ValueError(f"{path}: expected a JSON array")
    records = defaultdict(set)
    for index, entry in enumerate(entries, 1):
        if not isinstance(entry, dict) or any(
            not isinstance(entry.get(key), str) or not entry[key]
            for key in ("file", "directory")
        ):
            raise ValueError(f"{path}: invalid file or directory in entry {index}")
        args = entry.get("arguments")
        if args is not None:
            if not isinstance(args, list) or not args or not all(isinstance(arg, str) for arg in args):
                raise ValueError(f"{path}: invalid arguments in entry {index}")
            invocation = ("arguments", tuple(args))
        elif isinstance(entry.get("command"), str) and entry["command"]:
            invocation = ("command", entry["command"])
        else:
            raise ValueError(f"{path}: missing invocation in entry {index}")
        directory = normalize(entry["directory"])
        file = normalize(entry["file"], directory)
        if root:
            prefix = root.rstrip("/") + "/"
            if file.startswith(prefix):
                file = file[len(prefix):]
            if directory == root:
                directory = "."
            elif directory.startswith(prefix):
                directory = directory[len(prefix):]
        records[file].add((directory, *invocation))
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--before-root", type=normalize)
    parser.add_argument("--after-root", type=normalize)
    args = parser.parse_args()

    try:
        before = read_database(args.before, args.before_root)
        after = read_database(args.after, args.after_root)
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))

    count = 0
    for file in sorted(before.keys() | after.keys()):
        previous = before.get(file, set())
        current = after.get(file, set())
        if previous == current:
            continue
        count += 1
        status = "changed" if previous and current else ("added" if current else "removed")
        print(json.dumps({
            "file": file,
            "status": status,
            "removed_invocations": sorted(previous - current),
            "added_invocations": sorted(current - previous),
        }))
    return int(bool(count))


if __name__ == "__main__":
    raise SystemExit(main())
