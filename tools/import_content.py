"""One-time import of existing Kalakar Frames media into the site's content collections.
After this, new photos / reels / projects are added from the CMS at /admin (no code).
python -I tools/import_content.py [photos|reels|work|all]"""
import json, re, subprocess, sys
from pathlib import Path
import cv2

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parents[1]
OUT = ROOT / "output"
BS = OUT / "kalakar-frames/best-stills"
C = SITE / "src/content"
MEDIA = SITE / "public/media/reels"

PROJECTS = {  # slug: (title, client, place, category, type, year, summary)
    "sweet-scoop": ("Sweet Scoop", "Sweet Scoop", "Vastrapur, Ahmedabad", "Food & cafés", "client", 2026,
                    "Ice cream and multigrain waffles, made in front of the camera. Reels, a story film and a full Instagram + Google Maps refresh from one evening shoot."),
    "besan-bites": ("Besan Bites & More", "Besan Bites & More", "Thaltej, Ahmedabad", "Food & cafés", "client", 2026,
                    "A Gujarati farsan kitchen that moves fast. We slowed it down: dough, flame, toss, pinch, plate."),
    "london-crust": ("London Crust Pizza", "London Crust Pizza", "Vastrapur, Ahmedabad", "Food & cafés", "client", 2026,
                     "Red walls, pink booths, an old telephone and a very fast pizza cutter. Two reels and a photo story."),
    "sproute-cafe": ("Sproute Cafe", "Sproute Cafe", "Bodakdev, Ahmedabad", "Food & cafés", "sample", 2026,
                     "One evening in a bungalow cafe: 128 clips, four reels and a 46-second brand film."),
    "grand-bhagwati": ("The Grand Bhagwati", "The Grand Bhagwati", "SG Highway, Ahmedabad", "Hospitality", "concept", 2026,
                       "Lobby light, PERQ, Cafe Piano and long tables. A hotel walk-through shot like a film."),
    "fun-zone": ("Ballers fun zone", "Ballers", "Thaltej, Ahmedabad", "Play & retail", "concept", 2026,
                 "Bowling lanes, neon arcades and claw machines. Colour, speed and one more game."),
    "nexus-mall": ("Nexus mall in colour", "", "Ahmedabad", "City & travel", "personal", 2026,
                   "Same mall you walk through every week. We only changed where we stood."),
    "night-city": ("Ahmedabad after dark", "", "Ahmedabad", "City & travel", "personal", 2026,
                   "Same streets, different light. Filmed at night on a camera that fits in one hand."),
    "nature-and-rail": ("Nature & rail", "", "Gujarat", "City & travel", "personal", 2026,
                        "Fields, tracks and slow trains. Raw footage graded into calm, warm frames."),
    "boxpark-food-court": ("Boxpark food court nights", "", "Ahmedabad", "Food & cafés", "personal", 2026,
                           "A food court after sunset: garlands, kulhad chai and parathas made by hand."),
    "adani-marathon": ("Ahmedabad marathon documentary", "", "Ahmedabad", "Events", "personal", 2026,
                       "33,000 runners, one camera. A 9-minute documentary and a set of race-day reels."),
    "great-golden-circus": ("The Great Golden Circus", "", "Ahmedabad", "Events", "personal", 2026,
                            "Trapeze, aerial hoops and acrobats, filmed from under the net. A YouTube film and six reels."),
}
EXTRA_DIRS = {"fun-zone-machines": "fun-zone"}

R = OUT / "kalakar-frames/reels"
MK = "Music: Kevin MacLeod (incompetech.com), CC BY 4.0"
REELS = [  # file, slug, title, category, project, credit, featured
    (R / "KalakarFrames_Work_3_OneColourAtATime_9x16.mp4", "one-colour-at-a-time", "One colour at a time", "Brand", "fun-zone", "", True),
    (R / "KalakarFrames_Work_2_TheHands_9x16.mp4", "the-hands", "The hands behind the plate", "Food", "besan-bites", "", True),
    (R / "KalakarFrames_Work_1_EverythingIsRound_9x16.mp4", "everything-is-round", "Everything is round", "Brand", "london-crust", "", True),
    (R / "KalakarFrames_Work_6_KitchenMusic_9x16.mp4", "kitchen-music", "Kitchen music", "Food", "besan-bites", "", True),
    (R / "KalakarFrames_Work_5_NotOnlyFood_9x16.mp4", "not-only-food", "Not only food", "Brand", "", "", False),
    (R / "KalakarFrames_Work_4_ComeIn_9x16.mp4", "come-in", "Come in", "Hospitality", "grand-bhagwati", "", False),
    (R / "KalakarFrames_Ad_2_HowWeShoot_9x16.mp4", "how-we-shoot", "How we shoot", "Behind the scenes", "", "", True),
    (R / "KalakarFrames_Ad_3_OneEvening_9x16.mp4", "one-evening", "One evening, five videos", "Behind the scenes", "sproute-cafe", "", False),
    (R / "great-golden-circus/03_Aerial_Hoop_Colours.mp4", "aerial-hoop-colours", "Aerial hoop colours", "Events", "great-golden-circus", MK, True),
    (R / "great-golden-circus/02_Trapeze_Look_Up.mp4", "trapeze-look-up", "Trapeze, look up", "Events", "great-golden-circus", MK, False),
    (R / "great-golden-circus/04_BTS_to_Result.mp4", "circus-bts-to-result", "Circus: BTS to result", "Behind the scenes", "great-golden-circus", MK, False),
    (R / "12_Cinematic_Marathon_Morning_NoText_4K.mp4", "marathon-morning", "Marathon morning", "Events", "adani-marathon", MK, True),
    (R / "01_Crowd_33000_Runners_22s.mp4", "33000-runners", "33,000 runners", "Events", "adani-marathon", MK, False),
    (OUT / "boxpark/Boxpark_NightVibe_9x16.mp4", "boxpark-night", "Boxpark at night", "Food", "boxpark-food-court", MK, True),
    (OUT / "boxpark/ParathaValley_Making_9x16.mp4", "paratha-making", "Paratha, made by hand", "Food", "boxpark-food-court", MK, False),
]


