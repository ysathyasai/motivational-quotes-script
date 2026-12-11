# Motivational Quotes

A small Python command-line tool that prints a motivational quote. It can use ZenQuotes, the local cache or bundled quotes. Running it does not move files or edit your terminal configuration.

## Run from a clone

1. Open a terminal in the clone.
2. Install the dependencies: `python -m pip install -r requirements.txt`.
3. Pick a command:

```sh
python Motivational_Quotes.py
python Motivational_Quotes.py --offline
python Motivational_Quotes.py --help
python Motivational_Quotes.py list_quotes
python Motivational_Quotes.py quote_source
python Motivational_Quotes.py add_quote "Write one small test."
```

Use `python3` where your system does not provide `python`. The original `show_help` and `display_quote` command names are still accepted.

Use `--offline` to read quotes from local files only, without contacting ZenQuotes or reading or writing the cache.

Use `add_quote` with one nonblank line. Punctuation inside the quote is stored as entered.

For pipelines, use `python Motivational_Quotes.py --offline --plain` to write only the quote on one line. You can also use `--plain` alone.

The typewriter effect runs only on an interactive terminal. Output sent to a pipe or file prints without the delay. When the output encoding cannot represent a character, it is shown as a Unicode escape. Quote files remain UTF-8.

Use `list_quotes` to review the same local quote list used by offline mode, in file order and without changing it or contacting the network.

If a launcher cannot pass flags, set `MOTIVATIONAL_QUOTES_OFFLINE=1` in its environment. Only `1` enables this default; the explicit `--offline` flag always works. No shell configuration is changed.

Use `quote_source` to see which local file would be used, or whether the built-in list is active. It does not print quote contents or check the cache or online service.

## Data and terminal startup

- Existing user quotes and cache in `~/The_Computer/Terminal/` are used as before. If the user file is missing, blank or unreadable, the script tries bundled `Quotes.txt` before using built-in quotes. UTF-8 files with or without a byte-order mark are supported. Adding the first user quote initializes a copy of that list in the user directory.
- No configuration is edited automatically. To opt in on a shell you already configure yourself, add an invocation of the script at its absolute path to your interactive startup file. Skip this for scripts and noninteractive shells; a normal quote display may contact ZenQuotes.
- An older release may already have added a block beginning with `# Run motivation script` and a second block beginning with `# Functions to handle commands for Motivational Quotes`. This update does not remove or replace those blocks. Review your own configuration before editing anything.

Run the offline tests with `python -m unittest discover -s tests -v`.
