"""
AutoEdit web app.
  Tab 1 "Make it for me": upload photos & videos, pick a style, press the button.
  Tab 2 "Edit it myself": change the shots, order, lengths, speed, transitions, text and subtitles,
                          add more clips, then re-make the video.
  Tab 3 "Sort my photos": tidies your phone's photos into trip and month folders, then makes a vlog
                          from any folder with one click.
Start it with the START file for your computer, or:  python app.py
It opens in your web browser at http://127.0.0.1:7860 (runs only on your computer).
"""
import datetime as dt
import json
import re
import os
import shutil
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")  # fully offline, no tracking
import gradio as gr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import autoedit
import timeline  # noqa: E402
import sorter  # noqa: E402

OUT = HERE / "output"
PROJECTS = OUT / "projects"
STYLE_CHOICES = [("Auto (let it decide)", "auto")] + [
    (f"{k.capitalize()}: {v['desc']}", k) for k, v in autoedit.STYLES.items()]
STYLE_ONLY = [(f"{k.capitalize()}", k) for k in autoedit.STYLES]
STYLE_EMOJI = {"auto": "✨", "vlog": "🎥", "travel": "✈️", "cinematic": "🎬", "film": "🎞️", "reels": "📱",
               "chill": "🌿", "velocity": "⚡", "clean": "🤍", "cozy": "☕", "spooky": "🎃", "throwback": "📼",
               "y2k": "💿", "moody": "🌧️", "dreamy": "🌸", "festive": "🎄", "colourpop": "🌹", "neon": "🌃", "documentary": "📹", "cobalt": "💙"}
def style_buttons():
    mine = [k for k, v in autoedit.STYLES.items() if v.get("ref_q") is not None]
    std = [k for k in autoedit.STYLES if k not in mine and k != "reels"]
    return [(f"{STYLE_EMOJI.get(k, '🎨')} {'Short reel' if k == 'reels' else k.capitalize()}", k)
            for k in ["auto", "reels"] + std] + [(f"🪄 {k.replace('-', ' ').title()}", k) for k in mine]


STYLE_BUTTONS = style_buttons()


TEXT_LOOK_CHOICES = [("⬜ Pill", "pill"), ("🅰️ Bold outline", "bold outline"), ("🟪 Colour box", "colour box"),
                     ("💡 Neon", "neon"), ("✍️ Handwriting", "handwriting"), ("🌑 Shadow", "shadow")]


SONGS_DIR = HERE / "music" / "My songs"


def song_choices():
    """Every song you've used before (saved in music/My songs) plus anything in the music folder."""
    folder = HERE / "music"
    files = sorted((f for f in folder.rglob("*") if f.suffix.lower() in autoedit.AUDIO_EXT), key=lambda f: f.stem.lower()) \
        if folder.exists() else []
    return [("🎼 New music for my video", "")] + [(f"🎵 {f.stem}", str(f)) for f in files]


def pick_song(path):
    return path or None


def save_song(f):
    """Keep every song you upload, so next time you can just pick it."""
    src = file_path(f)
    if not src:
        return gr.update()
    SONGS_DIR.mkdir(parents=True, exist_ok=True)
    dst = SONGS_DIR / Path(src).name
    if not dst.exists():
        shutil.copy(src, dst)
    return gr.update(choices=song_choices(), value=str(dst))


def refresh_songs():
    return gr.update(choices=song_choices()), gr.update(choices=song_choices())


def learn(ref, name, use_song, progress=gr.Progress()):
    """Copy the style of a video she likes into a new style."""
    src = file_path(ref)
    if not src:
        raise gr.Error("Upload the video whose style you like first.")
    progress(0.2, desc="Watching your reference video")
    log_lines = []
    try:
        slug, st = autoedit.learn_style(src, (name or "").strip() or None, log=log_lines.append)
    except Exception as e:
        raise fail(e, log_lines)
    choices = style_buttons()
    song_upd, music_upd = gr.update(), gr.update()
    msg = (f"**Learned!** New style **🪄 {slug.replace('-', ' ').title()}** is picked for you: "
           f"{st['desc'].split(': ', 1)[-1]}. Add your own videos above and press **Make my video**.")
    if use_song and st.get("ref_song") and Path(st["ref_song"]).exists():
        SONGS_DIR.mkdir(parents=True, exist_ok=True)
        dst = SONGS_DIR / f"{slug.replace('-', ' ').title()} (song).m4a"
        shutil.copy(st["ref_song"], dst)
        song_upd = gr.update(choices=song_choices(), value=str(dst))
        music_upd = str(dst)
        msg += " Its song is picked too."
    return (gr.update(choices=choices, value=slug), style_help(slug), msg, music_upd, song_upd,
            gr.update(choices=choices[1:]), gr.update(choices=choices))


def style_help(k):
    if k == "auto":
        return "*Auto: AutoEdit picks the style that suits your shots.*"
    st = autoedit.STYLES.get(k)
    return f"*{st['desc']}*" if st else ""
ASPECT_CHOICES = [("Default for style", "default"), ("16:9 YouTube / TV", "16:9"),
                  ("9:16 TikTok / Reels / Shorts", "9:16"), ("1:1 Square", "1:1"), ("4:5 Instagram post", "4:5")]
MOOD_CHOICES = [("Match the style", "default")] + [(m.capitalize(), m) for m in autoedit.music_gen.MOODS]
MOOD_EMOJI = {"default": "✨", "upbeat": "🕺", "happy": "😊", "chill": "🌿", "cinematic": "🎬", "emotional": "🥹",
              "cozy": "☕", "spooky": "🎃", "dreamy": "🌸", "festive": "🎄", "neon": "🌃"}
MOOD_BUTTONS = [("✨ Match the style", "default")] + [(f"{MOOD_EMOJI.get(v, '🎵')} {lab} music", v)
                                                     for lab, v in MOOD_CHOICES[1:]]


def mood_picked(plan, mood):
    """Picking a mood means: new music in that mood (instead of a song), and the preview plays it."""
    if plan:
        if mood and mood != "default":
            plan["mood"] = mood
        plan["music"] = None
        save_plan(plan)
        return plan, timeline_html(plan), None, None
    return plan, gr.update(), None, None
LANG_CHOICES = [("Auto-detect", ""), ("English", "en"), ("Chinese 中文", "zh"), ("Malay", "ms"),
                ("Cantonese 粵語", "yue"), ("Japanese 日本語", "ja"), ("Korean 한국어", "ko"),
                ("Indonesian", "id"), ("Thai", "th"), ("Vietnamese", "vi"), ("Tamil", "ta"),
                ("Hindi", "hi"), ("Spanish", "es"), ("French", "fr")]
