"""Captions (.srt) from word timings, split at sentence ends or every ~9 words; fixes known mishearings."""
import json, re, sys
FIX = [(r"\bsearch punch\b", "sarpanch"), (r"\bsurpunch('s)?\b", r"sarpanch\1"), (r"\bserpents?\b", "sarpanch"),
       (r"\bour women's sarpanch\b", "a woman sarpanch"), (r"\bwomen['’]s (name|sarpanch)\b", r"woman's \1"), (r"woman's sarpanch", "woman sarpanch"), (r"\bour woman sarpanch", "a woman sarpanch"),
       (r"\ba women['’]s\b", "a woman's"), (r"World Value Survey", "World Values Survey"), (r"real -world value server respondent", "real World Values Survey respondent"),
       (r"\bJAMA\b", "Gemma"), (r"\bGwen\b", "Qwen"), (r"\bhurls\b", "hearts"), (r"\bthe cash\b", "the catch"),
       (r"\bone point\b", "one pond"), (r"\bserial person\b", "real person"), (r"\boverslfish|overs fish\b", "overfish"),
       (r"\bAdd on\b", "At dawn,"), (r"\bwon't villages\b", "warns villagers"), (r"\banalyze\b", "and lets"),
       (r"\bwas the same village done\b", "watch the same village run on"), (r"(\d) \.(\d)", r"\1.\2")]
def ts(t): h, r = divmod(t, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")
words = json.load(open(sys.argv[1])); off = float(sys.argv[3]) if len(sys.argv) > 3 else 0
cues, cur = [], []
for w in words:
    cur.append(w)
    if w["w"].endswith((".", "?")) or len(cur) >= 9 or (w["w"].endswith(",") and len(cur) >= 6):
        cues.append(cur); cur = []
if cur: cues.append(cur)
out = []
for i, c in enumerate(cues, 1):
    txt = " ".join(x["w"] for x in c)
    for a, b in FIX: txt = re.sub(a, b, txt)
    out.append(f"{i}\n{ts(c[0]['s'] + off)} --> {ts(c[-1]['e'] + off + 0.25)}\n{txt}\n")
open(sys.argv[2], "w").write("\n".join(out))
