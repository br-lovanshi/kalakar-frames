"""Cut 4.5 s silent cinematic loops (no text) for the website -> public/media/clips/<slug>.mp4 + src/content/reels/<slug>.{md,jpg}"""
import json, subprocess
from pathlib import Path
SITE = Path(__file__).resolve().parents[2]
O = Path("D:/contentCreation/Claude/output")
ST = O / "kalakar-frames/abhivyakti/Abhivyakti_Cinematic_Stage_4K.mp4"
VB = O / "kalakar-frames/abhivyakti/Abhivyakti_Cinematic_Vibe_4K.mp4"
AR = O / "kalakar-frames/abhivyakti/Abhivyakti_Cinematic_Art_4K.mp4"
CI = O / "kalakar-frames/The_Great_Golden_Circus_v5_16x9.mp4"
MA = O / "kalakar-frames/reels/12_Cinematic_Marathon_Morning_NoText_4K.mp4"
SS = O / "sweetscoop/story/SweetScoop_OurStory_v10_16x9.mp4"
CLIPS = [  # slug, src, start, dur, title, category, project, featured
    ("kathakali", ST, 2.5, 4.5, "Kathakali on stage", "Events", "abhivyakti-festival", True),
    ("trapeze-flight", CI, 344.0, 4.5, "The flying trapeze", "Events", "great-golden-circus", True),
    ("sweet-scoop-bowl", SS, 393.0, 4.2, "Sweet Scoop: the signature bowl", "Brand story", "sweet-scoop", True),
    ("marathon-crowd", MA, 3.0, 4.5, "33,000 runners at sunrise", "Events", "adani-marathon", True),
    ("concert-lights", ST, 34.0, 4.5, "Concert under the lights", "Events", "abhivyakti-festival", True),
    ("acrobats-purple", CI, 260.0, 4.5, "Acrobats in violet light", "Events", "great-golden-circus", True),
    ("festival-gate", VB, 0.3, 4.2, "Festival night, the gates open", "Events", "abhivyakti-festival", True),
    ("sweet-scoop-making", SS, 61.8, 4.5, "Sweet Scoop: made in front of you", "Brand story", "sweet-scoop", True),
    ("rope-act", CI, 300.0, 4.5, "The rope act", "Events", "great-golden-circus", False),
    ("drummer", ST, 40.0, 4.5, "Live band", "Events", "abhivyakti-festival", False),
    ("art-trees", AR, 4.0, 4.0, "Art among the trees", "Events", "abhivyakti-festival", False),
    ("art-pyramid", AR, 46.0, 4.5, "Light installation", "Events", "abhivyakti-festival", False),
    ("marathon-runners", MA, 16.0, 4.5, "Race morning", "Events", "adani-marathon", False),
    ("sweet-scoop-night", SS, 412.0, 3.5, "Sweet Scoop: customers at night", "Brand story", "sweet-scoop", False),
]
out = SITE / "public/media/clips"; out.mkdir(parents=True, exist_ok=True)
cdir = SITE / "src/content/reels"
for old in cdir.glob("*"): old.unlink()
for i, (slug, src, t, d, title, cat, proj, feat) in enumerate(CLIPS):
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout.split()[0].split(",")[:2])
    vf = ("scale=1280:-2" if w > h else "scale=720:-2") + ":flags=lanczos,fps=30,format=yuv420p"
    mp4 = out / f"{slug}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t}", "-i", str(src), "-t", f"{d}", "-an", "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "25",
                    "-maxrate", "3500k", "-bufsize", "7000k", "-movflags", "+faststart", str(mp4)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.4", "-i", str(mp4), "-frames:v", "1", "-q:v", "3", str(cdir / f"{slug}.jpg")], check=True)
    fm = {"title": title, "video": f"/media/clips/{slug}.mp4", "poster": f"./{slug}.jpg", "category": cat, "project": proj, "duration": d, "credit": "", "featured": feat, "order": i}
    (cdir / f"{slug}.md").write_text("---\n" + "\n".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in fm.items()) + "\n---\n", encoding="utf-8")
    print(slug, round(mp4.stat().st_size / 1e6, 2), "MB", "landscape" if w > h else "portrait")
