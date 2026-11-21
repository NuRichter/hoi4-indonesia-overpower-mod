"""Copy vanilla timeline/country event files into the mod and block every event with
NOT = { has_global_flag = p29_modern_world }  (flag is set in INS history at game setup).
Core mechanic event files are left untouched."""
import os, re

G = r"C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV\events"
MOD = os.path.join(os.path.dirname(__file__), "..", "Perang2029", "events")
KEEP = {"Generic.txt", "CapitulationEvents.txt", "ElectionEvents.txt", "NukeEvents.txt", "stability_events.txt",
        "WarJustification.txt", "Special_Project_Events.txt", "LaR_agent_events.txt", "LaR_espionage_operations.txt",
        "LAR_occupation.txt", "AcePilots.txt", "Decisions_Events.txt", "PoliticalEvents.txt", "MTG_generic.txt",
        "GOT_Generic_Events.txt", "AAT_Generic_Events.txt", "GOE_generic_events.txt", "SEA_generic_events.txt",
        "debug_events.txt", "TestEvents.txt", "LAR_TestEvents.txt"}
EVENT_KEYS = ("country_event", "news_event", "state_event", "unit_leader_event", "operative_leader_event")
GUARD = "NOT = { has_global_flag = p29_modern_world }"


def mask(text):
    """Return copy where comments and strings are blanked (same length) so braces can be scanned."""
    out = list(text)
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == '"':
            j = text.find('"', i + 1)
            j = n - 1 if j < 0 else j
            for k in range(i + 1, j):
                out[k] = " "
            i = j + 1
        elif c == "#":
            j = text.find("\n", i)
            j = n if j < 0 else j
            for k in range(i, j):
                out[k] = " "
            i = j
        else:
            i += 1
    return "".join(out)


def process(text):
    m = mask(text)
    inserts = []  # (pos, string)
    depth = 0
    i, n = 0, len(m)
    key_rx = re.compile(r"\b(" + "|".join(EVENT_KEYS) + r")\s*=\s*\{")
    while i < n:
        if depth == 0:
            km = key_rx.match(m, i)
            if km:
                start = km.end()  # just after '{'
                # find matching close and depth-1 'trigger = {'
                d = 1; j = start; trig = None
                while j < n and d > 0:
                    ch = m[j]
                    if ch == "{":
                        d += 1
                    elif ch == "}":
                        d -= 1
                    elif d == 1 and trig is None:
                        tm = re.match(r"trigger\s*=\s*\{", m[j:j + 40])
                        if tm and (j == 0 or not (m[j - 1].isalnum() or m[j - 1] == "_")):
                            trig = j + tm.end()
                    j += 1
                if trig is not None:
                    inserts.append((trig, f" {GUARD} "))
                else:
                    inserts.append((start, f"\n\ttrigger = {{ {GUARD} }}"))
                i = j
                continue
        ch = m[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        i += 1
    for pos, s in sorted(inserts, reverse=True):
        text = text[:pos] + s + text[pos:]
    return text, len(inserts)


def main():
    os.makedirs(MOD, exist_ok=True)
    total = files = 0
    for f in sorted(os.listdir(G)):
        if not f.endswith(".txt") or f in KEEP:
            continue
        raw = open(os.path.join(G, f), "rb").read()
        bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw.decode("utf-8-sig", errors="replace")
        new, n = process(text)
        with open(os.path.join(MOD, f), "w", encoding="utf-8-sig" if bom else "utf-8") as fh:
            fh.write(new)
        total += n; files += 1
    print(f"guarded {total} events in {files} vanilla files")


if __name__ == "__main__":
    main()