QUALITY = {"720p (faster)": 720, "1080p Full HD": 1080, "4K (slow)": 2160}
SHOT_HEADERS = ["ID", "Order", "Keep", "File", "Type", "Start at (s)", "Length (s)", "Speed",
                "Transition in", "Effect", "Text on screen", "AI saw"]
SUB_HEADERS = ["Shot ID", "From (s into shot)", "To (s into shot)", "Subtitle"]
TRANSITIONS_HELP = ("**Transition in** can be `auto` or one of: " +
                    ", ".join(f"`{t}`" for t in autoedit.XFADE_TRANSITIONS) +
                    ".\n\n**Effect** can be: " + ", ".join(f"`{e}`" for e in autoedit.EFFECTS) +
                    ".\n\n**Speed**: 1 = normal, 0.5 = slow motion, 2 = fast.")


def new_project_dir():
    PROJECTS.mkdir(parents=True, exist_ok=True)
    olds = sorted(p for p in PROJECTS.iterdir() if p.is_dir())
    for p in olds[:-15]:  # keep the 15 most recent projects' media
        shutil.rmtree(p, ignore_errors=True)
    d = PROJECTS / dt.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    (d / "media").mkdir(parents=True)
    return d


def copy_in(files, folder):
    out = []
    for f in files or []:
        src = Path(f if isinstance(f, str) else f.name)
        dst = folder / src.name
        k = 1
        while dst.exists():
            dst = folder / f"{src.stem}_{k}{src.suffix}"
            k += 1
        shutil.copy(src, dst)
        out.append(dst)
    return out


def fail(e, log_lines=None):
    """Save the full details for help, and show a short, readable message."""
    import traceback
    err = OUT / "last-error.txt"
    try:
        OUT.mkdir(exist_ok=True)
        err.write_text(dt.datetime.now().isoformat() + "\n\n" + "\n".join(log_lines or []) + "\n\n" +
                       traceback.format_exc(), encoding="utf-8")
    except Exception:
        pass
    short = str(e).strip().splitlines()
    short = short[0] if short else e.__class__.__name__
    return gr.Error(f"Something went wrong: {short}. The details are saved in the file "
                    f"output\\last-error.txt. Send me that file and I can fix it.", duration=None)


def file_path(f):
    if not f:
        return None
    return f if isinstance(f, str) else getattr(f, "name", None)


# ------------------------------------------------------------------ plan <-> tables
def thumbs_for(plan):
    """Small picture of every shot, for the gallery."""
    m = thumb_map(plan)
    return [(m[i], f"ID {i} · {Path(sh['path']).name}" + ("" if sh.get("keep", True) else " (removed)"))
            for i, sh in enumerate(plan["shots"]) if i in m]


def thumb_map(plan):
    """{shot index: small picture of the shot}"""
    tdir = Path(plan["_dir"]) / "thumbs"
    tdir.mkdir(exist_ok=True)
    items = {}
    for i, sh in enumerate(plan["shots"]):
        t = tdir / f"{i}_{int(float(sh['start']) * 10)}.jpg"
        if not t.exists():
            try:
                if sh["kind"] == "photo":
                    from PIL import Image, ImageOps
                    with Image.open(sh["path"]) as im:
                        im = ImageOps.exif_transpose(im).convert("RGB")
                        im.thumbnail((320, 320))
                        im.save(t, quality=85)
                else:
                    subprocess.run([autoedit.FFMPEG, "-y", "-v", "error", "-ss", f"{float(sh['start']) + 0.3:.2f}",
                                    "-i", sh["path"], "-frames:v", "1", "-vf", "scale=320:-2", str(t)],
                                   capture_output=True)
            except Exception:
                pass
        if t.exists():
            items[i] = str(t)
    return items


def timeline_html(plan):
    if not plan or not plan.get("shots") or not plan.get("_dir"):
        return timeline.render(None, {}, [], [])
    return timeline.render(plan, thumb_map(plan), autoedit.EFFECTS, autoedit.XFADE_TRANSITIONS,
                           autoedit.TEXT_LOOKS, autoedit.TEXT_POSITIONS, autoedit.TEXT_SIZES, preview_info(plan))


_MUSIC_JOBS = set()


