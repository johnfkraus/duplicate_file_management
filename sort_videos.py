import json, subprocess
from pathlib import Path

def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json",
         "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True
    )
    return json.loads(out.stdout)

videos = []
path_string = '/Users/blauerbock/Downloads/videos/new_downloads'
for f in Path(path_string).glob("*.mp4"):
    d = probe(f)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    height = int(v.get("height", 0))
    bitrate = int(d["format"].get("bit_rate", 0)) // 1000  # kbps
    videos.append((height, bitrate, f.name))

for height, bitrate, name in sorted(videos, reverse=True):
    print(f"{height:>5}p  {bitrate:>6} kbps  {name}")