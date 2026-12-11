import errno
import stat
import os  # Import the os module for interacting with the operating system
import random  # Import the random module for generating random numbers
import requests  # Import the requests module for making HTTP requests
import json  # Import the json module for working with JSON data
import tempfile
import time  # Import the time module for time-related functions
import sys  # Import the sys module for interacting with the Python interpreter
from colorama import Fore, Style, init  # Import colorama for colored text output
import re  # Import re for regex operations

# Runtime data goes in the existing user directory. Bundled quotes are read in place.
HOME = os.path.expanduser("~")
TERMINAL_FOLDER = os.path.join(HOME, "The_Computer", "Terminal")
QUOTES_FILE = os.path.join(TERMINAL_FOLDER, "Quotes.txt")
CACHE_FILE = os.path.join(TERMINAL_FOLDER, "quotes_cache.json")
BUNDLED_QUOTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Quotes.txt")

# Default quotes (used if Quotes.txt is missing)
DEFAULT_QUOTES = [
    "Code is like humor. When you have to explain it, it’s bad. — Cory House",
    "Talk is cheap. Show me the code. — Linus Torvalds",
    "The best way to predict the future is to create it. — Alan Kay",
    "First, solve the problem. Then, write the code. — John Johnson",
    "Work hard in silence. Let success make the noise.",
    "If debugging is the process of removing bugs, then programming must be the process of putting them in. — Edsger Dijkstra",
    "A good programmer is someone who always looks both ways before crossing a one-way street. — Doug Linder",
    "You might not think that programmers are artists, but programming is an extremely creative profession. — John Romero",
    "Discipline is choosing between what you want now and what you want most. — Abraham Lincoln",
    "Perseverance, secret of all triumphs. — Victor Hugo",
    "Programming isn't about what you know; it's about what you can figure out. — Chris Pine",
    "Coding is today's language of creativity. Every child deserves to be fluent in it. — Reshma Saujani",
    "Opportunities don't happen. You create them. — Chris Grosser",
    "Hard work beats talent when talent doesn’t work hard. — Tim Notke",
    "Stay hungry, stay foolish. — Steve Jobs",
    "Failure is simply the opportunity to begin again, this time more intelligently. — Henry Ford",
    "All progress takes place outside the comfort zone. — Michael John Bobak",
    "Strive for progress, not perfection.",
    "Consistency is what transforms average into excellence.",
    "Code more, worry less!",
    "Great coders are not born. They are self-made through consistent effort.",
    "The only way to learn a new programming language is by writing programs in it. — Dennis Ritchie",
    "The problem is not the problem. The problem is your attitude about the problem. — Captain Jack Sparrow",
    "If you think math is hard, try programming. — Unknown",
    "Don't watch the clock; do what it does. Keep going. — Sam Levenson",
    "The road to success and the road to failure are almost exactly the same. — Colin R. Davis",
    "Success is the sum of small efforts, repeated day in and day out. — Robert Collier",
    "The harder I work, the luckier I get. — Gary Player",
    "Nothing worth having comes easy. — Theodore Roosevelt",
    "Success is not final, failure is not fatal: It is the courage to continue that counts. — Winston Churchill",
    "The difference between who you are and who you want to be is what you do. — Unknown",
    "The secret of getting ahead is getting started. — Mark Twain",
    "Don't be afraid to give up the good to go for the great. — John D. Rockefeller",
    "Success is walking from failure to failure with no loss of enthusiasm. — Winston Churchill",
    "Keep going. Everything you need will come to you at the perfect time. — Unknown",
]

def initialize_quotes_file():
    """
    Ensure Quotes.txt exists. If not, create it with default quotes.
    """
    if not os.path.exists(QUOTES_FILE):
        quotes = load_quotes()
        os.makedirs(TERMINAL_FOLDER, exist_ok=True)
        try:
            file = open(QUOTES_FILE, "x", encoding="utf-8")
        except FileExistsError:
            # A separate first run may have created the file after the check.
            return
        with file:
            file.write("\n".join(quotes) + "\n")

def load_local_source():
    """Return (quotes, file path) for the first usable local source."""
    for path in dict.fromkeys((QUOTES_FILE, BUNDLED_QUOTES)):
        try:
            with open(path, encoding="utf-8-sig") as source:
                quotes = [quote for line in source if (quote := line.strip())]
        except (OSError, UnicodeError):
            continue
        if quotes:
            return quotes, path
    return DEFAULT_QUOTES.copy(), None