def preview_music(plan):
    """The song for the ▶ preview: your song, or the same new music Re-make would compose (made once, in the background)."""
    m = plan.get("music")
    if m and Path(m).exists():
        return m
    st = autoedit.STYLES.get(plan.get("style"), autoedit.STYLES["vlog"])
    mood, seed = plan.get("mood") or st["mood"], plan.get("seed", 0)
    total = sum(float(sh.get("dur", 3)) for sh in plan["shots"] if sh.get("keep", True))
    secs = int(max(60, total * 1.3) // 30 + 1) * 30
    out = Path(plan["_dir"]) / f"preview-music-{autoedit._slug(str(mood))}-{seed}-{secs}.wav"
    if out.exists():
        return str(out)
    if str(out) not in _MUSIC_JOBS:
        _MUSIC_JOBS.add(str(out))

        def job():
            try:
                data, sr, _, _ = autoedit.music_gen.generate(secs, mood, seed=seed)
                tmp = out.with_suffix(".tmp.wav")
                autoedit.music_gen.write_wav(tmp, data, sr)
                tmp.replace(out)
            except Exception:
                pass
        import threading
        threading.Thread(target=job, daemon=True).start()
    return str(out)  # ready in a few seconds


def preview_info(plan):
    st = autoedit.STYLES.get(plan.get("style"), autoedit.STYLES["vlog"])
    w, h = autoedit.out_size(plan.get("aspect") or st["aspect"], 360)
    return dict(w=w, h=h, music=preview_music(plan), music_volume=float(plan.get("music_volume", st["music"])),
                mute=bool(plan.get("mute")), text_look=plan.get("text_look") or "pill",
                text_color=plan.get("text_color") or "", text_pos=plan.get("text_pos") or "top",
                text_size=plan.get("text_size") or "medium")


def timeline_changed(plan, data):
    if not plan:
        return gr.update(), gr.update()
    plan = timeline.apply(plan, data)
    save_plan(plan)
    return plan, plan_to_tables(plan)[0]


def table_changed(plan, shot_table, sub_table):
    if not plan:
        return gr.update()
    return timeline_html(tables_to_plan(plan, shot_table, sub_table))


def plan_to_tables(plan):
    rows, subs = [], []
    for i, sh in enumerate(plan["shots"]):
        rows.append([i, sh.get("order", i + 1), bool(sh.get("keep", True)), Path(sh["path"]).name, sh["kind"],
                     round(float(sh.get("start", 0)), 2), round(float(sh.get("dur", 3)), 2),
                     float(sh.get("speed", 1.0)), sh.get("transition", "auto"), sh.get("effect", "none"),
                     sh.get("text", ""),
                     sh.get("label", "")])
        for l in sh.get("subs") or []:
            subs.append([i, round(float(l["start"]) - float(sh.get("start", 0)), 2),
                         round(float(l["end"]) - float(sh.get("start", 0)), 2), l["text"]])
    return rows, subs


def _rows(table):
    if table is None:
        return []
    if hasattr(table, "values"):  # pandas DataFrame
        return table.values.tolist()
    if isinstance(table, dict) and "data" in table:
        return table["data"]
    return list(table)


def _num(v, default):
    try:
        if v is None or v == "":
            return default
        return float(v)
    except (TypeError, ValueError):
        return default


def _bool(v):
    if isinstance(v, str):
        return v.strip().lower() in ("true", "1", "yes", "y", "✓")
    return bool(v)


def tables_to_plan(plan, shot_table, sub_table):
    shots = plan["shots"]
    old_start = [float(sh.get("start", 0)) for sh in shots]
    # subtitles first (their times are "seconds into the shot" as it was shown)
    new_subs = {i: [] for i in range(len(shots))}
    for r in _rows(sub_table):
        if len(r) < 4:
            continue
        i = int(_num(r[0], -1))
        if i not in new_subs or not str(r[3] or "").strip():
            continue
        a, b = _num(r[1], 0), _num(r[2], 0)
        if b <= a:
            b = a + 1.5
        new_subs[i].append(dict(start=old_start[i] + a, end=old_start[i] + b, text=str(r[3]).strip()))
    for i, sh in enumerate(shots):
        if sh["kind"] == "video":
            sh["subs"] = sorted(new_subs[i], key=lambda x: x["start"])
    for r in _rows(shot_table):
        if len(r) < 11:
            continue
        i = int(_num(r[0], -1))
        if not 0 <= i < len(shots):
            continue
        sh = shots[i]
        sh["order"] = _num(r[1], sh.get("order", i + 1))
        sh["keep"] = _bool(r[2])
        sh["start"] = max(0.0, _num(r[5], sh.get("start", 0))) if sh["kind"] == "video" else 0.0
        sh["dur"] = max(0.8, _num(r[6], sh.get("dur", 3)))
        sh["speed"] = min(4.0, max(0.25, _num(r[7], 1.0)))
        t = str(r[8] or "auto").strip().lower()
        sh["transition"] = t if t in autoedit.XFADE_TRANSITIONS else "auto"
        e = str(r[9] or "none").strip().lower()
        sh["effect"] = e if e in autoedit.EFFECTS else "none"
        sh["text"] = str(r[10] or "")
    return plan


def shot_from_file(path, order):
    path = Path(path)
    ext = path.suffix.lower()
    if ext in autoedit.PHOTO_EXT:
        meta = autoedit.analyse_photo(path)
        return dict(order=order, keep=True, kind="photo", path=str(path), start=0.0, dur=3.0, speed=1.0,
                    transition="auto", effect="none", text="", label="", speech=False, shaky=False,
                    face_x=meta["face_x"], face_y=meta["face_y"])
    if ext in autoedit.VIDEO_EXT:
        info = autoedit.probe(path)
        if not info["video"]:
            return None
        return dict(order=order, keep=True, kind="video", path=str(path), start=0.0,
                    dur=round(min(info["duration"], 8.0), 2), speed=1.0, transition="auto", effect="none", text="",
                    label="",
                    speech=False, shaky=False, face_x=None,
                    info=dict(w=info["w"], h=info["h"], audio=info["audio"], hdr=info["hdr"],
                              duration=info["duration"]))
    return None


def save_plan(plan):
    p = Path(plan["_dir"]) / "project.autoedit.json"
    p.write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
    return str(p)


def edit_outputs(plan, msg=""):
    rows, subs = plan_to_tables(plan)
    return (plan, rows, subs, thumbs_for(plan), plan.get("style"), plan.get("title", ""),
            int(round(float(plan.get("music_volume", 0.4)) * 100)), plan.get("mood") or "default", msg,
            timeline_html(plan), bool(plan.get("mute")), plan.get("text_look") or "pill",
            plan.get("text_color") or autoedit.TEXT_LOOKS.get(plan.get("text_look") or "pill")[1],
            plan.get("text_pos") or "top", plan.get("sub_look") or "auto", plan.get("sub_color") or "#ffffff")


CAPTION_CHOICES = {"中文 + English mix": "mix", "中文": "zh", "English": "en", "Off": "off"}


# ------------------------------------------------------------------ actions
def make(files, style, focus, smart, aspect, length, title, subtitle_text, music_file, mood, subs, lang, translate,
         quality, music_volume, captions="mix", mute=False, progress=gr.Progress()):
    if not files:
        raise gr.Error("Please add some photos or videos first.")
    pdir = new_project_dir()
    copy_in(files, pdir / "media")
    music = copy_in([file_path(music_file)], pdir) if music_file else []
    log_lines = []
    try:
        summary = autoedit.make_video(
            [str(pdir / "media")], style=style, aspect=None if aspect == "default" else aspect,
            length=length or None, title=title or None, subtitle_text=subtitle_text or None,
            music=str(music[0]) if music else None,
            mood=None if mood == "default" else mood, subtitles=subs, sub_language=lang or None,
            translate=translate, resolution=QUALITY[quality], music_volume=music_volume / 100.0,
            progress=lambda frac, msg: progress(frac, desc=msg), log=log_lines.append,
            smart=smart, focus=focus or None, captions=CAPTION_CHOICES.get(captions, "mix"), mute=bool(mute))
    except Exception as e:
        raise fail(e, log_lines)
    plan = autoedit.load_plan(summary["plan"])
    plan.update(_dir=str(pdir), inputs=[str(pdir / "media")], smart=smart, focus=focus or None, length=length or None,
                captions=CAPTION_CHOICES.get(captions, "mix"))
    save_plan(plan)
    info = (f"**Done!** {summary['duration']}s · {summary['shots']} shots · style *{summary['style']}* · "
            f"music: {summary['music']} · {summary['subtitles']} subtitle lines"
            + (f" ({summary['language']})" if summary.get("language") else "")
            + f"\n\nSaved to `{summary['output']}`\n\nWant to change something? Open the **✂️ Edit** tab.")
    downloads = [summary["output"]] + ([summary["srt"]] if summary["srt"] else [])
    return (summary["output"], downloads, info, "\n".join(log_lines)) + edit_outputs(plan, "Loaded your video. Change anything below, then press **Re-make video**.")


def set_text_looks(plan, tlook, tcolor, tpos, slook, scolor):
    if tlook:
        plan["text_look"] = tlook
    if tcolor:
        plan["text_color"] = tcolor
    if tpos:
        plan["text_pos"] = tpos
    if slook:
        plan["sub_look"] = slook if slook != "auto" else None
    if scolor:
        plan["sub_color"] = scolor


def remake(plan, shot_table, sub_table, style, title, music_volume, mood, music_file, mute=None,
           tlook=None, tcolor=None, tpos=None, slook=None, scolor=None, progress=gr.Progress()):
    if not plan:
        raise gr.Error("Make a video first (tab 1), add clips below, or open a saved project.")
    if shot_table is not None:
        plan = tables_to_plan(plan, shot_table, sub_table)
    if style and style != plan.get("style"):
        plan.pop("grade", None)  # colours matched to an old reference style no longer apply
    plan["style"] = style or plan["style"]
    plan["title"] = title or ""
    plan["music_volume"] = music_volume / 100.0
    if mute is not None:
        plan["mute"] = bool(mute)
    set_text_looks(plan, tlook, tcolor, tpos, slook, scolor)
    if mood and mood != "default":
        plan["mood"] = mood
    if music_file:
        plan["music"] = str(copy_in([file_path(music_file)], Path(plan["_dir"]))[0])
    elif mood and mood != "default":
        plan["music"] = None  # a new mood means a newly composed track
    save_plan(plan)
    log_lines = []
    try:
        summary = autoedit.render_plan(plan, progress=lambda frac, msg: progress(frac, desc=msg),
                                       log=log_lines.append)
    except Exception as e:
        raise fail(e, log_lines)
    downloads = [summary["output"]] + ([summary["srt"]] if summary["srt"] else [])
    msg = (f"**Re-made!** {summary['duration']}s · {summary['shots']} shots. Saved to `{summary['output']}`. "
           "Keep editing and press Re-make again any time.")
    return (summary["output"], downloads) + edit_outputs(plan, msg)


def lively(plan, shot_table, sub_table, style, title, music_volume, mood, music_file, mute=None,
           tlook=None, tcolor=None, tpos=None, slook=None, scolor=None, progress=gr.Progress()):
    if not plan:
        raise gr.Error("Make a video first, or add some clips.")
    plan = autoedit.make_lively(tables_to_plan(plan, shot_table, sub_table))
    return remake(plan, None, None, style, title, int(plan["music_volume"] * 100),
                  plan.get("mood") or mood, music_file, mute, tlook, tcolor, tpos, slook, scolor, progress)


def add_clips(plan, shot_table, sub_table, files):
    if not files:
        raise gr.Error("Choose the photos or videos to add first.")
    if not plan:
        pdir = new_project_dir()
        plan = dict(version=1, style="vlog", aspect=None, resolution=1080, mood=None, music=None, music_volume=0.4,
                    title="", subtitle_text="", subtitles=True, language=None, seed=1, shots=[], _dir=str(pdir))
    else:
        plan = tables_to_plan(plan, shot_table, sub_table)
    media = Path(plan["_dir"]) / "media"
    media.mkdir(exist_ok=True)
    order = max([float(s.get("order", 0)) for s in plan["shots"]] + [0])
    added = 0
    new_ids = []
    for p in copy_in(files, media):
        sh = shot_from_file(p, order + 1)
        if sh:
            order += 1
            new_ids.append(len(plan["shots"]))
            plan["shots"].append(sh)
            added += 1
    sort_by_date(plan, new_ids)
    save_plan(plan)
    return edit_outputs(plan, f"Added {added} clip(s) in date order. Drag them in the timeline to move them.")


def sort_by_date(plan, new_ids=None):
    """Slot new shots into the timeline by the date they were taken, keeping your own order for the rest."""
    shots = plan["shots"]
    for sh in shots:
        if not sh.get("time"):
            when, _ = autoedit.media_time_gps(sh["path"])
            if when is not None:
                sh["time"] = (when + dt.timedelta(seconds=float(sh.get("start", 0)))).isoformat(timespec="seconds")
    new_ids = set(new_ids if new_ids is not None else [])
    kept = sorted([i for i, sh in enumerate(shots) if sh.get("keep", True) and i not in new_ids],
                  key=lambda i: float(shots[i].get("order", i + 1)))
    for j in sorted(new_ids, key=lambda i: shots[i].get("time") or "9999"):
        t = shots[j].get("time")
        pos = len(kept)
        if t:
            pos = next((k for k, i in enumerate(kept) if (shots[i].get("time") or "") > t), len(kept))
        kept.insert(pos, j)
    for k, i in enumerate(kept):
        shots[i]["order"] = k + 1


def blend(plan, shot_table, sub_table, files, style, title, music_volume, mood, music_file, mute=None,
          tlook=None, tcolor=None, tpos=None, slook=None, scolor=None, progress=gr.Progress()):
    """Mix new photos/videos in with everything from before and let AutoEdit edit it all again."""
    if not plan:
        raise gr.Error("Make a video first, or open a saved project.")
    if not files:
        raise gr.Error("Choose the new photos or videos in the **Add more photos / videos** box first.")
    pdir = Path(plan.get("_dir") or new_project_dir())
    media = pdir / "media"
    media.mkdir(parents=True, exist_ok=True)
    copy_in(files, media)
    inputs, seen = [], set()
    for x in (plan.get("inputs") or []) + [str(media)]:
        if Path(x).exists() and x not in seen:
            seen.add(x)
            inputs.append(x)
    for sh in plan.get("shots", []):  # older projects: also the clips the video used
        p = Path(sh["path"])
        if p.exists() and not any(str(p).startswith(i) for i in inputs) and str(p) not in seen:
            seen.add(str(p))
            inputs.append(str(p))
    music = plan.get("music") if not (mood and mood != "default") else None
    if music_file:
        music = str(copy_in([file_path(music_file)], pdir)[0])
    log_lines = []
    try:
        summary = autoedit.make_video(
            inputs, style=style or plan.get("style") or "auto", aspect=plan.get("aspect"),
            length=plan.get("length"), title=title or None, subtitle_text=plan.get("subtitle_text") or None,
            music=music if music and Path(music).exists() else None,
            mood=None if not mood or mood == "default" else mood, subtitles=plan.get("subtitles", True),
            resolution=int(plan.get("resolution", 1080)), music_volume=music_volume / 100.0,
            progress=lambda frac, msg: progress(frac, desc=msg), log=log_lines.append,
            smart=plan.get("smart", True), focus=plan.get("focus"), captions=plan.get("captions", "mix"),
            mute=bool(plan.get("mute") if mute is None else mute))
    except Exception as e:
        raise fail(e, log_lines)
    new = autoedit.load_plan(summary["plan"])
    new.update(_dir=str(pdir), inputs=inputs, smart=plan.get("smart", True), focus=plan.get("focus"),
               length=plan.get("length"), captions=plan.get("captions", "mix"))
    for k in ("text_look", "text_color", "text_pos", "sub_look", "sub_color"):
        if plan.get(k):
            new[k] = plan[k]
    set_text_looks(new, tlook, tcolor, tpos, slook, scolor)
    save_plan(new)
    downloads = [summary["output"]] + ([summary["srt"]] if summary["srt"] else [])
    msg = (f"**Blended in and re-edited!** {summary['duration']}s · {summary['shots']} shots. "
           f"Saved to `{summary['output']}`. You can still change anything below.")
    return (summary["output"], downloads) + edit_outputs(new, msg)


def open_project(f):
    path = file_path(f)
    if not path:
        raise gr.Error("Choose a .autoedit.json project file.")
    plan = autoedit.load_plan(path)
    if not plan.get("_dir") or not Path(plan["_dir"]).exists():
        pdir = new_project_dir()
        plan["_dir"] = str(pdir)
    missing = [s for s in plan["shots"] if not Path(s["path"]).exists()]
    save_plan(plan)
    msg = "Project opened." + (f" {len(missing)} clip(s) can't be found on this computer and will be skipped."
                               if missing else "")
    return edit_outputs(plan, msg)


# ------------------------------------------------------------------ sort my photos
def _clean_path(t):
    return (t or "").strip().strip('"').strip()


def album_choices(lib):
    out = []
    for a in sorter.albums(lib):
        media = sorter.album_media(a["path"])
        if not media:
            continue
        n_vid = sum(p.suffix.lower() in sorter.VIDEO_EXT for p in media)
        n_pic = len(media) - n_vid
        out.append((f"{a['name']}  ({n_pic} photo{'s' * (n_pic != 1)}, {n_vid} video{'s' * (n_vid != 1)})",
                    a["path"]))
    return out


def _album_update(lib, keep=None):
    ch = album_choices(lib)
    vals = [v for _, v in ch]
    return gr.update(choices=ch, value=keep if keep in vals else (vals[0] if vals else None))


def sort_now(sources_text, library, home, auto, extra, album_name, progress=gr.Progress()):
    sources = [_clean_path(l) for l in (sources_text or "").splitlines() if _clean_path(l)]
    lib = _clean_path(library) or sorter.default_settings()["library"]
    sorter.save_settings({"sources": sources, "library": lib, "home": (home or "").strip(), "auto": bool(auto)})
    extra_files = [file_path(f) for f in (extra or []) if file_path(f)]
    if not sources and not extra_files:
        raise gr.Error("Add a folder to sort from, or drop some photos in the box.")
    try:
        r = sorter.sort_photos(sources, lib, home, progress=lambda f, m: progress(f, desc=m),
                               extra_files=extra_files, album_name=album_name or "")
    except Exception as e:
        raise gr.Error(f"Sorting stopped: {e}")
    return sorter.summary_text(r), _album_update(lib), None


def auto_sort(current):
    s = sorter.load_settings()
    msg = gr.update()
    if s.get("auto") and s.get("sources"):
        r = sorter.sort_photos(s["sources"], s["library"], s.get("home", ""), log=lambda m: None)
        if not r.get("busy") and r.get("new"):
            msg = "Sorted automatically just now.\n\n" + sorter.summary_text(r)
    return msg, _album_update(s["library"], current)


def open_album(folder):
    folder = folder or sorter.load_settings()["library"]
    if not Path(folder).exists():
        raise gr.Error("That folder doesn't exist yet. Press Sort now first.")
    try:
        if os.name == "nt":
            os.startfile(folder)  # noqa
        else:
            subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", folder])
    except Exception as e:
        raise gr.Error(f"Couldn't open the folder: {e}")


def make_album(folder, style, focus, smart, quality, progress=gr.Progress()):
    if not folder or not Path(folder).exists():
        raise gr.Error("Pick an album first.")
    name = Path(folder).name
    m = re.match(r"^(.*?)\s+([\d][\d.\-]*\d)$", name)
    title, sub = (m[1], m[2]) if m else (name, None)
    pdir = new_project_dir()
    log_lines = []
    try:
        summary = autoedit.make_video(
            [folder], style=style, title=title, subtitle_text=sub, resolution=QUALITY[quality],
            progress=lambda frac, msg: progress(frac, desc=msg), log=log_lines.append,
            smart=smart, focus=focus or None)
    except Exception as e:
        raise fail(e, log_lines)
    plan = autoedit.load_plan(summary["plan"])
    plan.update(_dir=str(pdir), inputs=[folder], smart=smart, focus=focus or None)
    save_plan(plan)
    info = (f"**Done!** {summary['duration']}s · {summary['shots']} shots · style *{summary['style']}*\n\n"
            f"Saved to `{summary['output']}`\n\nWant to change something? Open the **✂️ Edit** tab.")
    downloads = [summary["output"]] + ([summary["srt"]] if summary["srt"] else [])
    return (summary["output"], downloads, info) + edit_outputs(
        plan, f"Loaded your **{name}** vlog. Change anything below, then press **Re-make video**.")


# ------------------------------------------------------------------ use it from the phone (home Wi-Fi)
PHONE = OUT / "phone-access.json"
PHONE_LIVE = False


def phone_settings():
    try:
        return json.loads(PHONE.read_text(encoding="utf-8"))
    except Exception:
        return {"enabled": False, "password": ""}


def lan_ip():
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))  # sends nothing; just finds this computer's Wi-Fi address
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return socket.gethostbyname(socket.gethostname())


