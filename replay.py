"""Regenerate the patient table of PMC11044449 from np.random.seed(42) and compare every cell.

Paper: "Competitive adsorption of microRNA-532-3p by circular RNA SOD2 activates Thioredoxin
Interacting Protein/NLR family pyrin domain containing 3 pathway and promotes pyroptosis of
non-alcoholic fatty hepatocytes", Eur J Med Res 2024; 29: 250. https://doi.org/10.1186/s40001-024-01817-4

The published values are the 58 rows of Additional file 3 ("Table S2. Patient clinical
information"), transcribed in patient_clinical_information.csv. One NumPy legacy stream, seeded
once with 42, reproduces six columns when drawn in this order:

    words 1492-1567   Gender : shuffle of 36 x "Male" + 22 x "Female"
    words 2140-2214   ALT    : randint(25, 80, 58)
    words 2215-2285   AST    : randint(20, 70, 58)
    words 2286-2385   GGT    : randint(15, 85, 58)
    words 2842-3125   Age    : normal(47, 10, 58), printed as the integer part (floor)
                      BMI    : normal(26, 3, 58), rounded to 1 decimal

(A "word" is one 32-bit output of the Mersenne Twister; a uniform double uses two.) The stretches
between the blocks (words 0-1491, 1568-2139 and 2386-2841) are consumed by draws that are not in
the table; they are skipped here with `skip(k)`. See the README ("Not explained").

Run:  python replay.py      (NumPy only; exits non-zero unless every cell reproduces)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 58

rs = np.random.RandomState(42)          # np.random.seed(42)
pos = 0                                 # 32-bit words consumed so far


def skip(k):
    """Consume k single 32-bit words (stand-in for draws that are not in the table)."""
    global pos
    rs.randint(0, 2**32, size=k, dtype=np.uint32)
    pos += k


def skip_to(word):
    skip(word - pos)


skip_to(1492)
gender = np.array(["Male"] * 36 + ["Female"] * 22)
rs.shuffle(gender)
pos += 76                               # a shuffle of 58 items consumes 76 words here (see checks.py)
skip_to(2140)
alt = rs.randint(25, 80, N)             # words 2140-2214 (randint(25, 79, N) gives the same cells)
ast = rs.randint(20, 70, N)             # words 2215-2285
ggt = rs.randint(15, 85, N)             # words 2286-2385
pos += 75 + 71 + 100                    # the three integer blocks consume 246 words (checks.py)
skip_to(2842)
age_raw = rs.normal(47, 10, N)          # words 2842-3125 (the polar method draws pairs of doubles)
bmi_raw = rs.normal(26, 3, N)           # continues the same stream

# --- compare with the published table ---------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "patient_clinical_information.csv", encoding="utf-8")))
assert len(rows) == N

COLS = ["Age", "Gender", "BMI", "ALT (U/L)", "AST (U/L)", "GGT (U/L)"]
gen = {"Age": age_raw, "Gender": gender, "BMI": bmi_raw, "ALT (U/L)": alt, "AST (U/L)": ast, "GGT (U/L)": ggt}


def reproduces(col, pub, g):
    if col == "Gender":
        return pub == g
    if col == "Age":
        return float(pub) == float(np.floor(g))            # printed as the integer part
    if col == "BMI":
        return abs(float(pub) - round(float(g), 1)) < 1e-9  # printed to 1 decimal
    return float(pub) == float(g)                           # integers


out, tally = [], {c: 0 for c in COLS}
for i, r in enumerate(rows):
    rec = {"row": i + 1, "Patient ID": r["Patient ID"]}
    for c in COLS:
        g = gen[c][i]
        ok = reproduces(c, r[c], g)
        tally[c] += ok
        if c == "Gender":
            gs, ds = str(g), ""
        elif c in ("ALT (U/L)", "AST (U/L)", "GGT (U/L)"):
            gs, ds = str(int(g)), ("0" if float(r[c]) == float(g) else f"{float(r[c]) - float(g):.2e}")
        else:
            d = float(r[c]) - float(g)
            gs, ds = repr(float(g)), ("0" if d == 0 else f"{d:.2e}")
        rec[f"{c}_published"], rec[f"{c}_generated"], rec[f"{c}_diff"] = r[c], gs, ds
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for c in COLS:
    print(f"{c:<10} {tally[c]} of {N} cells reproduced")
ok = sum(tally.values())
n = N * len(COLS)
print(f"\n{ok} of {n} published cells reproduced exactly (6 columns x {N} patients).")
sys.exit(0 if ok == n else 1)