def load_quotes():
    """Return the local list without the file path."""
    quotes, _ = load_local_source()
    return quotes


QUOTE_API_URL = "https://zenquotes.io/api/random"
QUOTE_API_TIMEOUT = (2, 3)


def fetch_quote_from_web():
    """Fetch one valid quote; return None if the remote source is unavailable."""
    try:
        response = requests.get(QUOTE_API_URL, timeout=QUOTE_API_TIMEOUT)
        if response.status_code != 200:
            return None
        payload = response.json()
    except (requests.exceptions.RequestException, ValueError, RecursionError):
        return None

    if not isinstance(payload, list) or not payload or not isinstance(payload[0], dict):
        return None
    quote = payload[0].get("q")
    author = payload[0].get("a")
    if not isinstance(quote, str) or not quote.strip():
        return None
    if not isinstance(author, str) or not author.strip():
        return None
    return f"{quote.strip()} — {author.strip()}"


CACHE_TTL_SECONDS = 24 * 60 * 60


def load_cache():
    """Return fresh legacy cache entries, or treat unreadable data as a miss."""
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as file:
            cache_data = json.load(file)
    except (OSError, ValueError, RecursionError):
        return None

    if not isinstance(cache_data, dict):
        return None
    timestamp = cache_data.get("timestamp")
    quotes = cache_data.get("quotes")
    if type(timestamp) not in (int, float):
        return None
    now = time.time()
    if not now - CACHE_TTL_SECONDS < timestamp <= now:
        return None
    if not isinstance(quotes, list) or not quotes:
        return None
    if not all(isinstance(quote, str) and quote.strip() for quote in quotes):
        return None
    return quotes


def save_cache(quotes):
    """Replace the optional cache only after a complete write."""
    temp_path = None
    try:
        cache_dir = os.path.dirname(CACHE_FILE) or "."
        os.makedirs(cache_dir, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=cache_dir, prefix=".quotes-", suffix=".tmp", delete=False
        ) as file:
            temp_path = file.name
            json.dump({"timestamp": time.time(), "quotes": quotes}, file)
        os.replace(temp_path, CACHE_FILE)
        temp_path = None
    except OSError:
        return False
    finally:
        if temp_path is not None:
            try:
                os.unlink(temp_path)
            except OSError:
                pass
    return True


def get_quote(*, offline=False):
    """
    Get a random motivational quote (either from file or cached/web).
    """
    if offline:
        return random.choice(load_quotes())
    cached_quotes = load_cache()  # Load the cached quotes
    if cached_quotes:  # If cached quotes exist
        return random.choice(cached_quotes)  # Return a random cached quote
    else:
        web_quote = fetch_quote_from_web()  # Fetch a quote from the web
        if web_quote:  # If a web quote was fetched successfully
            return web_quote  # Return the web quote
        else:
            quotes = load_quotes()  # Load quotes from the file
            save_cache(quotes)  # Cache the loaded quotes
            return random.choice(quotes)  # Return a random quote from the file

def remove_ansi_codes(text):
    """
    Remove ANSI escape codes from the text.
    """
    ansi_escape = re.compile(
        r'\x1B[@-_][0-?]*[ -/]*[@-~]'
    )
    return ansi_escape.sub('', text)

def printable(text, stream):
    """Escape characters that the selected output stream cannot encode."""
    encoding = getattr(stream, "encoding", None)
    if isinstance(encoding, str) and encoding:
        return text.encode(encoding, errors="backslashreplace").decode(encoding)
    return text


def print_line(text="", *, file=None):
    stream = sys.stdout if file is None else file
    print(printable(text, stream), file=stream)


def type_effect(text, delay=0.03):
    """Animate on an interactive terminal; write redirected output at once."""
    clean_text = printable(remove_ansi_codes(text), sys.stdout)
    if delay <= 0 or not sys.stdout.isatty():
        sys.stdout.write(clean_text)
        sys.stdout.flush()
        return

    for char in clean_text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)


def display_quote(*, offline=False, plain=False):
    """
    Display a quote.
    """
    if plain:
        quote = remove_ansi_codes(get_quote(offline=offline))
        print_line(" ".join(line.strip() for line in quote.splitlines() if line.strip()))
        return

    print_line(Fore.YELLOW + "\n💡 Work Motivation 💡\n" + Style.RESET_ALL)  # Print the header
    type_effect(Fore.BLUE + get_quote(offline=offline) + Style.RESET_ALL + "\n")  # Display the quote with a typewriter effect in blue
    print_line("\n")

