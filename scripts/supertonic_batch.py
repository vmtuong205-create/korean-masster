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
public_words += [["나",1],["다",1],["돈",1],["문",1],["물",1],["밤",1],["밥",1],["배",1],["벽",1],["빗",1],["빵",1],["사",1],["아",1],["역",1],["와",1],["집",1],["차",1],["책",1],["컵",1],["파",1],["표",1],["그릇",1],["그림",1],["그만",1],["그분",1],["그쪽",1],["그해",1],["끄다",1],["나다",1],["나라",1],["나무",1],["나이",1],["나중",1],["나흘",1],["내일",1],["냄비",1],["느낌",1],["다른",1],["다리",1],["다섯",1],["다시",1],["다음",1],["단추",1],["달력",1],["당근",1],["두부",1],["듣다",1],["따로",1],["딸기",1],["뜨다",1],["라면",1],["마늘",1],["마당",1],["마리",1],["마을",1],["마음",1],["마중",1],["마트",1],["마흔",1],["먹다",1],["며칠",1],["모자",1],["물병",1],["바깥",1],["바다",1],["바닥",1],["바람",1],["바로",1],["바지",1],["발톱",1],["배추",1],["버섯",1],["버스",1],["베개",1],["병원",1],["보다",1],["봉투",1],["비누",1],["사고",1],["사과",1],["사다",1],["사람",1],["사랑",1],["사실",1],["사십",1],["사업",1],["사용",1],["사월",1],["사이",1],["사장",1],["사전",1],["사진",1],["사탕",1],["사흘",1],["생선",1],["서랍",1],["설탕",1],["소금",1],["손톱",1],["쇼핑",1],["수건",1],["수도",1],["수박",1],["수저",1],["스무",1],["스물",1],["스키",1],["스타",1],["스푼",1],["시간",1],["시장",1],["식초",1],["싸다",1],["쓰다",1],["아기",1],["아까",1],["아내",1],["아뇨",1],["아니",1],["아들",1],["아래",1],["아마",1],["아무",1],["아빠",1],["아야",1],["아이",1],["아주",1],["아직",1],["아침",1],["아홉",1],["아흔",1],["안경",1],["약국",1],["양말",1],["양파",1],["얘기",1],["어디",1],["여권",1],["여기",1],["여덟",1],["여든",1],["여러",1],["여름",1],["여섯",1],["여성",1],["여자",1],["여행",1],["연필",1],["열쇠",1],["오늘",1],["오다",1],["오이",1],["옷장",1],["요가",1],["요금",1],["요리",1],["요일",1],["요즘",1],["우유",1],["우표",1],["으응",1],["은행",1],["의사",1],["의자",1],["이불",1],["읽다",1],["자꾸",1],["자다",1],["자랑",1],["자리",1],["자식",1],["자신",1],["자연",1],["자유",1],["자주",1],["작다",1],["장갑",1],["전기",1],["전등",1],["접시",1],["좋다",1],["지갑",1],["짜다",1],["짜증",1],["차다",1],["차례",1],["창문",1],["채소",1],["책상",1],["천장",1],["치마",1],["치약",1],["친구",1],["칠판",1],["침대",1],["칫솔",1],["카드",1],["카페",1],["켜다",1],["콧물",1]]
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