def phone_view(request: gr.Request = None):
    s = phone_settings()
    if not PHONE_LIVE:
        msg = ("Switched on. **Close the black window and open AutoEdit again** to start it."
               if s.get("enabled") else "Off. Tick the box, choose a password and press Save.")
        return msg, gr.update(value=None, visible=False)
    port = 7860
    try:
        port = int((request.headers.get("host") or "").rsplit(":", 1)[1])
    except Exception:
        pass
    url = f"http://{lan_ip()}:{port}"
    msg = (f"**On.** On your phone, connect to the **same Wi-Fi** as this laptop, then scan the code with the "
           f"camera or open **{url}**. Log in with username **me** and your password. "
           "Keep the laptop on and AutoEdit open.")
    try:
        import qrcode
        img = qrcode.make(url).get_image().convert("RGB")
        return msg, gr.update(value=img, visible=True)
    except Exception:
        return msg, gr.update(value=None, visible=False)


def phone_save(enabled, password, request: gr.Request = None):
    password = (password or "").strip()
    if enabled and len(password) < 4:
        raise gr.Error("Choose a password with at least 4 letters or numbers.")
    old = phone_settings()
    PHONE.parent.mkdir(parents=True, exist_ok=True)
    PHONE.write_text(json.dumps({"enabled": bool(enabled), "password": password or old.get("password", "")}),
                     encoding="utf-8")
    msg, qr = phone_view(request)
    if bool(enabled) != PHONE_LIVE or (enabled and password and password != old.get("password")):
        msg = "Saved. **Close the black window and open AutoEdit again** to apply it."
        qr = gr.update(value=None, visible=False)
    return msg, qr, ""


