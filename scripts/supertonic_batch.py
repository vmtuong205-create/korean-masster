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
# Public registered vocabulary only; no private conversations.
public_words = [["귤",1],["그",1],["나",1],["다",1],["돈",1],["문",1],["물",1],["밤",1],["밥",1],["배",1],["벽",1],["빗",1],["빵",1],["사",1],["아",1],["역",1],["와",1],["집",1],["차",1],["책",1],["컵",1],["파",1],["표",1],["가게",1],["가격",1],["가구",1],["가끔",1],["가다",1],["가득",1],["가방",1],["가수",1],["가슴",1],["가요",1],["가위",1],["가을",1],["가장",1],["가전",1],["가족",1],["가지",1],["감자",1],["거울",1],["겨울",1],["경찰",1],["계단",1],["계란",1],["고기",1],["공원",1],["공책",1],["공항",1],["과거",1],["과일",1],["과자",1],["교사",1],["교수",1],["교실",1],["교육",1],["교통",1],["교환",1],["교회",1],["그거",1],["그것",1],["그곳",1],["그날",1],["그냥",1],["그담",1],["그때",1],["그래",1],["그램",1],["그런",1],["그럼",1],["그루",1],["그릇",1],["그림",1],["그만",1],["그분",1],["그쪽",1],["그해",1],["끄다",1],["나다",1],["나라",1],["나무",1],["나이",1],["나중",1],["나흘",1],["내일",1],["냄비",1],["느낌",1],["다른",1],["다리",1],["다섯",1],["다시",1],["다음",1],["단추",1],["달력",1],["당근",1],["두부",1],["듣다",1],["따로",1],["딸기",1],["뜨다",1]]
seen.update((t,v,l) for t,l in public_words for v in ('female','male'))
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
