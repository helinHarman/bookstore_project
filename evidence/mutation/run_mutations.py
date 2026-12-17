"""Controlled mutation experiment for the Online Bookstore project.

Run from the bookstore_project directory (Python 3.12):

    python evidence/mutation/run_mutations.py

Each mutant is a single textual change on one line. The script applies one
mutant, runs the starter suite and the expanded suite, restores the original
file (also if the run is interrupted) and writes the results to
evidence/mutation/mutation_log.md and mutation_results.csv.
Bytecode caching is disabled so a restored file is never shadowed by a stale
.pyc of a mutant.
"""
import csv
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent

# (id, file, line, original, mutated, operator)
MUTANTS = [
    ("M01", "pricing.py", 4, "subtotal >= 10000", "subtotal > 10000", "Relational"),
    ("M02", "pricing.py", 14, "subtotal < 0", "subtotal <= 0", "Relational"),
    ("M03", "pricing.py", 7, "return 10", "return 15", "Constant"),
    ("M04", "pricing.py", 5, "return 15", "return 10", "Constant"),
    ("M05", "pricing.py", 22, "return 1000", "return 1500", "Constant"),
    ("M06", "orders.py", 16, "quantity * unit_price", "quantity + unit_price", "Arithmetic"),
    ("M07", "orders.py", 14, "quantity > self.stock[sku]", "quantity >= self.stock[sku]", "Relational"),
    ("M08", "orders.py", 30, "!= 'PLACED'", "== 'PLACED'", "Relational"),
    ("M09", "pricing.py", 26, "// 100", "/ 100", "Arithmetic"),
    ("M10", "pricing.py", 4, "premium and subtotal", "premium or subtotal", "Boolean"),
]

SUITES = {
    "starter": ["tests/test_starter.py"],
    "expanded": ["tests"],
}


def run_suite(paths):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    cmd = [sys.executable, "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", *paths]
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                           env=env, timeout=60)
    except subprocess.TimeoutExpired:
        return "timeout", []
    failed = sorted(set(re.findall(r"FAILED \S+::([\w\[\]\-\.]+)", r.stdout)))
    if r.returncode == 0:
        return "passed", failed
    if r.returncode == 1:
        return "failed", failed
    return "error", failed          # collection/import error -> invalid mutant


def main():
    baseline = {name: run_suite(p)[0] for name, p in SUITES.items()}
    if any(v != "passed" for v in baseline.values()):
        sys.exit(f"Baseline is not green: {baseline}. Fix it before mutating.")

    rows = []
    for mid, fname, line, orig, mut, op in MUTANTS:
        path = ROOT / "bookstore" / fname
        source = path.read_text(encoding="utf-8")
        lines = source.split("\n")
        if orig not in lines[line - 1]:
            sys.exit(f"{mid}: '{orig}' not found on {fname}:{line}")
        lines[line - 1] = lines[line - 1].replace(orig, mut, 1)
        try:
            path.write_text("\n".join(lines), encoding="utf-8")
            result = {name: run_suite(p) for name, p in SUITES.items()}
        finally:
            path.write_text(source, encoding="utf-8")   # restore baseline

        row = {"id": mid, "location": f"bookstore/{fname}:{line}",
               "original": orig, "mutant": mut, "operator": op}
        for name, (status, failed) in result.items():
            if status == "failed":
                cls = "killed"
            elif status == "passed":
                cls = "survived"
            else:
                cls = {"timeout": "timeout", "error": "invalid"}[status]
            row[f"{name}_class"] = cls
            row[f"{name}_killing_tests"] = ", ".join(failed) or "-"
        rows.append(row)
        print(mid, row["starter_class"], row["expanded_class"])

    with open(OUT / "mutation_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    def score(key):
        k = sum(r[key] == "killed" for r in rows)
        s = sum(r[key] == "survived" for r in rows)
        return k, s, (100 * k / (k + s) if k + s else 0.0)

    with open(OUT / "mutation_log.md", "w", encoding="utf-8") as f:
        f.write("# Mutation log\n\n")
        f.write(f"Python {sys.version.split()[0]}; baseline green for both suites.\n\n")
        f.write("| ID | Location | Original | Mutant | Operator | Starter | Expanded | Killing tests (expanded) |\n")
        f.write("|---|---|---|---|---|---|---|---|\n")
        for r in rows:
            f.write(f"| {r['id']} | {r['location']} | `{r['original']}` | `{r['mutant']}` | "
                    f"{r['operator']} | {r['starter_class']} | {r['expanded_class']} | "
                    f"{r['expanded_killing_tests']} |\n")
        for key, label in (("starter_class", "Starter"), ("expanded_class", "Expanded")):
            k, s, pct = score(key)
            f.write(f"\n{label}: killed={k}, survived={s}, "
                    f"mutation score = {k}/({k}+{s}) x 100 = {pct:.1f}%")
        f.write("\n\nEquivalent / invalid / timeout mutants are excluded from the score; "
                "counts are listed in the table above.\n")


if __name__ == "__main__":
    main()