SORT_HELP = """
**Get your phone's photos onto this computer (Android):**
- **Automatic:** install **OneDrive** on your phone → tap your picture → **Settings → Camera backup** → turn it on,
  then tap **Back up device folders** and tick **WhatsApp Images**, **WhatsApp Video**, **Screenshots** and any
  others. Sign in to OneDrive on this computer with the same account. New photos then arrive by themselves
  and get sorted every time AutoEdit opens (and every 15 minutes while it's open).
- **With a cable:** plug the phone in, choose **File transfer** on the phone, then open the **Photos** app on
  this computer → **Import**. Or drop photos into the box on this page.

Free OneDrive holds 5 GB. When it's full, the tidy copies here are safe, so you can clear out OneDrive's
Camera Roll online to make room.

Your originals are never moved or deleted; the sorter only makes tidy copies. Rename any folder as you like:
new photos from the same trip still go into it.
"""



THEME = gr.themes.Soft(primary_hue="fuchsia", secondary_hue="cyan", neutral_hue="slate", radius_size="lg",
                       font=["Poppins", "Segoe UI", "system-ui", "sans-serif"])

CSS = """
.ae-style-desc { padding: 2px 14px !important; }
html, body, gradio-app, .gradio-container, .main, .app {
  background: linear-gradient(-45deg, #ff6ec4, #7873f5, #4ade80, #22d3ee, #fbbf24, #f472b6) !important;
  background-size: 500% 500% !important;
  animation: aeBg 22s ease infinite;
}
@keyframes aeBg { 0% {background-position: 0% 50%} 50% {background-position: 100% 50%} 100% {background-position: 0% 50%} }
.gradio-container { max-width: 1280px !important; }
.block, .form, .tabitem, .tab-wrapper + div {
  border-radius: 20px !important;
  background: rgba(255,255,255,0.86) !important;
  backdrop-filter: blur(10px);
  box-shadow: 0 8px 30px rgba(80, 20, 120, 0.18) !important;
  border: none !important;
}
.dark .block, .dark .form, .dark .tabitem { background: rgba(24, 16, 40, 0.82) !important; }
#ae-hero { text-align: center; padding: 18px 10px 6px; background: transparent !important; box-shadow: none !important; }
#ae-hero h1 {
  font-size: clamp(2.2rem, 5vw, 3.6rem); font-weight: 900; margin: 0; letter-spacing: -1px;
  color: #fff; text-shadow: 0 4px 0 rgba(120, 30, 160, .35), 0 10px 30px rgba(0,0,0,.25);
}
#ae-hero p { color: #fff; font-size: 1.1rem; margin: 6px 0 0; text-shadow: 0 2px 8px rgba(0,0,0,.25); }
.ae-emojis span { display: inline-block; font-size: 2rem; margin: 6px 8px 0; animation: aeFloat 2.6s ease-in-out infinite; }
.ae-emojis span:nth-child(2n) { animation-delay: .4s } .ae-emojis span:nth-child(3n) { animation-delay: .8s }
@keyframes aeFloat { 0%,100% { transform: translateY(0) rotate(0) } 50% { transform: translateY(-10px) rotate(8deg) } }
button.primary, .ae-go {
  background: linear-gradient(90deg, #ff4fd8, #ff8a3d, #ffd23f) !important; color: #fff !important;
  font-weight: 800 !important; font-size: 1.15rem !important; border: none !important;
  box-shadow: 0 8px 24px rgba(255, 79, 216, .45) !important; transition: transform .15s ease, box-shadow .15s ease;
}
button.primary:hover, .ae-go:hover { transform: translateY(-2px) scale(1.03); box-shadow: 0 12px 32px rgba(255, 79, 216, .6) !important; }
button.secondary {
  background: linear-gradient(90deg, #22d3ee, #818cf8) !important; color: #fff !important; font-weight: 700 !important;
  border: none !important;
}
button.secondary:hover { transform: translateY(-2px); }
button.ae-lively, .ae-lively button { background: linear-gradient(90deg, #a855f7, #ec4899, #f97316) !important; color: #fff !important;
  font-weight: 800 !important; animation: aePulse 2.4s ease-in-out infinite; border: none !important; }
button.ae-lively:hover { transform: translateY(-2px) scale(1.03); }
@keyframes aePulse { 0%,100% { box-shadow: 0 0 0 0 rgba(236,72,153,.55) } 50% { box-shadow: 0 0 0 12px rgba(236,72,153,0) } }
.tab-wrapper button, button[role="tab"] { font-weight: 800 !important; font-size: 1.05rem !important; }
button[role="tab"][aria-selected="true"] { color: #c026d3 !important; }
@media (max-width: 640px) {
  button[role="tab"] { font-size: .82rem !important; padding: 6px 6px !important; }
  .ae-emojis span { font-size: 1.4rem; margin: 4px 4px 0; }
}
"""

