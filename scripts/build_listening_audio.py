# Generate and validate the fixed public listening lessons, outside Render.
import hashlib, json, pathlib, subprocess, tempfile, wave, math, time, os
from supertonic import TTS
import numpy as np
root=pathlib.Path(__file__).resolve().parent.parent
rows=json.loads((root/'scripts/listening_audio.json').read_text(encoding='utf-8'))
out=root/'audio_bank'
out.mkdir(exist_ok=True)
tts=TTS()
styles={v:tts.get_voice_style(k) for v,k in [('male','M1'),('female','F1')]}
def valid(path):
 if not path.is_file() or not 128<path.stat().st_size<4000000:return False
 return subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(path),'-f','null','-'],capture_output=True).returncode==0

used=sum(p.stat().st_size for p in out.glob('*.mp3'))
limit=200000000
failed=0
for row in {(r['voice'],r['text']):r for r in rows}.values():
 text,voice=row['text'],row['voice']
 key=hashlib.sha256((('public-Aoede-v1' if voice=='female' else 'public-male-v1')+'\0'+text).encode()).hexdigest()
 dest=out/(key+'.mp3')
 if valid(dest):continue
 for attempt in range(3):
  try:
   with tempfile.TemporaryDirectory(dir=out) as td:
    wavpath=pathlib.Path(td)/'audio.wav'
    tmp=pathlib.Path(td)/'audio.mp3'
    wav,duration=tts.synthesize(text,voice_style=styles[voice],lang='ko',total_steps=5,speed=1.0)
    if not np.isfinite(wav).all() or np.max(np.abs(wav))<1e-5:raise ValueError('silent or invalid audio')
    tts.save_audio(wav,str(wavpath))
    with wave.open(str(wavpath),'rb') as w:
     if not .2<=w.getnframes()/w.getframerate()<=90:raise ValueError('invalid duration')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(wavpath),'-ac','1','-b:a','48k',str(tmp)],check=True,timeout=120)
    if not valid(tmp):raise ValueError('invalid MP3')
    delta=tmp.stat().st_size-(dest.stat().st_size if dest.exists() else 0)
    if used+delta>limit:raise RuntimeError('audio capacity reached')
    os.replace(tmp,dest)
    used+=delta
   print(voice,key[:12],dest.stat().st_size,flush=True)
   break
  except Exception as exc:
   print(key[:12],attempt+1,str(exc),flush=True)
   if attempt==2:failed+=1
   else:time.sleep(2**attempt)
if failed:raise SystemExit(f'{failed} audio items failed validation or generation')
