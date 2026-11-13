"""Consistency checks on the patient table of PMC11044449 (Additional file 3, Table S2).

1. What the table says against what the Methods say (mean age, males and females).
2. How unlikely the Gender match is: every word offset 0-11,999 is tried.
3. Stream bookkeeping: the words each block uses, and the stretches between the blocks.
4. randint bounds: which upper bounds give the same cells.
5. Ranges and rounding of the columns.

Run:  python checks.py      (numpy only)
"""

import csv
from math import comb, log10
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "patient_clinical_information.csv", encoding="utf-8")))
age = np.array([float(r["Age"]) for r in rows])
bmi = np.array([float(r["BMI"]) for r in rows])
alt, ast, ggt = (np.array([int(r[c]) for r in rows]) for c in ("ALT (U/L)", "AST (U/L)", "GGT (U/L)"))
male = np.array([r["Gender"] == "Male" for r in rows])
gender = np.array([r["Gender"] for r in rows])

print("1. The table against the Methods")
print('   Methods: "The cohort comprised an average age of 47, with a gender distribution of 36 males and 22 females."')
print(f"   Table: n = {len(rows)}, mean age = {age.mean():.2f} (sd {age.std(ddof=1):.2f}), "
      f"{male.sum()} males, {(~male).sum()} females")
print("   The recipe's parameters are normal(47, 10) for age and a list of exactly 36 'Male' and 22 'Female'.")

print("\n2. Gender: a shuffle of 36 Male + 22 Female, tried at every word offset 0-11,999")
base = np.array(["Male"] * 36 + ["Female"] * 22)
rs = np.random.RandomState(42)
r2 = np.random.RandomState()
hits = []
for o in range(12000):
    r2.set_state(rs.get_state())
    a = base.copy()
    r2.shuffle(a)
    if (a == gender).all():
        hits.append(o)
    rs.randint(0, 2**32, dtype=np.uint32)      # advance one 32-bit word
print(f"   offsets where np.random.shuffle reproduces all 58 genders: {hits}")
print(f"   an arrangement of 36 + 22 has 1 chance in C(58,22) = 10^{log10(comb(58, 22)):.1f} per offset")

print("\n3. Stream bookkeeping (32-bit words after np.random.seed(42))")
W = np.random.RandomState(42).randint(0, 2**32, size=4000, dtype=np.uint32)


def bounded(start, low, high, n):
    """np.random.randint(low, high, n) on the legacy stream: masked 32-bit words with rejection."""
    rng = high - low - 1
    mask = 1
    while mask < rng:
        mask = (mask << 1) | 1
    out, i = [], start
    while len(out) < n:
        v = int(W[i]) & mask
        i += 1
        if v <= rng:
            out.append(low + v)
    return np.array(out), i


r3 = np.random.RandomState(42)
r3.randint(0, 2**32, size=1492, dtype=np.uint32)
a = base.copy()
r3.shuffle(a)
nxt = int(r3.randint(0, 2**32, dtype=np.uint32))
end_shuffle = int(np.where(W == nxt)[0][0])
blocks = [("Gender (shuffle)", 1492, end_shuffle)]
for name, start, low, high, col in (("ALT", 2140, 25, 80, alt), ("AST", 2215, 20, 70, ast), ("GGT", 2286, 15, 85, ggt)):
    vals, end = bounded(start, low, high, 58)
    assert (vals == col).all(), name
    blocks.append((f"{name} randint({low}, {high})", start, end))
blocks.append(("Age + BMI (normal, pairs of doubles)", 2842, 3126))
prev = 0
for name, s, e in blocks:
    print(f"   words {s:>4}-{e - 1:<4} {name:<38} ({e - s} words); {s - prev} words since the previous block")
    prev = e
print("   The ALT, AST and GGT blocks follow each other with no gap. Words 0-1491, 1568-2139 and")
print("   2386-2841 (1,492, 572 and 456 words) are consumed by draws that are not in this table.")
print("   A uniform double uses 2 words, so these gaps are 746, 286 and 228 doubles, if drawn as doubles.")

print("\n4. randint upper bounds that give the same cells")
for name, start, low, col in (("ALT", 2140, 25, alt), ("AST", 2215, 20, ast), ("GGT", 2286, 15, ggt)):
    same = [h for h in range(int(col.max()) + 1, int(col.max()) + 12) if (bounded(start, low, h, 58)[0] == col).all()]
    print(f"   {name}: lower bound {low}, observed max {col.max()}, upper bounds reproducing every cell: {same[0]}-{same[-1]}")

print("\n5. Ranges and rounding")
print(f"   Age: integers {age.min():.0f}-{age.max():.0f}, all whole numbers: {bool((age == np.round(age)).all())}")
print(f"   BMI: {bmi.min():.1f}-{bmi.max():.1f}, one decimal: {bool((np.abs(bmi * 10 - np.round(bmi * 10)) < 1e-9).all())}")
for n_, c in (("ALT", alt), ("AST", ast), ("GGT", ggt)):
    print(f"   {n_}: {c.min()}-{c.max()}, mean {c.mean():.1f}, sd {c.std(ddof=1):.1f}")
print("   The table has no diagnosis, fibrosis stage or steatosis column.")

