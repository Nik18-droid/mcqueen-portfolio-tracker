# The 30-second ad, as code

Everything in `McQueen-Ad-30s.mp4` is generated: no stock footage, no samples, no licensed music.

- `ad.html`: light theme, with match-cut transitions (each scene hands an object to the next). Every scene, animated from a single time value (`render(t)`)
- `render.js`: renders 900 frames (30 fps) with Playwright and encodes them with ffmpeg
- `music.py`: the original soundtrack, synthesized with numpy and scipy and timed to every cut. Act 1 (the problem) is tense A minor with a ticking clock and heartbeat. Act 2 (the solution) is bright C major with ukulele, marimba, whistle and the McQueen jingle.

Rebuild:
```
node render.js video video_silent.mp4
python3 music.py
ffmpeg -i video_silent.mp4 -i music.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest McQueen-Ad-30s.mp4
```