def fm(d):
    out = ["---"]
    for k, v in d.items():
        if isinstance(v, list):
            out.append(f"{k}:" + ("" if v else " []"))
            out += [f"  - {json.dumps(x, ensure_ascii=False)}" for x in v]
        else:
            out.append(f"{k}: {json.dumps(v, ensure_ascii=False)}")
    return "\n".join(out + ["---", ""])


def pretty(stem):
    return re.sub(r"^\d+_", "", stem).replace("-", " ").replace("_", " ").strip().capitalize()


def photos():
    man = json.load(open(BS / "manifest.json", encoding="utf-8"))
    d = C / "photos"; d.mkdir(parents=True, exist_ok=True)
    n = 0
    for pdir in sorted(p for p in BS.iterdir() if p.is_dir()):
        proj = EXTRA_DIRS.get(pdir.name, pdir.name)
        alts = {Path(x["file"]).name: x.get("alt", "") for x in man.get(pdir.name, {}).get("photos", [])}
        src = sorted((pdir / "web").glob("*.jpg")) or sorted(pdir.glob("*.jpg"))
        for i, f in enumerate(src):
            slug = f"{pdir.name}-{f.stem}".lower().replace("_", "-")
            im = cv2.imread(str(f))
            h, w = im.shape[:2]
            s = 1600 / max(h, w)
            if s < 1:
                im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
            cv2.imwrite(str(d / f"{slug}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 86])
            alt = alts.get(f.name) or pretty(f.stem).lower()
            title = PROJECTS[proj][0]
            (d / f"{slug}.md").write_text(fm({"title": alt.capitalize(), "image": f"./{slug}.jpg", "alt": f"{alt}, {title}, {PROJECTS[proj][2]}",
                                              "project": proj, "featured": i < 2, "order": i}), encoding="utf-8")
            n += 1
    print("photos", n)


def reels():
    d = C / "reels"; d.mkdir(parents=True, exist_ok=True); MEDIA.mkdir(parents=True, exist_ok=True)
    for i, (src, slug, title, cat, proj, credit, feat) in enumerate(REELS):
        assert src.exists(), src
        mp4, poster = MEDIA / f"{slug}.mp4", d / f"{slug}.jpg"
        if not mp4.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-t", "60", "-vf", "scale='if(gt(iw,ih),1280,720)':-2:flags=lanczos,fps=30",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-maxrate", "2200k", "-bufsize", "4400k", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "112k", "-ac", "2", "-movflags", "+faststart", str(mp4)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.2", "-i", str(mp4), "-frames:v", "1", "-q:v", "3", str(poster)], check=True)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout)
        (d / f"{slug}.md").write_text(fm({"title": title, "video": f"/media/reels/{slug}.mp4", "poster": f"./{slug}.jpg", "category": cat,
                                          "project": proj, "duration": round(dur, 1), "credit": credit, "featured": feat, "order": i}), encoding="utf-8")
        print(slug, round(mp4.stat().st_size / 1e6, 2), "MB")


def work():
    d = C / "work"; d.mkdir(parents=True, exist_ok=True)
    ph = C / "photos"
    for i, (slug, (title, client, place, cat, typ, year, summary)) in enumerate(PROJECTS.items()):
        imgs = sorted(ph.glob(f"{slug}-*.jpg")) + (sorted(ph.glob("fun-zone-machines-*.jpg")) if slug == "fun-zone" else [])
        reels = [r[1] for r in REELS if r[4] == slug]
        cover = f"../photos/{imgs[0].name}" if imgs else f"../reels/{reels[0]}.jpg"
        body = summary + "\n\n## What we made\n\n" + ("- Reels for Instagram\n" if reels else "") + ("- A photo story\n" if imgs else "") + "- Colour grading and sound design\n"
        (d / f"{slug}.md").write_text(fm({"title": title, "client": client, "location": place, "category": cat, "type": typ, "year": year,
                                          "summary": summary, "cover": cover, "featured": typ in ("client", "sample") or slug in ("great-golden-circus", "adani-marathon"),
                                          "order": i}) + body, encoding="utf-8")
    print("work", len(PROJECTS))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("photos", "all"): photos()
    if what in ("reels", "all"): reels()
    if what in ("work", "all"): work()
