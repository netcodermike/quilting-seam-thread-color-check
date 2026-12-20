# Quilting Seam Thread Color Check

Compare synthetic adjoining panels and count mismatched thread-color tags along their shared seams.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Run the bundled sample and checks from this folder with Python 3.11 or later.

```sh
python app.py sample.json
python check.py
```

Add `--json` to print the full report as JSON.

## Input and interpretation

Define `panels` as an array of unique `id` values with integer `row` and `col` positions. Row numbers increase south and column numbers increase east. Positions may be negative, and the layout may have empty cells.

Each panel provides four nonempty color-tag arrays. List `north` and `south` from west to east, and `east` and `west` from north to south. Opposite edges on a single panel need equal lengths. The checker compares each pair of touching edges once and reports the 1-based position of each mismatch. Extra tags at the end of a longer edge are counted as unpaired.

## Report field `problem_seams`

Count seams needing attention for mismatched or unpaired tags, once per seam. Input files support UTF-8 with or without a byte order mark.
