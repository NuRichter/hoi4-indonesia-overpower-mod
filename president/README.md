# The President

Indonesia's leader in this scenario is whoever you put in this folder. One photo sets both the face and the name.

<p align="center">
  <img src="placeholder.png" width="156" alt="Neutral silhouette used when no photo is set">
  <br>
  <sub>Out of the box: <b>Arya Wiratama</b>, a fictional president with no face yet.</sub>
</p>

## Make it yours

1. Name a photo after your president, for example `Budi Santoso.jpg`. Any `.jpg`, `.png` or `.webp` works.
2. Drop it into this folder.
3. Double-click **Apply President Photo.bat**.
4. Start the game.

The full name shows up on the leader screen, in the bookmark text, in news events and in the endings.
The first word becomes the short form the story uses, as in "Pasukan Budi" or "Senat Memilih Budi".

If more than one photo is in here, the one you added last wins.

## Tips for a good portrait

* Head and shoulders, with the face in the upper third. The tool crops to 156 x 210 for you.
* Portrait orientation looks best. Landscape photos lose their sides.
* A plain or blurry background reads better at small size than a busy one.
* Underscores and dots in the file name turn into spaces, so `Budi_Santoso.png` works too.

## Going back

Run `Apply President Photo.bat --reset`, or remove your photos from this folder and run it again.
The silhouette and the default name come back.

## Your photo stays private

Git ignores everything in this folder except this guide, the launcher and the placeholder.
Once a personal photo is applied, the three files it generates are also hidden from git.
You can share your changes or open a pull request and your face and name stay on your PC.

## What gets written

| File | What it holds |
|---|---|
| `Perang2029/gfx/leaders/INS/p29_president.dds` | leader portrait, 156 x 210 |
| `Perang2029/gfx/interface/ministers/INS/p29_president_small.dds` | cabinet and idea icon, 65 x 67 |
| `Perang2029/localisation/english/p29_president_l_english.yml` | the name, as `P29_PRESIDENT` and `P29_PRESIDENT_SHORT` |

Every line of story text points at those two keys, so a new name never needs a rebuild.
The conversion lives in `tools/p29/president.py` and also runs with the normal build.
