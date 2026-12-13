# Passgen

A local desktop password generator built with Python and PyQt6. Choose the
character types yourself or describe the site's rules in plain English.
Results stay masked until you choose **Show**.

| Quick generate | Custom instructions |
| :--- | :--- |
| ![Length set to 16 with all four character types selected](docs/images/quick.png) | ![An 18-character alphanumeric rule and a masked demonstration result](docs/images/instructions.png) |
| Set a length from 8 to 128. Every checked category appears at least once. | Paste the rules, not an existing password. Verify that the result fits the site. |

## Run it

Use Python 3.10+ and a desktop session. Clone
[`JuusBocks/passgen`](https://github.com/JuusBocks/passgen) and open the repository root.

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./run.sh
```

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m passgen
```

After setup, `run.bat` launches the Windows app and `run_debug.bat` keeps a
console open for troubleshooting.

## How the rules work

The parser recognizes common English phrases locally. It doesn't send text
to an AI service. Try these examples:

| Input | Result |
| --- | --- |
| `Exactly 18 characters. Uppercase, lowercase and numbers. No symbols.` | An 18-character result with all three named categories |
| `Between 12 and 20 characters. No symbols.` | Uses the top of the range, with letters and digits |
| `Minimum 16 characters. Uppercase, lowercase, digits. Allowed symbols: !@#` | Symbols are limited to the three listed |

When you name required categories, the generator uses only those categories.
Otherwise it uses every category that isn't excluded. Without an explicit
range, it starts at 16 characters and adjusts for length constraints.
Rules such as password history, repeated patterns or multiple characters per
category are not enforced. A site's own validator is the final check.

## Privacy and verification

- The [generator](passgen/core/generator.py) uses Python's `secrets` module.
  It doesn't maintain a password history. Changing modes or settings clears the displayed result.
- **Copy to clipboard** places the result on the operating system clipboard.
  Clipboard managers and device sync may retain it. Passgen does not clear the clipboard.
- See [empty selection feedback](docs/images/validation.png) and
  [simulated copy feedback](docs/images/copy.png). The captures use the real
  Qt widgets offscreen with a masked placeholder and a mock clipboard.

Run the following with the virtual environment active:

```sh
python -m unittest discover -s tests -v
python -m tools.capture_ui
```

Tests cover all 16 checkbox combinations, length limits, category exclusions,
masking, invalidation and simulated copy behavior. Without PyQt6, only the
standard-library tests run. The capture tool refreshes the four screenshots
without copying or saving any password.

[MIT license](LICENSE)
