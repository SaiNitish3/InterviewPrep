import collections
import glob
import sys

import yaml

REQUIRED = {"id", "level", "question", "answer"}
LEVELS = {"beginner", "intermediate", "advanced"}


def main():
    files = sorted(glob.glob("questions/*/*.yaml"))
    if not files:
        sys.exit("No question files found under questions/<role>/")

    all_ids = collections.Counter()
    summary = collections.defaultdict(collections.Counter)
    errors = []

    for path in files:
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        topic = data.get("topic", "?")
        for q in data["questions"]:
            missing = REQUIRED - q.keys()
            if missing:
                errors.append(f"{path}: {q.get('id')} missing {sorted(missing)}")
            if q.get("level") not in LEVELS:
                errors.append(f"{path}: {q.get('id')} bad level {q.get('level')!r}")
            all_ids[q.get("id")] += 1
            summary[topic][q.get("level")] += 1

    errors += [f"duplicate id: {i}" for i, c in all_ids.items() if c > 1]

    for topic, levels in summary.items():
        print(f"{topic}: {sum(levels.values())} questions {dict(levels)}")
    print(f"TOTAL: {sum(all_ids.values())} questions in {len(files)} files")

    if errors:
        print("\nERRORS:")
        print("\n".join(errors))
        sys.exit(1)
    print("All good")


if __name__ == "__main__":
    main()
