import hashlib
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path
from supertonic import TTS

root = Path(__file__).resolve().parents[1]
bank = root / "audio_bank"
bank.mkdir(exist_ok=True)
manifest = root / "scripts" / "listening_audio.json"
rows = json.loads(manifest.read_text(encoding="utf-8"))
def key(text, voice):
    return hashlib.sha256((("public-Aoede-v1" if voice == "female" else "public-male-v1") + "\0" + text).encode()).hexdigest()
seen = {(r["text"], r["voice"], r["level"]) for r in rows}
jobs = []
for text, _, level in sorted(seen):
    for voice in ("female", "male"):
        item = (text, voice, level)
        if item not in seen:
            seen.add(item)
            jobs.append(item)
jobs += sorted(seen)
# Register all levels for an already generated shared text/voice.
rows = [{'text': t, 'voice': v, 'level': l} for t,v,l in sorted(seen) if (bank / (key(t,v)+'.mp3')).is_file() or {'text':t,'voice':v,'level':l} in rows]
tts = TTS(auto_download=True)
styles = {v: tts.get_voice_style(voice_name=s) for v,s in (("male","M1"),("female","F1"))}
done = 0
for text, voice, level in jobs:
    if done >= min(100, max(1, int(os.environ.get('LUMORA_BATCH_SIZE', '100')))):
        break
    if not isinstance(text,str) or not 1 <= len(text) <= 300 or not 1 <= level <= 6:
        continue
    target = bank / (key(text,voice)+".mp3")
    if target.exists():
        valid = target.stat().st_size > 128 and subprocess.run(['ffmpeg','-v','error','-i',str(target),'-f','null','-'],capture_output=True).returncode == 0
        if not valid:
            target.unlink()
    if not target.exists():
        with tempfile.TemporaryDirectory() as d:
            wav = Path(d)/"sample.wav"
            mp3 = Path(d)/"sample.mp3"
            for attempt in range(3):
                try:
                    audio, _ = tts.synthesize(text, voice_style=styles[voice], lang="ko")
                    break
                except Exception:
                    if attempt == 2:
                        raise
                    time.sleep(2 ** attempt)
            tts.save_audio(audio, str(wav))
            subprocess.run(["ffmpeg","-v","error","-i",str(wav),"-ac","1","-ar","24000","-b:a","32k",str(mp3)],check=True)
            subprocess.run(["ffmpeg","-v","error","-i",str(mp3),"-f","null","-"],check=True)
            data=mp3.read_bytes()
            if len(data)<=128 or len(data)>4000000:
                raise ValueError("Invalid MP3 size")
            target.write_bytes(data)
        done += 1
    row={"text":text,"voice":voice,"level":level}
    if row not in rows:
        rows.append(row)
manifest.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("New validated MP3 files:",done)