HERO = """
<div id="ae-hero-inner">
  <h1>🎬 AutoEdit</h1>
  <p>Drop in your photos & videos and get a fun, ready-to-post video, then change anything you like.</p>
  <div class="ae-emojis"><span>📸</span><span>🎵</span><span>✨</span><span>🌈</span><span>🎉</span><span>🎞️</span></div>
</div>
"""


# ------------------------------------------------------------------ page
def _df(headers, types, label):
    kw = dict(headers=headers, datatype=types, interactive=True, label=label, wrap=True,
              col_count=(len(headers), "fixed"), type="array")
    try:
        return gr.Dataframe(**kw, static_columns=[0, 3, 4, 11] if len(headers) > 4 else [0])
    except TypeError:
        return gr.Dataframe(**kw)


with gr.Blocks(title="AutoEdit - free automatic video editor", analytics_enabled=False) as demo:
    gr.HTML(HERO, elem_id="ae-hero")
    plan_state = gr.State(None)
    with gr.Tabs():
        with gr.Tab("🎬 Make"):
            with gr.Row():
                with gr.Column(scale=1):
                    files = gr.File(label="1. Your photos & videos", file_count="multiple", type="filepath")
                    style = gr.Radio(STYLE_BUTTONS, value="auto", label="2. Style (tap one)",
                                     elem_classes=["ae-styles"])
                    style_desc = gr.Markdown(style_help("auto"), elem_classes=["ae-style-desc"])
                    with gr.Accordion("🪄 Copy the style of a video I like", open=False):
                        ref_file = gr.File(label="A video whose style you like (from TikTok, Instagram, CapCut...)",
                                           type="filepath", file_types=["video"])
                        ref_name = gr.Textbox(label="Name for this style (optional)", placeholder="e.g. Bali reel")
                        ref_song = gr.Checkbox(value=True, label="Use its song too")
                        learn_btn = gr.Button("🪄 Learn this style", variant="secondary")
                        learn_msg = gr.Markdown("It copies the pace of the cuts, the shape, the colours and the song. "
                                                "Your style is saved, so next time just tap it.",
                                                elem_classes=["ae-style-desc"])
                    mute = gr.Checkbox(value=False, label="🔇 Mute the original sound (music only)")
                    song = gr.Dropdown(song_choices(), value="", label="🎵 Song (every song you upload is kept here)",
                                       filterable=False)
                    mood = gr.Radio(MOOD_BUTTONS, value="default",
                                    label="🎼 Music mood (tap one, for new music made for your video)")
                    focus = gr.Textbox(label="What should it focus on? (optional)",
                                       placeholder="e.g. food, beach, sunset, my dog")
                    smart = gr.Checkbox(value=True, label="🧠 Smart AI: understands what's in your shots (free, offline)")
                    title = gr.Textbox(label="Title (optional)", placeholder="e.g. Bali Trip 2026")
                    subtitle_text = gr.Textbox(label="Small line under the title (optional, default: the date)")
                    captions = gr.Dropdown(list(CAPTION_CHOICES), value=list(CAPTION_CHOICES)[0],
                                           label="💬 Captions about what you're doing (e.g. 今天来尝试 coconut boat la~)")
                    with gr.Accordion("More options", open=False):
                        aspect = gr.Dropdown(ASPECT_CHOICES, value="default", label="Shape")
                        length = gr.Slider(0, 600, value=0, step=5, label="Length in seconds (0 = automatic)")
                        subs = gr.Checkbox(value=True, label="Auto subtitles")
                        lang = gr.Dropdown(LANG_CHOICES, value="", label="Spoken language")
                        translate = gr.Checkbox(value=False, label="Translate subtitles to English")
                        music_file = gr.File(label="Your own song (optional, mp3/wav/m4a)", type="filepath",
                                             file_types=["audio"])
                        music_volume = gr.Slider(0, 100, value=40, step=5, label="Music volume")
                        quality = gr.Radio(list(QUALITY), value="1080p Full HD", label="Quality")
                    go = gr.Button("🎬 Make my video", variant="primary", size="lg")
                with gr.Column(scale=1):
                    video = gr.Video(label="Your video")
                    info = gr.Markdown()
                    downloads = gr.File(label="Download (video + subtitle file)", file_count="multiple")
                    with gr.Accordion("What it did", open=False):
                        details = gr.Textbox(lines=14, show_label=False)

        with gr.Tab("✂️ Edit"):
            edit_msg = gr.Markdown("Make a video in the first tab, or add your own clips below to start from "
                                   "scratch, or open a saved project.")
            tl_html = gr.HTML(timeline_html(None))
            tl_data = gr.Textbox(elem_id="ae-tl-data", show_label=False, container=False)
            with gr.Accordion("📝 Subtitles", open=False):
                sub_table = _df(SUB_HEADERS, ["number", "number", "number", "str"],
                                "Subtitles: fix the words or timing; delete the text to remove a line")
            with gr.Accordion("Table view (advanced)", open=False):
                gallery = gr.Gallery(label="Your shots (ID number matches the table)", columns=6, height=260,
                                     allow_preview=True)
                shot_table = _df(SHOT_HEADERS, ["number", "number", "bool", "str", "str", "number", "number",
                                                "number", "str", "str", "str", "str"],
                                 "Shots: untick Keep to remove, change Order to move, edit Start / Length / Speed / Text")
                gr.Markdown(TRANSITIONS_HELP)
            e_style = gr.Radio(STYLE_BUTTONS[1:], label="Style / look (tap one)", elem_classes=["ae-styles"])
            with gr.Accordion("🔤 Text style & colour (for all text)", open=False):
                with gr.Row():
                    e_tlook = gr.Radio(TEXT_LOOK_CHOICES, value="pill", label="Text on screen: look")
                    e_tcolor = gr.ColorPicker(value="#141414", label="Text colour")
                    e_tpos = gr.Radio(autoedit.TEXT_POSITIONS, value="top", label="Where")
                with gr.Row():
                    e_slook = gr.Radio([("Style default", "auto")] + TEXT_LOOK_CHOICES, value="auto",
                                       label="Subtitles: look")
                    e_scolor = gr.ColorPicker(value="#ffffff", label="Subtitle colour")
                gr.Markdown("Want one shot to look different? Tap it in the timeline and change its text look there.")
            e_mood = gr.Radio(MOOD_BUTTONS, value="default", label="🎼 Music mood (tap one, for new music)")
            with gr.Row():
                e_title = gr.Textbox(label="Title (empty = no title)")
                e_song = gr.Dropdown(song_choices(), value=None, label="🎵 Change the song", filterable=False)
                e_volume = gr.Slider(0, 100, value=40, step=5, label="Music volume", elem_id="ae-mvol")
                e_mute = gr.Checkbox(value=False, label="🔇 Mute the original sound", elem_id="ae-mute")
            with gr.Row():
                e_music = gr.File(label="Change the song (optional)", type="filepath", file_types=["audio"])
                add_files = gr.File(label="Add more photos / videos", file_count="multiple", type="filepath")
                open_file = gr.File(label="Open a saved project (.autoedit.json)", type="filepath")
            with gr.Row():
                add_btn = gr.Button("➕ Add them in by date (keep my edits)", variant="secondary")
                blend_btn = gr.Button("🔄 Blend them in & re-edit automatically", variant="secondary")
                open_btn = gr.Button("📂 Open project", variant="secondary")
                lively_btn = gr.Button("✨ Make it more lively", size="lg", elem_classes=["ae-lively"])
                remake_btn = gr.Button("🎬 Re-make video with my changes", variant="primary", size="lg")
            e_video = gr.Video(label="Your edited video")
            e_downloads = gr.File(label="Download", file_count="multiple")

        with gr.Tab("📁 Sort"):
            _s = sorter.load_settings()
            gr.Markdown("Tidies all your photos and videos into folders like **Singapore Trip 23-25.10.2026** "
                        "and **2026-10 October**, using the date and place saved in each photo. WhatsApp photos "
                        "and screenshots are sorted too.")
            with gr.Row():
                with gr.Column(scale=1):
                    s_sources = gr.Textbox("\n".join(_s["sources"]), lines=3,
                                           label="Sort photos from these folders (one per line)")
                    s_library = gr.Textbox(_s["library"], label="Put the tidy folders here (e.g. your hard disk)")
                    s_home = gr.Textbox(_s.get("home", ""), label="Home town (optional, e.g. Kuala Lumpur)",
                                        placeholder="Leave empty and it works it out from your photos")
                    s_auto = gr.Checkbox(_s.get("auto", True), label="Sort automatically when AutoEdit opens")
                    s_extra = gr.File(label="Or drop photos and videos here (also works from your phone)",
                                      file_count="multiple", type="filepath")
                    s_album_name = gr.Textbox(label="Put these dropped photos in a folder named (optional)",
                                              placeholder="e.g. Singapore Trip 2026")
                    s_go = gr.Button("📁 Sort now", variant="primary", size="lg")
                    s_msg = gr.Markdown()
                    with gr.Accordion("How do my phone's photos get here?", open=False):
                        gr.Markdown(SORT_HELP)
                with gr.Column(scale=1):
                    s_album = gr.Dropdown(album_choices(_s["library"]), label="Your albums (newest first)")
                    with gr.Row():
                        s_style = gr.Radio(STYLE_BUTTONS, value="vlog", label="Style (tap one)",
                                           elem_classes=["ae-styles"])
                        s_quality = gr.Radio(list(QUALITY), value="1080p Full HD", label="Quality")
                    s_focus = gr.Textbox(label="What should it focus on? (optional)",
                                         placeholder="e.g. food, Merlion, family")
                    s_smart = gr.Checkbox(value=True, label="🧠 Smart AI picks the best moments")
                    with gr.Row():
                        s_open = gr.Button("📂 Open folder", variant="secondary")
                        s_make = gr.Button("🎬 Make a vlog from this album", variant="primary", size="lg")
                    s_video = gr.Video(label="Your vlog")
                    s_info = gr.Markdown()
                    s_downloads = gr.File(label="Download", file_count="multiple")
            s_timer = gr.Timer(900)

    with gr.Accordion("📱 Use AutoEdit on my phone", open=False):
        gr.Markdown("Open AutoEdit in your phone's web browser over your home Wi-Fi while this laptop is on. "
                    "Pick photos straight from your phone to sort them or make a vlog, and download the video "
                    "to your phone. It is protected by a password, and works only on the same Wi-Fi, not over "
                    "the internet. The laptop's browser will ask for the password too.")
        with gr.Row():
            p_enable = gr.Checkbox(phone_settings().get("enabled", False), label="Let my phone open AutoEdit")
            p_password = gr.Textbox(type="password", label="Password (at least 4 characters)",
                                    placeholder="leave empty to keep your current password")
            p_save = gr.Button("💾 Save", variant="secondary")
        p_msg = gr.Markdown()
        p_qr = gr.Image(label="Scan with your phone", visible=False, height=260, show_label=True)

    style.change(style_help, [style], [style_desc], show_progress="hidden")
    mood.input(lambda m: ("", None), [mood], [song, music_file], show_progress="hidden")
    e_mood.input(mood_picked, [plan_state, e_mood], [plan_state, tl_html, e_song, e_music], show_progress="hidden")
    learn_btn.click(learn, [ref_file, ref_name, ref_song], [style, style_desc, learn_msg, music_file, song, e_style, s_style])
    song.input(pick_song, [song], [music_file], show_progress="hidden")
    e_song.input(pick_song, [e_song], [e_music], show_progress="hidden")
    music_file.upload(save_song, [music_file], [song], show_progress="hidden")
    e_music.upload(save_song, [e_music], [e_song], show_progress="hidden")
    demo.load(refresh_songs, None, [song, e_song], show_progress="hidden")
    edit_outs = [plan_state, shot_table, sub_table, gallery, e_style, e_title, e_volume, e_mood, edit_msg, tl_html,
                 e_mute, e_tlook, e_tcolor, e_tpos, e_slook, e_scolor]
    text_ins = [e_tlook, e_tcolor, e_tpos, e_slook, e_scolor]
    e_mute.input(lambda plan, m: (plan.update(mute=bool(m)) or plan) if plan else plan, [plan_state, e_mute],
                 [plan_state], show_progress="hidden")
    e_tlook.input(lambda k: autoedit.TEXT_LOOKS.get(k, ("", "#ffffff"))[1], [e_tlook], [e_tcolor])
    tl_data.change(timeline_changed, [plan_state, tl_data], [plan_state, shot_table], show_progress="hidden")
    shot_table.input(table_changed, [plan_state, shot_table, sub_table], [tl_html], show_progress="hidden")
    go.click(make, [files, style, focus, smart, aspect, length, title, subtitle_text, music_file, mood, subs, lang,
                    translate, quality, music_volume, captions, mute], [video, downloads, info, details] + edit_outs)
    remake_btn.click(remake, [plan_state, shot_table, sub_table, e_style, e_title, e_volume, e_mood, e_music, e_mute] + text_ins,
                     [e_video, e_downloads] + edit_outs)
    lively_btn.click(lively, [plan_state, shot_table, sub_table, e_style, e_title, e_volume, e_mood, e_music, e_mute] + text_ins,
                     [e_video, e_downloads] + edit_outs)
    add_btn.click(add_clips, [plan_state, shot_table, sub_table, add_files], edit_outs)
    blend_btn.click(blend, [plan_state, shot_table, sub_table, add_files, e_style, e_title, e_volume, e_mood, e_music, e_mute] + text_ins,
                    [e_video, e_downloads] + edit_outs)
    open_btn.click(open_project, [open_file], edit_outs)
    s_go.click(sort_now, [s_sources, s_library, s_home, s_auto, s_extra, s_album_name], [s_msg, s_album, s_extra])
    p_save.click(phone_save, [p_enable, p_password], [p_msg, p_qr, p_password])
    demo.load(phone_view, None, [p_msg, p_qr], show_progress="hidden")
    s_open.click(open_album, [s_album], None)
    s_make.click(make_album, [s_album, s_style, s_focus, s_smart, s_quality],
                 [s_video, s_downloads, s_info] + edit_outs)
    demo.load(auto_sort, [s_album], [s_msg, s_album], show_progress="hidden")
    s_timer.tick(auto_sort, [s_album], [s_msg, s_album], show_progress="hidden")

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    _ps = phone_settings()
    kw = {}
    if _ps.get("enabled") and _ps.get("password"):
        PHONE_LIVE = True
        kw = dict(server_name="0.0.0.0", auth=("me", _ps["password"]),
                  auth_message="AutoEdit: type username me and your password.")
        print(f"Phone access is on: open http://{lan_ip()}:7860 on your phone (same Wi-Fi).")
    allowed = [str(OUT), str(HERE / "music")]
    try:
        lib = sorter.load_settings().get("library")
        if lib and Path(lib).exists():
            allowed.append(str(lib))  # so the timeline can preview clips from your sorted albums
    except Exception:
        pass
    import inspect
    if "head" in inspect.signature(demo.launch).parameters:
        kw["head"] = timeline.JS
    else:
        demo.head = (getattr(demo, "head", None) or "") + timeline.JS
    demo.queue().launch(inbrowser=True, allowed_paths=allowed, theme=THEME, css=CSS + timeline.CSS, **kw)
