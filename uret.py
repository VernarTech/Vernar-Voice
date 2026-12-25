from pathlib import Path
import os,sys,json,time,random,traceback
os.chdir(Path(__file__).parent)
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',GRADIO_ANALYTICS_ENABLED='False',HF_HUB_DISABLE_TELEMETRY='1',NUMBA_CACHE_DIR=str(Path('motor/numba').resolve()))
import numpy as np, torch, soundfile as sf
from voxcpm import VoxCPM
torch.set_num_threads(4)
print('Model yükleniyor',flush=True)
model=VoxCPM(str(Path('VoxCPM2').resolve()),enable_denoiser=False,optimize=False,device='cuda')
def run(job):
    target=Path(job['out'])
    if target.exists():raise FileExistsError(target)
    seed=job.get('seed',int.from_bytes(os.urandom(3),'big'))
    random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
    params=dict(text=job['text'],cfg_value=2.,inference_timesteps=12,normalize=False,denoise=False,max_len=255)
    if job.get('ref'):
        params.update(reference_wav_path=job['ref'],prompt_wav_path=job['ref'],prompt_text=job['src'])
    print('Üretiliyor',flush=True)
    wav=model.generate(**params).flatten()
    if not np.isfinite(wav).all() or abs(wav).max()<1e-5:raise ValueError('Geçersiz ses')
    wav=wav*(.9/abs(wav).max())
    wav[:250]*=np.linspace(0,1,250);wav[-250:]*=np.linspace(1,0,250)
    target.parent.mkdir(exist_ok=True)
    with target.open('xb') as h:sf.write(h,wav,48000,subtype='PCM_16',format='WAV')
    print('Bitti',target.name,len(wav)/48000,flush=True)
if __name__=='__main__':
    for line in sys.stdin:
        try:run(json.loads(line))
        except Exception as e:
            traceback.print_exc()
            print('Hata',type(e).__name__,flush=True)
