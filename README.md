# ASCII Art Viewer (Python)

A small CLI tool to download a published Google Docs page, parse the ASCII art definition inside it, and render the ASCII art in your terminal.

## What this does
- **Download** the Google Doc HTML (the /pub URL).
- **Parse** the table that contains `x-coordinate`, `Character`, `y-coordinate` rows.
- **Render** a canvas by placing each `Character` at `(x, y)` and printing the result.

## Requirements
- Python 3.9+
- `requests` (standard library `html.parser` is built-in; no install needed)

## Install (Windows, step-by-step)
1. Verify Python is available
   ```powershell
   python --version
   # or
   python3 --version
   ```
2. Create a virtual environment (recommended)
   ```powershell
   python -m venv .venv
   # optional activation (you can skip and use the venv interpreter directly)
   .\.venv\Scripts\Activate.ps1
   ```
3. Upgrade pip (optional but recommended)
   ```powershell
   .\.venv\Scripts\python -m pip install --upgrade pip
   ```
4. Install required package (one by one)
   ```powershell
   .\.venv\Scripts\python -m pip install requests
   ```
   Optional (alternative parser):
   ```powershell
   .\.venv\Scripts\python -m pip install beautifulsoup4
   ```

## How to run (after you add the script)
Assuming your script is named `ascii_viewer.py` and supports `--url`:

- Test URL (should render an "F" ASCII art):
  ```powershell
  .\.venv\Scripts\python ascii_viewer.py --url "https://docs.google.com/document/d/e/2PACX-1vSmVmKxyqWZ-piMuUS251weVuIABoqm7tSyFP-GqpM9atKcV2ShZMmt5mA2-uDg_9kVFS7Q1jeB84m0/pub"
  ```

- Challenge URL (run and provide the resulting ASCII art):
  ```powershell
  .\.venv\Scripts\python ascii_viewer.py --url "https://docs.google.com/document/d/e/2PACX-1vRCzUup1R8CGy3zk7DkdzJyMRvJRPI75Vl3s_9HelL7pr49bzi7-cBxg0zSKwxcWiEvNPxi4Wjj8c0n/pub"
  ```

## Parsing approach (requests + HTMLParser)
- Fetch HTML with `requests.get(url, timeout=30)`.
- Feed the HTML into an `HTMLParser` subclass.
- Identify the table that lists the rows: `x-coordinate`, `Character`, `y-coordinate`.
- Collect each triplet as an item: `{x: int, y: int, ch: str}`.
- Compute max X and Y; allocate a 2D canvas (list of lists of spaces).
- For each item, place `ch` at `canvas[y][x]`.
- Print rows in ascending `y` as strings.

## Notes
- The Google Doc is published as `/pub` and renders as HTML; you must handle typical Google Docs table structure.
- Characters may include Unicode block characters (`█`, `▀`). Ensure your terminal font supports them.
- If you prefer easier HTML handling, you can swap `HTMLParser` for `beautifulsoup4` and select table cells via CSS selectors.

## Next step
If you want, I can now add `ascii_viewer.py` that implements this flow and test it against the URLs above.
