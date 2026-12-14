"""
utils.py  -  Shared helpers for DiscreteLab (Team Leader: Ahmed Abdelbaky)
Console colours, headers, safe input and set/pair parsing used by every module.
"""
import os
import sys

# Enable ANSI colours on Windows 10+ terminals
if os.name == "nt":
    os.system("")

USE_COLOR = sys.stdout.isatty() or os.environ.get("FORCE_COLOR") == "1"


def _c(code, text):
    return f"\033[{code}m{text}\033[0m" if USE_COLOR else str(text)


def cyan(t):   return _c("96", t)
def green(t):  return _c("92", t)
def yellow(t): return _c("93", t)
def red(t):    return _c("91", t)
def bold(t):   return _c("1", t)
def magenta(t): return _c("95", t)


def header(title):
    line = "=" * 60
    print("\n" + cyan(line))
    print(cyan(bold(title.center(60))))
    print(cyan(line))


def sub(title):
    print("\n" + yellow("--- " + title + " ---"))


def result(label, value):
    print(f"  {bold(label):<38} {green(value)}")


def yes_no(flag):
    return green("YES") if flag else red("NO")


def ask(prompt, default=None):
    """Read a line; on empty input return the default (used by demo values)."""
    hint = f" [{default}]" if default is not None else ""
    try:
        text = input(magenta(f"{prompt}{hint}: ")).strip()
    except EOFError:
        text = ""
    return text if text else (default if default is not None else "")


def pause():
    try:
        input(magenta("\nPress Enter to continue..."))
    except EOFError:
        pass


def parse_set(text):
    """'1, 2, 3' or '{1,2,3}' -> {1, 2, 3}. Numbers become int, others stay str."""
    text = text.strip().strip("{}")
    items = set()
    for part in text.replace(" ", ",").split(","):
        part = part.strip()
        if part:
            items.add(int(part) if part.lstrip("-").isdigit() else part)
    return items


def parse_pairs(text):
    """'(1,2) (2,3)', '(1, 2)', '1-2, 2-3' or '1-2,2-3' -> [(1, 2), (2, 3)]"""
    import re
    text = re.sub(r"\(\s*([^(),\s]+)\s*,\s*([^(),\s]+)\s*\)", r" \1,\2 ", str(text))
    cleaned = text.replace("(", " ").replace(")", " ").replace(";", " ")
    tokens = []
    for token in cleaned.split():
        token = token.strip(",")
        if "-" in token and "," in token:          # 1-2,2-3 written without spaces
            tokens += [t for t in token.split(",") if t]
        elif token:
            tokens.append(token)
    conv = lambda x: int(x) if x.strip().lstrip("-").isdigit() else x.strip()
    pairs = []
    for token in tokens:
        parts = token.split("-" if "-" in token else ",")
        if len(parts) != 2 or not parts[0] or not parts[1]:
            raise ValueError(f"Invalid input: cannot read the pair '{token}'")
        pairs.append((conv(parts[0]), conv(parts[1])))
    return pairs


def fmt_set(s):
    """Pretty, sorted set notation: {1, 2, 3}. Empty set -> ∅"""
    if not s:
        return "∅ (empty set)"
    try:
        items = sorted(s)
    except TypeError:
        items = sorted(s, key=str)
    return "{" + ", ".join(str(x) for x in items) + "}"
