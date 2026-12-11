# Motivational Quotes

A small Python CLI for getting a quote in the terminal, keeping your own list, or piping a quote into another command. It does not move the checkout or edit shell startup files.

## Quick start

From the repository root, create a virtual environment and run the offline example first. The test workflow uses Python 3.12 on Windows and Ubuntu.

**Linux or macOS shell**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python Motivational_Quotes.py --offline --plain
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe Motivational_Quotes.py --offline --plain
```

The install step needs package access. Offline mode itself does not. In the commands below, use the same Python executable as above.

| Example | What it does |
| --- | --- |
| `python Motivational_Quotes.py` | Shows one quote. The normal mode checks a fresh cache, then tries ZenQuotes, then falls back to local quotes. |
| `python Motivational_Quotes.py --offline` | Uses only the local list, without accessing the cache or network. |
| `python Motivational_Quotes.py --offline --plain` | Emits only the quote on one line, suitable for a pipeline. |
| `python Motivational_Quotes.py list_quotes` | Prints the effective local list in order. |
| `python Motivational_Quotes.py quote_source` | Reports the effective local file, or the built-in fallback, without printing quote text. |
| `python Motivational_Quotes.py add_quote "Write one small test."` | Appends one nonblank line to the user list. |
| `python Motivational_Quotes.py --help` | Lists the commands. The existing `show_help` alias still works. |

## Files, startup and output

- Local source order is `~/The_Computer/Terminal/Quotes.txt`, bundled `Quotes.txt` next to the script, then built-in quotes. The user list is UTF-8 (with or without a BOM). Adding the first quote seeds the user file from the local defaults without changing the bundle.
- The optional cache stays under `~/The_Computer/Terminal/`; a missing, unusable, or expired cache does not stop quote display.
- For optional shell startup, use the absolute path to both the Python executable and the script, followed by `--offline`. This also works from a different working directory. If your launcher cannot pass flags, set `MOTIVATIONAL_QUOTES_OFFLINE=1` in its environment instead. The application never writes shell configuration. A hook installed by an older release remains in place until you edit it.
- Terminal animation is skipped when output is redirected. If the output encoding cannot represent a character, that character is printed as an escape; stored quotes remain UTF-8.

## Tests

Run `python -m unittest discover -s tests -v` from the repository root using the virtual environment. The suite uses disposable files, mocked HTTP and real CLI subprocesses. It does not require ZenQuotes, a live user home, or shell setup.
