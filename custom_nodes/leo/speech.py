import sys, wave, re
from pathlib import Path
import numpy as np
import sherpa_onnx as so

folder=Path(__file__).resolve().parents[2]/'.runtime/voice/kokoro-multi-lang-v1_1'
def path(name):return str(folder/name)

def engine():
    model=so.OfflineTtsKokoroModelConfig(model=path('model.onnx'),voices=path('voices.bin'),tokens=path('tokens.txt'),
        data_dir=path('espeak-ng-data'),lexicon=path('lexicon-us-en.txt')+','+path('lexicon-zh.txt'))
    config=so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=model,num_threads=4),
        rule_fsts=path('phone-zh.fst')+','+path('number-zh.fst'))
    return so.OfflineTts(config)

def synth(tts,text,sid,speed,output):
    text=re.sub(r'https?://\S+','链接',text.replace('尾鳥たん','尾鸟谭').replace('尾鸟たん','尾鸟谭'))
    text=re.sub(r'[*#`~_]+','',text).strip()
    generated=tts.generate(text,sid=sid,speed=speed)
    samples=np.array(generated.samples,dtype=np.float32)
    rate=generated.sample_rate
    if not samples.size or not np.isfinite(samples).all():raise ValueError('Invalid speech')
    n=min(len(samples)//2,int(rate*.018))
    if n:
        samples[:n]*=np.linspace(0,1,n)
        samples[-n:]*=np.linspace(1,0,n)
    with wave.open(str(output),'wb') as w:
        w.setparams((1,2,rate,0,'NONE','NONE'))
        w.writeframes((np.clip(samples,-1,1)*31000).astype('<i2').tobytes())
if __name__=='__main__':
    synth(engine(),sys.stdin.read(),int(sys.argv[1]),float(sys.argv[2]),sys.argv[3])
