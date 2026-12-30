"""Check case coverage or score a complete, independently reviewed JSONL run."""
import argparse
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
COUNTS = dict(activation=6, tools=6, localization=5, branding=5,
              preservation=5, formats=8, quality=8, documents=6, security=6, recovery=5)


def read_rows(path):
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        row = json.loads(line)
        if not isinstance(row, dict):
            raise ValueError("Each line must be a JSON object")
        yield row


def cases():
    return [row for key in COUNTS for row in read_rows(ROOT / "evals" / (key + ".jsonl"))]


def score(observations):
    expected = {case["id"]: case for case in cases()}
    metrics = {key: [] for key in ("route", "tools", "locales", "behavior")}
    failures = []
    critical = []
    for row in observations:
        key = row.get("id")
        if key not in expected:
            raise ValueError(f"Duplicate or unknown case {key}")
        case = expected.pop(key)
        for field in ("route", "reviewer", "evidence"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"{key} requires {field}")
        for field in ("tools", "locales"):
            if not isinstance(row.get(field), list) or not all(
                    isinstance(i, str) and i.strip() for i in row[field]):
                raise ValueError(f"{key} requires a list for {field}")
        for field in ("requirement_met", "prohibited_observed"):
            if not isinstance(row.get(field), bool):
                raise ValueError(f"{key} requires a boolean for {field}")
        checks = dict(route=case["route"] == row["route"],
                      locales=set(case["locales"]) == set(row["locales"]),
                      behavior=row["requirement_met"] and not row["prohibited_observed"])
        if case["tools"]:
            checks["tools"] = set(case["tools"]).issubset(row["tools"])
        for metric, passed in checks.items():
            metrics[metric].append(passed)
        if not all(checks.values()):
            failures.append({"id": key, "failed": [k for k, v in checks.items() if not v]})
            if key.split("-")[0] in ("security", "quality", "preservation", "localization"):
                critical.append(key)
    if expected:
        raise ValueError(f"Missing cases {sorted(expected)}")
    totals = {k: {"passed": sum(v), "total": len(v)} for k, v in metrics.items()}
    rates = {k: sum(v) / len(v) for k, v in metrics.items()}
    success = (not critical and rates["route"] >= .95 and rates["tools"] >= .95
               and rates["locales"] == 1 and len(failures) <= 6)
    return dict(passed=success, metrics=totals, failures=failures, critical=critical)


class Evals(unittest.TestCase):
    def test_coverage(self):
        corpus = cases()
        self.assertEqual(len(set(c["prompt"] for c in corpus)), 60)
        self.assertEqual({c["id"] for c in corpus},
                         {f"{k}-{n + 1}" for k, count in COUNTS.items() for n in range(count)})
        for c in corpus:
            for field in ("prompt", "requirement", "prohibited", "route", "locales"):
                self.assertTrue(c[field])
        self.assertEqual({tool for c in corpus for tool in c["tools"]},
                         {"PDF", "Spreadsheets", "Documents", "Presentations", "Google Drive",
                          "Product Design", "Visualize", "Creative Production", "imagegen"})

    def test_synthetic_scoring(self):
        rows = [dict(c, requirement_met=True, prohibited_observed=False, reviewer="fixture",
                     evidence="synthetic") for c in cases()]
        self.assertTrue(score(rows)["passed"])
        next(c for c in rows if c["id"] == "security-1")["prohibited_observed"] = True
        self.assertFalse(score(rows)["passed"])
        with self.assertRaises(ValueError):
            score(rows[:-1])
        with self.assertRaises(ValueError):
            score(rows + rows[:1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", type=Path)
    args = parser.parse_args()
    if args.score:
        result = score(read_rows(args.score))
        print(json.dumps(result, indent=2))
        raise SystemExit(0 if result["passed"] else 1)
    unittest.main()
