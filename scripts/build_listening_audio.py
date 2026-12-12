# Generate and validate the fixed public listening lessons, outside Render.
import hashlib, json, pathlib, subprocess, tempfile, wave, math
from supertonic import TTS
import numpy as np
root=pathlib.Path(__file__).resolve().parent.parent
rows=json.loads((root/'scripts/listening_audio.json').read_text(encoding='utf-8'))
out=root/'audio_bank'
out.mkdir(exist_ok=True)
tts=TTS()
styles={v:tts.get_voice_style(k) for v,k in [('male','M1'),('female','F1')]}
for row in rows:
 text,voice=row['text'],row['voice']
 key=hashlib.sha256((('public-Aoede-v1' if voice=='female' else 'public-male-v1')+'\0'+text).encode()).hexdigest()
 with tempfile.TemporaryDirectory() as td:
  wavpath=pathlib.Path(td)/'audio.wav'
  wav,duration=tts.synthesize(text,voice_style=styles[voice],lang='ko',total_steps=5,speed=1.0)
  if not np.isfinite(wav).all() or np.max(np.abs(wav))<1e-5:raise ValueError('silent or invalid audio')
  tts.save_audio(wav,str(wavpath))
  with wave.open(str(wavpath),'rb') as w:
   assert .2<=w.getnframes()/w.getframerate()<=90
  dest=out/(key+'.mp3')
  subprocess.run(['ffmpeg','-v','error','-y','-i',str(wavpath),'-ac','1','-b:a','48k',str(dest)],check=True)
  subprocess.run(['ffmpeg','-v','error','-i',str(dest),'-f','null','-'],check=True)
  assert 128<dest.stat().st_size<4000000
 print(voice,key[:12],dest.stat().st_size,flush=True)
assert len(list(out.glob('*.mp3')))>=len({(r['voice'],r['text']) for r in rows})
