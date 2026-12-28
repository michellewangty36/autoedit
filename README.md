# AutoEdit: free automatic video editor

Drop in your photos and videos, choose a style, and press one button. AutoEdit edits them into a finished vlog, travel video, cinematic film or TikTok/Reels clip. It runs on your own computer. It is free, needs no account, and adds no watermark.

## How to start it

1. **Download `AutoEdit.zip`**, right-click it and choose **Extract All**. Your Desktop is a good place for it.
2. **Windows:** double-click **`START (Windows).bat`**.
   **Mac:** double-click **`START (Mac).command`**. If the Mac says it can't open it, right-click the file, choose **Open**, then **Open** again.
3. The first start sets everything up, which takes a few minutes and happens only once. On Windows it installs Python by itself if needed, and this also works on ARM laptops. On a Mac, if Python is missing, it opens the download page; install Python, then double-click START again.
4. Your web browser opens AutoEdit. Then:
   - **Add your photos and videos.** You can select many at once.
   - **Pick a style.** Leave it on *Auto* if you're not sure.
   - Type a **title** if you want one, for example *Bali Trip 2026*.
   - Press **🎬 Make my video**.
5. Watch the result in the browser and use the **Download** button. You also get a subtitle file (`.srt`). Every video is saved in the `output` folder as well.

Keep the black window open while you use AutoEdit. Closing it stops the app.

## What it does automatically

