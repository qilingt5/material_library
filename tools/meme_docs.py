"""MEME_PACK.md, credits and the Fluent licence notice, from assets/memes/memes.json."""
import json, collections
ROOT="/home/user/material_library"; M=ROOT+"/assets/memes"
R=json.load(open(M+"/memes.json")); c=collections.Counter(r["category"] for r in R); mood=collections.Counter(r["mood"] for r in R)
def t(x): return "\n".join(x)
rows=[("reactions","Captioned animal photos, 900×900 JPEG"),("classic-art","Captioned paintings and sculpture, 900×900 JPEG"),
 ("stickers","Die-cut animal stickers with a short line, transparent 512 px WebP"),("dancing","Looping animal cut-outs (bounce, wiggle, flip, zoom punch), 320 px animated WebP"),
 ("word-stickers","Animated slang lettering, transparent 360 px WebP"),("animated-emoji","Animated faces, hands and animals, transparent 224 px WebP"),
 ("3d-stickers","3D emoji with a sticker border, transparent WebP")]
out=["# Meme stickers and reaction pack",f"\n**{len(R)} items** in `assets/memes/`. Metadata (caption, mood, culture values, suggested use, licence, author, source) is in `memes.json` and `memes.csv`.",
"\n| Folder | Items | What it holds |\n|---|---|---|",t(f"| `{k}/` | {c[k]} | {d} |" for k,d in rows),
"\n## Sources (none needs an API key or login)\n\n| Source | Used for | Licence | What you must do |\n|---|---|---|---|",
"| Noto Emoji Animation (`fonts.gstatic.com`) | animated emoji | CC BY 4.0 | credit Google where shown or in your credits page |",
"| Fluent Emoji (npm `@lobehub/fluent-emoji-3d`) | 3D stickers | MIT | keep `3d-stickers/LICENSE.txt` with the files |",
"| iNaturalist photos through the GBIF API | animal reactions, stickers, loops | CC0 (each photo checked) | nothing |",
"| The Met Open Access (already in the library) | classic-art reactions | CC0 | nothing |",
"\nAlso keyless but not used: Twemoji (CC BY 4.0) and OpenMoji (CC BY-SA 4.0, share-alike).",
"\n## What is and is not here\n\n- Captions and formats follow common 2026 short-video habits (office-life gulls, side eye, \"it's giving\", \"6 7\"). They are this library's own wording, not a ranked trend list.",
"- There are **no TV or film stills, creators' clips, brand characters or photos of real people** from viral memes. Those belong to their owners or show identifiable people.",
"- Slang dates quickly. Edit the caption lists in `tools/meme_make.py` and rebuild.",
"- Files are WebP and JPEG. Convert to GIF or MP4 for a platform that needs it.",
"\n## Moods\n\n| Mood | Items |\n|---|---|",t(f"| {k} | {v} |" for k,v in mood.most_common()),
"\n## Rebuild\n\n```bash\npython3 tools/meme_fetch.py work emoji.json   # emoji.json from npm emoji-datasource\npython3 tools/meme_make.py work fontcache isnet-general-use.onnx emoji.json fluent_assets_dir\npython3 tools/meme_docs.py\n```",
"The photo reactions are picked by number from a review sheet of that download, and the art reactions from a review sheet of the library, so a rebuild needs the same working files (`ph.json`, `art/sel.json`).\n"]
open(ROOT+"/MEME_PACK.md","w").write("\n".join(out))
who=collections.defaultdict(set)
for r in R:
    if r["license"]=="CC0 1.0" and r["source"].startswith("http"): who[r["author"]].add(r["source"])
open(M+"/CREDITS.md","w").write("# Credits\n\n## Required\n\n- Noto Emoji Animation by Google, licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Resized; frames reduced.\n- Fluent Emoji (c) Microsoft Corporation, MIT licence (`3d-stickers/LICENSE.txt`). White sticker border added.\n\n## Courtesy (CC0, no credit required)\n\n"+t(f"- {a}: "+", ".join(sorted(s)) for a,s in sorted(who.items()))+"\n")
open(M+"/3d-stickers/LICENSE.txt","w").write("""Fluent Emoji
MIT License

Copyright (c) Microsoft Corporation.

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
""")
print(len(R),dict(c))
