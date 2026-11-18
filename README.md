# Reproducing data in "Competitive adsorption of microRNA-532-3p by circular RNA SOD2 activates Thioredoxin Interacting Protein/NLR family pyrin domain containing 3 pathway and promotes pyroptosis of non-alcoholic fatty hepatocytes" with a random number generator

**Summary**
- All **348 cells** of the paper's patient table (Additional file 3, "Table S2. Patient clinical information"; 58 patients x 6 columns: age, gender, BMI, ALT, AST, GGT) are reproduced by one NumPy legacy stream, `np.random.seed(42)`.
- The recipe is a shuffled list of 36 males and 22 females, three `randint` columns for the liver enzymes, and two `normal` columns, age (mean 47, SD 10) and BMI (mean 26, SD 3).
- The Methods present the table as clinical data from "58 adult patients diagnosed with NAFLD" with written informed consent. The paper does not say the values were simulated.
- The Methods' "average age of 47" and "36 males and 22 females" equal the recipe's parameters (the table's mean age is 46.81).

## Paper

Chen F., Xing Y., Chen Z., Chen X., Li J., Gong S., Luo F., Cai Q. "Competitive adsorption of microRNA-532-3p by circular RNA SOD2 activates Thioredoxin Interacting Protein/NLR family pyrin domain containing 3 pathway and promotes pyroptosis of non-alcoholic fatty hepatocytes."
*European Journal of Medical Research* 2024; 29: 250.
[doi:10.1186/s40001-024-01817-4](https://doi.org/10.1186/s40001-024-01817-4) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC11044449).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The values are the single sheet of the supplementary workbook `40001_2024_1817_MOESM3_ESM.xlsx`
(Additional file 3), transcribed in `patient_clinical_information.csv`. It lists Patient_01 to
Patient_58 with Age, Gender, BMI, ALT (U/L), AST (U/L) and GGT (U/L). The paper cites it in the
Methods (Clinical sample acquisition):

> "Patient clinical information is shown in (Additional file 3: Table S2)."

The same section describes the patients: "From 2014 to 2017, liver biopsy specimens were procured
from 58 adult patients diagnosed with NAFLD presenting with simple steatosis, non-severe fibrosis,
or NASH-related cirrhosis at Third People's Hospital of Shenzhen." It continues "The cohort
comprised an average age of 47, with a gender distribution of 36 males and 22 females", and "written
informed consent from all subjects" is stated there and under Ethics approval. The Data availability
statement says "Data is available from the corresponding author on request." Nothing in the article
describes the table as simulated, illustrative or randomly generated.

## Finding

The table is reproduced, all **348 of 348 cells**, by one program that seeds NumPy once and draws
in this order (`replay.py` has the exact stream positions):

```python
import numpy as np

np.random.seed(42)
# Draws that are not in the table (stand-ins: 1,492 single 32-bit words before the gender shuffle)
np.random.randint(0, 2**32, size=1492, dtype=np.uint32)
gender = np.array(["Male"] * 36 + ["Female"] * 22);  np.random.shuffle(gender)   # Gender
# Draws between the gender shuffle and ALT (572 words)
np.random.randint(0, 2**32, size=572, dtype=np.uint32)
alt = np.random.randint(25, 80, 58)                  # ALT (U/L)
ast = np.random.randint(20, 70, 58)                  # AST (U/L)
ggt = np.random.randint(15, 85, 58)                  # GGT (U/L)
# Draws between GGT and age (456 words)
np.random.randint(0, 2**32, size=456, dtype=np.uint32)
age = np.random.normal(47, 10, 58).astype(int)       # Age, integer part
bmi = np.random.normal(26, 3, 58).round(1)           # BMI, one decimal

for i in range(58):
    print(f"Patient_{i + 1:02d}", age[i], gender[i], bmi[i], alt[i], ast[i], ggt[i])
```

- **Gender: 58 of 58.** A shuffle of exactly 36 "Male" and 22 "Female". The counts are the ones
  the Methods report. Of the 12,000 stream offsets tried, only one reproduces all 58 genders.
- **ALT, AST, GGT: 58 of 58 each.** Uniform integers with lower bounds 25, 20 and 15 and upper
  bounds (exclusive) 80, 70 and 85. The three blocks are contiguous in the stream, with no draws
  between them. ALT's upper bound could also be 79; the cells are identical.
- **Age: 58 of 58.** `normal(47, 10)`, printed as its integer part (the generated value minus
  the printed one is between 0 and 0.999).
- **BMI: 58 of 58.** `normal(26, 3)` rounded to one decimal (largest difference 0.049). Age and
  BMI are consecutive blocks of one normal stream.
- The columns are independent draws; no column is derived from another.

Run `python replay.py` (NumPy only). It regenerates every cell, writes `compare.csv` and exits
non-zero on any mismatch. Its last line is:

    348 of 348 published cells reproduced exactly (6 columns x 58 patients).

### Published vs generated values

Generated values are shown rounded as printed (age as the integer part, BMI to 1 decimal); the
exact generated values and differences for all 58 patients are in `compare.csv`.

<table>
<tr><th rowspan="2">Patient ID</th><th colspan="2">Age</th><th colspan="2">Gender</th><th colspan="2">BMI</th><th colspan="2">ALT (U/L)</th><th colspan="2">AST (U/L)</th><th colspan="2">GGT (U/L)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>Patient_01</td><td>41</td><td>41</td><td>Female</td><td>Female</td><td>29.3</td><td>29.3</td><td>28</td><td>28</td><td>37</td><td>37</td><td>47</td><td>47</td></tr>
<tr><td>Patient_02</td><td>47</td><td>47</td><td>Male</td><td>Male</td><td>30.6</td><td>30.6</td><td>42</td><td>42</td><td>36</td><td>36</td><td>20</td><td>20</td></tr>
<tr><td>Patient_03</td><td>48</td><td>48</td><td>Male</td><td>Male</td><td>19.3</td><td>19.3</td><td>61</td><td>61</td><td>43</td><td>43</td><td>33</td><td>33</td></tr>
<tr><td>Patient_04</td><td>51</td><td>51</td><td>Male</td><td>Male</td><td>24.0</td><td>24.0</td><td>49</td><td>49</td><td>22</td><td>22</td><td>54</td><td>54</td></tr>
<tr><td>Patient_05</td><td>45</td><td>45</td><td>Male</td><td>Male</td><td>26.2</td><td>26.2</td><td>72</td><td>72</td><td>51</td><td>51</td><td>73</td><td>73</td></tr>
<tr><td colspan="13">...</td></tr>
<tr><td>Patient_56</td><td>40</td><td>40</td><td>Male</td><td>Male</td><td>28.3</td><td>28.3</td><td>66</td><td>66</td><td>59</td><td>59</td><td>24</td><td>24</td></tr>
<tr><td>Patient_57</td><td>48</td><td>48</td><td>Male</td><td>Male</td><td>28.2</td><td>28.2</td><td>59</td><td>59</td><td>53</td><td>53</td><td>79</td><td>79</td></tr>
<tr><td>Patient_58</td><td>39</td><td>39</td><td>Female</td><td>Female</td><td>23.9</td><td>23.9</td><td>74</td><td>74</td><td>59</td><td>59</td><td>36</td><td>36</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **The Methods' cohort summary equals the recipe's parameters.** The Methods give an average
   age of 47 and 36 males and 22 females. The table has 36 males and 22 females, and a mean age of
   46.81 (SD 9.97), against the `normal(47, 10)` parameters.
2. **The gender match is specific.** Shuffling 36 "Male" and 22 "Female" at each of 12,000 stream
   offsets reproduces the published order at one offset only (word 1492). An arrangement of 36 and
   22 has 1 chance in 10^15.7 of coinciding at a given offset.
3. **The blocks are consecutive.** ALT, AST and GGT follow each other in the stream with no gap
   (words 2140-2214, 2215-2285, 2286-2385). The age and BMI blocks follow later (2842-3125).
4. **Ranges are the draws' ranges.** ALT 25-78, AST 22-69, GGT 16-84, age 25-76 and BMI 19.3-33.0,
   with the integer columns inside the `randint` bounds.
5. **The table has no diagnosis, fibrosis stage or steatosis column**, although the Methods
   describe patients with simple steatosis, fibrosis or NASH-related cirrhosis.

## Technical notes

- Stream positions are counted in 32-bit Mersenne Twister words after `np.random.seed(42)`. A
  uniform double uses two words. `randint` uses one masked word per attempt and rejects values
  above the range, so ALT, AST and GGT use 75, 71 and 100 words for 58 values each. A shuffle of
  58 items uses 76 words. Normals use the polar method, which draws two uniform doubles per try.
- In the screen's terms the age and BMI blocks are positions 1078-1135 and 1136-1193 of the
  odd-aligned legacy normal stream, `numpy_legacy:normal:odd`, seed 42.

## Not explained

- **Draws between the blocks.** Words 0-1491 (1,492), 1568-2139 (572) and 2386-2841 (456) are
  consumed before, between and after the table's columns, by draws that are not in this table.
  They could be other columns or tables of a larger program, or other draws. The repository does
  not identify them. That the shuffle, three `randint` blocks and normals take these positions
  shows the order of the draws; the skipped words are filled in `replay.py` only as a count.
- **How the draws were made.** The values equal the generator's output. The match does not
  show who ran it or why, and a different drawing order that gives the same stream positions is
  possible.
- **The 43 normal liver samples.** The Methods mention 43 individuals with hepatic haemangioma.
  The workbook has no table for them, so nothing is checked.
- **The rest of the paper.** The paper's other results (RT-qPCR, western blots, rat and cell
  experiments) were not examined; they are not tabulated in the article or workbook.

## Open checks

- Whether the authors can supply the source records behind Table S2 (the Data availability
  statement refers to the corresponding author).
- Whether the draws between the blocks correspond to other files from the same study.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-10).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match. It does not establish how or why the
  values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 40001_2024_1817_MOESM3_ESM.xlsx [Sheet1], column 'Age' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(47, 10, 1136)` | — | 1078–1135 | 58 of 58 |
| F1B2 | 40001_2024_1817_MOESM3_ESM.xlsx [Sheet1], column 'BMI' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(26, 3, 1194)` | — | 1136–1193 | 58 of 58 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `patient_clinical_information.csv` | the published table (Additional file 3), transcribed |
| `replay.py` | regenerates the values with NumPy and compares every cell; exits non-zero on any mismatch |
| `checks.py` | consistency checks that need no generator, and the stream bookkeeping |
| `compare.csv` | published value, generated value (the generator's exact output) and diff (published - generated), written by `replay.py` |
| `sources/` | the supplementary workbook, for local reference; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

    pip install -r requirements.txt
    python replay.py
    python checks.py
    cd rngdetect_replay_kit && python replay.py

**Funding stated** (Funding). "Shenzhen Fundamental Research Program (JCYJ20210324130415040). Shenzhen Fundamental Research Program (JCYJ20220531092014034). Guangzhou Science and Technology Plan Project (202201011860). The funds for the construction of key medical disciplines in Shenzhen (No. SZXK076)."
