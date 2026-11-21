"""Minimal Paradox (Clausewitz) script parser for HOI4 files.
Parses into list of (key, op, value) where value is str or list (nested block)."""
import re, os

TOKEN_RE = re.compile(r'"[^"]*"|[{}]|[<>!]?=|[<>]|[^\s{}=<>"#]+|#[^\n]*')

def tokenize(text):
    for m in TOKEN_RE.finditer(text):
        t = m.group(0)
        if t.startswith('#'):
            continue
        yield t

def parse(text):
    toks = list(tokenize(text))
    pos = 0
    def block():
        nonlocal pos
        items = []
        while pos < len(toks):
            t = toks[pos]
            if t == '}':
                pos += 1
                return items
            if t == '{':
                pos += 1
                items.append((None, None, block()))
                continue
            # key
            if pos + 1 < len(toks) and toks[pos+1] in ('=', '<', '>', '<=', '>=', '!='):
                key = t; op = toks[pos+1]; pos += 2
                if pos < len(toks) and toks[pos] == '{':
                    pos += 1
                    items.append((key, op, block()))
                else:
                    items.append((key, op, toks[pos] if pos < len(toks) else None)); pos += 1
            else:
                items.append((None, None, t)); pos += 1
        return items
    return block()

def read(path):
    with open(path, encoding='utf-8-sig', errors='replace') as f:
        return parse(f.read())

def get(items, key, default=None):
    for k, op, v in items:
        if k == key:
            return v
    return default

def get_all(items, key):
    return [v for k, op, v in items if k == key]

def unq(s):
    return s[1:-1] if isinstance(s, str) and len(s) >= 2 and s[0] == '"' else s

def load_loc(folder):
    loc = {}
    rx = re.compile(r'^\s*([\w\.\-]+):\d*\s*"(.*)"\s*$')
    for root, _, files in os.walk(folder):
        for fn in files:
            if fn.endswith('.yml'):
                with open(os.path.join(root, fn), encoding='utf-8-sig', errors='replace') as f:
                    for line in f:
                        m = rx.match(line)
                        if m:
                            loc[m.group(1)] = m.group(2)
    return loc