| | |
|---|---|
| ✂️ **Smart cutting** | It finds scene changes and keeps the sharpest and most interesting moments. It drops blurry, dark, over-exposed and shaky parts, and the fumbling at the start and end of each clip. |
| 🗣️ **Keeps people talking** | In vlog styles it keeps full sentences together and cuts out the long pauses between them. |
| 📝 **Auto subtitles** | It writes subtitles for any language (English, 中文, Malay, Cantonese, Japanese, Korean and more). It can also translate them into English. Background chatter, noise and words it isn't sure about are left out, so you don't get made-up lines. Chinese comes out in simplified characters. The subtitles are burned into the video and also saved as an `.srt` file. |
| 🎵 **Music** | Pick a song in **🎵 Song**. Every song you upload is kept in `music/My songs`, so next time you just pick it from the list. It also uses your own songs from the `music` folder. If that folder is empty, it composes a **brand-new royalty-free track** for every video, matched to the length and mood, so it is safe to post anywhere. |
| 🥁 **Beat-synced cuts** | Cuts land on the beat of the music. The music gets quieter automatically when someone speaks. |
| 🖼️ **Photos come alive** | Photos get smooth zoom and pan ("Ken Burns") that focuses on faces. Blurry and dark photos are left out. Near-duplicate photos (bursts) are removed, and the sharpest one is kept. Every photo stays on screen for at least 2.6 seconds. |
| 🔁 **No repeats** | Shots taken close together count as one moment. Each moment gets its best few shots (more if it lasted longer), and two shots of the same scene are not both used. |
| 💬 **"What we're doing" captions** | At each new moment it adds a short caption, like **今天来尝试 coconut boat la~**, **来吃 seafood la~** or **来到 Da Nang 啦~** (from the photo's location). Pick 中文 + English mix, 中文, English or Off. Change any caption in the **Text on screen** column in ✂️ Edit. |
| 📐 **Any shape** | It makes 16:9 (YouTube), 9:16 (TikTok/Reels/Shorts), 1:1 or 4:5 videos. If most of your shots are upright phone videos, the video is upright too. With just one or two clips (a short reel), it keeps almost all of each clip instead of a few seconds. Vertical clips get a blurred background fill, and wide clips are cropped to follow faces. |
| 🎨 **Looks and effects** | It colour-grades each style, adds transitions, a title card, slow motion for action shots, film grain, vignette, cinematic letterbox bars and fades. It also stabilises shaky clips and fixes washed-out iPhone HDR colours. |
| 🔇 **Mute** | Tick **Mute the original sound** for music only. You can also turn the sound off for single clips in the timeline. |
| 🔊 **Loudness** | It sets the volume to the level YouTube, Instagram and TikTok expect. |
| 📅 **Story order** | It puts everything in the order it was filmed, using the date inside each photo or video. |

## 🪄 Copy the style of a video you like

In **🎬 Make**, open **🪄 Copy the style of a video I like**, upload a reel or video whose style you love and press **Learn this style**. AutoEdit watches it and copies:
- the **pace**: how long each shot lasts (quick jump cuts or slow and calm)
- the **shape**: upright, square or wide
- the **colours**: your footage is colour-matched to look like it
- the **song** (untick **Use its song too** if you don't want it)

The new style is saved as a 🪄 button, so next time just tap it. (Songs from other people's videos may be copyrighted. Fine for yourself, but Instagram/TikTok may mute it if you post.)

## ✂️ Edit (edit it myself)

After a video is made, open the **✂️ Edit** tab. Your video is shown as a **timeline** of shots, like CapCut. Press **▶ Play** any time to watch a quick preview of your changes (order, lengths, text, effects, sound), no re-make needed:
- **Move a shot:** drag it to a new place.
- **Make it longer or shorter:** drag its right edge (the pink strip).
- **Remove a shot:** press ✕. It goes to **Removed**, and ↩ puts it back.
- **Change a shot:** tap it to preview it and change its length, where a clip starts, speed (0.5 is slow motion), its sound (on/off), text on screen, effect and transition.
- **Text look:** for one shot, tap it and pick the text look (pill, bold outline, colour box, neon, handwriting, shadow), colour, where it sits and its size. For all text and subtitles, open **🔤 Text style & colour**.
- Press **🎬 Re-make video with my changes** when you're happy. That makes the final video with the exact colours, transitions and subtitles.

It works on your phone too. **📝 Subtitles** lets you fix any subtitle words or timing. **Table view (advanced)** still has the old table. You can also change the style, title, music mood, volume or song.

**Got more photos later?** Put them in **Add more photos / videos** and press **🔄 Blend them in & re-edit automatically**. AutoEdit mixes them in with everything from before, in date order, skips duplicates and edits the whole video again. Or press **➕ Add them in by date (keep my edits)** to keep your own edit and slot the new shots in where their dates belong.

Then press **🎬 Re-make video with my changes**. If you want more energy, press **✨ Make it more lively**. It adds lively transitions, effects on the beat, quicker shots and upbeat music, and you can still change everything afterwards.

You can also start from scratch: just add your clips in this tab. Every video saves a project file (`.autoedit.json`) in the `output` folder, so you can open it later with **📂 Open project** and keep editing.

## 📁 Sort (sort my photos)

The **📁 Sort** tab tidies a messy phone album:
- It makes trip folders such as **Singapore Trip 23-25.10.2026**, using the date and place saved in each photo. Photos from home go into month folders like **2026-10 October**, and screenshots go into their own folder.
- WhatsApp photos are sorted too, by the date in their file name. WhatsApp copies of photos you already have are skipped.
- It only makes copies, so your originals are never moved or deleted. Running it again adds only the new photos.
- You can rename any folder, and new photos from the same trip still go into it.
- Choose where the tidy folders go, for example your external hard disk.
- Pick any album and press **🎬 Make a vlog from this album**.

**Getting photos from an Android phone:** install OneDrive on the phone, then go to **Settings → Camera backup**. Turn it on, tap **Back up device folders** and tick WhatsApp Images, WhatsApp Video and Screenshots. Sign in to OneDrive on the computer with the same account. AutoEdit then sorts new photos every time it opens. You can also plug the phone in and use the Windows **Photos** app's **Import**, or drop photos straight into the tab.

Place names come from GeoNames (geonames.org, CC BY 4.0) and work offline.

## 📱 Use it on your phone

You can open AutoEdit in your phone's web browser over your home Wi-Fi while the laptop is on. Then you can pick photos on the phone to sort them or make a vlog, and download the finished video to the phone.
1. On the laptop, open **📱 Use AutoEdit on my phone** at the bottom of the page.
2. Tick the box, choose a password and press **Save**.
3. Close the black window and open AutoEdit again. If Windows asks whether to allow Python on networks, click **Allow** (private networks).
4. On the phone, connect to the same Wi-Fi, then scan the QR code shown on the laptop. Log in with username **me** and your password.

It works only on the same Wi-Fi, not over the internet, and the laptop's browser asks for the password too. In the **📁 Sort** tab, type a folder name such as *Sentosa Day* before you press **Sort now**, and the photos you picked go into that folder. This helps because some phones remove the location when photos are sent through the browser.

## 🧠 Smart AI (free, offline)

AutoEdit has a free AI built in that looks at every shot and understands what's in it, such as sunsets, food, friends laughing, pets, a birthday cake or a landmark.
- It favours real highlights and leaves out accidental shots, like the floor, the inside of a pocket or a screenshot.
- It avoids using two shots that look almost the same.
- In the box **"What should it focus on?"**, type things like `food, beach, my dog` and it gives those moments priority.
- It runs on your own laptop. It's free and doesn't use your Claude usage. It needs internet only once, to download itself (about 0.6 GB, during setup).
- In "What it did" you can see what the AI thought each shot was.
- To turn it off, untick **Smart AI**.

## Offline and online

- **Offline:** after the first setup, everything works without internet: editing, effects, music and subtitles. The first setup needs internet once to download the parts it uses, including the speech model for subtitles.
- **Online:** every time you start AutoEdit, it checks for updates, installs new versions, styles, effects and music moods by itself, and then opens. If you're offline it skips the check and starts normally. Your own songs, fonts and finished videos are never changed.
- **New looks** come as style packs, which are small files in the `styles` folder. The first pack adds **Y2K**, **Moody** and **Dreamy**.

### Styles

- **Vlog**: bright and punchy with fast cuts, keeps you talking, upbeat music and captions.
- **Travel**: vibrant warm colours, energetic slide transitions and happy music.
- **Cinematic**: a movie look with 2.39:1 black bars, teal and orange colours, slow motion and an epic score.
- **Film**: nostalgic memories with warm vintage colours, grain and gentle piano.
- **Reels**: vertical 9:16 for TikTok, Reels and Shorts, with very fast beat cuts and big captions.
- **Chill**: a soft pastel look with lo-fi beats.
- **Y2K**: the digicam trend, with flashy colours, pixel and blur transitions, and grain.
- **Moody**: a dark aesthetic with muted colours and slow fades to black.
- **Dreamy**: a soft glow, pastel tones and gentle fades.
- **Velocity**: the velocity-edit trend, vertical, with very fast beat cuts, slow-motion highlights, crisp contrast and white flashes.
- **Clean**: the clean-girl look, bright and airy with soft neutral colours and simple transitions.
- **Cozy**: autumn vibes with warm amber colours, soft grain and gentle fades.
- **Spooky**: for Halloween, with dark green and purple shadows, flickering grain, slow reveals and eerie music.
- **Throwback**: the "2026 is the new 2016" trend, a bright, warm, extra-saturated Instagram-filter look with quick fun cuts.
- **Festive**: for Christmas and the holidays, with a warm golden glow, cosy reds, sparkly white flashes and bright happy music.
- **Colourpop**: the "moody with a pop" look, almost black and white with only reds and pinks staying bright, plus soft fades.
- **Neon**: neon cyberpunk, with deep shadows, glowing magenta and cyan, and quick beat cuts. Great for city nights.
- **Documentary**: the documentary-realism look, with true-to-life colours, one gentle film grade, light grain, calm longer shots, and real sound kept. There are no black bars.
- **Cobalt**: "Luminous Blue", the 2027 colour of the year, with cool electric-blue shadows, crisp bright whites, punchy contrast and smooth slides.

## Tips

- **Your own songs:** put them in `music/upbeat`, `music/chill`, `music/cinematic`, `music/emotional` or `music/happy`. You can also upload one song in the app under *More options*. Chart songs are copyrighted, so YouTube, TikTok or Instagram may mute or block your video. Free music you're allowed to use: YouTube Audio Library and Pixabay Music.
- **Different result:** press the button again. Every run picks slightly different transitions and a new piece of music.
- **Speed:** 720p is the fastest setting. A 1–2 minute video usually takes a few minutes. The first video with speech downloads the speech model once (about 0.5 GB).
- **Subtitles in Chinese, Japanese or Korean** use the fonts already on your computer. You can put your own `.ttf` font in the `fonts` folder.

## Moving to a new computer

Copy the whole AutoEdit folder to the new computer, for example with a USB drive or OneDrive. Then double-click START, and it sets itself up again for the new computer. Your songs, fonts and finished videos come along inside the folder. You can also download a fresh copy any time from github.com/michellewangty36/autoedit: click **Code**, then **Download ZIP**. If you do that, copy your `music` folder across from the old computer.

## For advanced users (command line)

```
python autoedit.py MyTripFolder --style cinematic --title "Bali 2026"
python autoedit.py clip1.mp4 photo.jpg --style reels --length 30 --lang zh
python autoedit.py --help
```

## Honest limits

AutoEdit is a clever automatic editor, not a human editor and not Premiere or CapCut. It judges shots by sharpness, faces, motion, brightness and speech, not by what is actually happening in them, so it can't tell a funny moment from a boring one. It has no manual timeline for fine-tuning individual cuts. If you want to polish the result by hand, open it in a free editor such as CapCut or DaVinci Resolve. The composed music is pleasant background music, not a hit song.