def show_help():
    """
    Display the help menu.
    """
    print_line("Motivational Quotes")
    print_line("  python Motivational_Quotes.py [display_quote]  Show one quote")
    print_line("  python Motivational_Quotes.py --offline        Show a local quote without network or cache")
    print_line("  python Motivational_Quotes.py --plain          Write only the quote as one line")
    print_line("  python Motivational_Quotes.py show_help        Show this help")
    print_line("  python Motivational_Quotes.py list_quotes      List local quotes in file order")
    print_line("  python Motivational_Quotes.py quote_source     Show the active local quote source")
    print_line('  python Motivational_Quotes.py add_quote "your quote"   Add a local quote')
    print_line(f"User quotes: {QUOTES_FILE}")


def add_quote(quote):
    """Append one literal, nonblank line to the user's quote file."""
    text = quote.strip()
    if not text:
        raise ValueError("Enter a nonblank quote.")
    if quote.splitlines() != [quote]:
        raise ValueError("Enter the quote on one line.")
    initialize_quotes_file()
    # Inspect the final bytes without decoding or rewriting existing quotes.
    with open(QUOTES_FILE, "a+b") as file:
        size = file.seek(0, os.SEEK_END)
        file.seek(max(0, size - 2))
        tail = file.read(2)
        if tail.endswith(b"\r\n"):
            newline = b"\r\n"
        elif tail.endswith(b"\r"):
            newline = b"\r"
        else:
            newline = b"\n"
        separator = newline if size and not tail.endswith((b"\r", b"\n")) else b""
        file.write(separator + text.encode("utf-8") + newline)
    # Refresh an active local cache without making it a condition of saving.
    if load_cache() is not None:
        save_cache(load_quotes())
    print_line("\n✅ Quote added successfully!\n")


def main(argv=None):
    """Run the selected command without installing shell hooks."""
    argv = sys.argv[1:] if argv is None else argv
    init(autoreset=True)
    display_args = argv[1:] if argv[:1] == ["display_quote"] else argv
    display_options = set(display_args)
    if display_options <= {"--offline", "--plain"} and len(display_options) == len(display_args):
        offline = "--offline" in display_options or os.environ.get("MOTIVATIONAL_QUOTES_OFFLINE") == "1"
        display_quote(offline=offline, plain="--plain" in display_options)
    elif argv in (["show_help"], ["--help"], ["-h"]):
        show_help()
    elif argv == ["quote_source"]:
        _, source = load_local_source()
        print_line(f"Local source: {source or 'built-in quotes'}")
    elif argv == ["list_quotes"]:
        for quote in load_quotes():
            print_line(remove_ansi_codes(quote))
    elif len(argv) == 2 and argv[0] == "add_quote":
        try:
            add_quote(argv[1])
        except ValueError as error:
            print_line(str(error), file=sys.stderr)
            return 2
        except OSError:
            print_line(
                f"Could not save quote to {QUOTES_FILE}. "
                "Check that the directory exists and is writable, and that Quotes.txt is a file.",
                file=sys.stderr,
            )
            return 1
    else:
        print_line("Unknown command or missing arguments. Run with --help.", file=sys.stderr)
        return 2
    return 0


def cli(argv=None):
    """Report user cancellation without printing an exception traceback."""
    try:
        return main(argv)
    except KeyboardInterrupt:
        print_line("\nCanceled.", file=sys.stderr)
        return 130


def run_script():
    """Handle a downstream reader closing the process's stdout pipe."""
    try:
        status = cli()
        sys.stdout.flush()
        return status
    except OSError as error:
        stdout_fd = sys.stdout.fileno()
        # The Windows CRT returns EINVAL when flushing a closed stdout pipe.
        windows_closed_pipe = (
            os.name == "nt"
            and error.errno == errno.EINVAL
            and stat.S_ISFIFO(os.fstat(stdout_fd).st_mode)
        )
        if not isinstance(error, BrokenPipeError) and not windows_closed_pipe:
            raise
        # Python also flushes stdout at shutdown. Redirect only this process.
        # See https://docs.python.org/3/library/signal.html#note-on-sigpipe
        with open(os.devnull, "wb") as null_stream:
            os.dup2(null_stream.fileno(), stdout_fd)
        return 1


if __name__ == "__main__":
    raise SystemExit(run_script())
