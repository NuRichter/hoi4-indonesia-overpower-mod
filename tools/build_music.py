"""Build the 'Nusantara 2029' music station from assets/source/music/*.ogg (public-domain recordings)."""
import os, json, shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MOD = os.path.join(ROOT, "Perang2029")
DL = os.path.join(ROOT, "assets", "source", "music")


def main():
    man = json.load(open(os.path.join(DL, "manifest.json"), encoding="utf-8")) if os.path.exists(os.path.join(DL, "manifest.json")) else {}
    oggs = sorted(f for f in os.listdir(DL) if f.endswith(".ogg") and os.path.getsize(os.path.join(DL, f)) > 100_000)
    out = os.path.join(MOD, "music")
    os.makedirs(out, exist_ok=True)
    station = ['music_station = "p29_nusantara"', ""]
    asset = []
    loc = ["l_english:", ' p29_nusantara_TITLE: "Nusantara 2029 (Mars Arsip)"']
    credits = ["# Kredit musik", "", "| track | judul | tahun | sumber | lisensi |", "|---|---|---|---|---|"]
    for f in oggs:
        key = "p29_" + os.path.splitext(f)[0]
        shutil.copyfile(os.path.join(DL, f), os.path.join(out, key + ".ogg"))
        m = man.get(os.path.splitext(f)[0], {})
        title = m.get("title") or key
        station += ["music = {", f'\tsong = "{key}"', "\tchance = {", "\t\tfactor = 1",
                    "\t\tmodifier = { factor = 2 has_war = yes }", "\t}", "}", ""]
        asset += ["music = {", f'\tname = "{key}"', f'\tfile = "{key}.ogg"', "\tvolume = 0.6", "}", ""]
        loc.append(f' {key}: "{str(title).replace(chr(34), chr(39))}"')
        credits.append(f"| {key} | {title} | {m.get('date', '')} | {m.get('page', '')} | {m.get('license', '')} |")
    open(os.path.join(out, "p29_soundtrack.txt"), "w", encoding="utf-8").write("\n".join(station) + "\n")
    open(os.path.join(out, "p29_soundtrack.asset"), "w", encoding="utf-8").write("\n".join(asset) + "\n")
    open(os.path.join(MOD, "localisation", "english", "p29_music_l_english.yml"), "w", encoding="utf-8-sig").write("\n".join(loc) + "\n")
    open(os.path.join(ROOT, "docs", "credits", "CREDITS_MUSIC.md"), "w", encoding="utf-8").write("\n".join(credits) + "\n")
    print("tracks:", len(oggs))


if __name__ == "__main__":
    main()
