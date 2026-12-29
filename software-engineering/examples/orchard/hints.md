# Orchard hints · 144c66f

Use only after an attempt. Open one hint for the chosen path, try again and pause. Ask for the next hint only if needed. 先作答，每次只打开一条提示。

## Follow an input

<details>
<summary>Hint 1 · Follow one row</summary>

Before looking at the caller, draw the representation of a single record returned by [load](../demo/importer.py). How many places are available for the same key?

</details>

<details>
<summary>Hint 2 · Check timing</summary>

Compare [preview](preview.py) lines 8–12 with `main` at lines 15–22. Which runs first, projecting IDs or writing output? For a header alone, would a check inside a row loop run at all?

</details>

## Diagnose a change

<details>
<summary>Hint 1 · Keep the input fixed</summary>

Sketch three columns for the loader, the caller and the terminal. Mark the earliest boundary where your two explanations predict different values. Check the actual working files as well as the commit.

</details>

<details>
<summary>Hint 2 · Test your explanation</summary>

Suppose a direct call to `preview` and the terminal agree, but the records from `load` still match the input. Which function's return statement would you compare between the two copies? Try an input with a repeated ID and a leading zero.

</details>
