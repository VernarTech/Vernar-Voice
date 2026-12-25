import sys,subprocess as sp,os,json,hashlib,shutil,time
from pathlib import Path
os.chdir(Path(__file__).parent)
sys.stdout.reconfigure(encoding='utf-8',line_buffering=True)
os.environ.update(PYTHONUTF8="1",HF_HUB_DISABLE_TELEMETRY='1',HF_HUB_DISABLE_XET='1',UV_LINK_MODE='hardlink',UV_CACHE_DIR=str(Path('motor/cache').resolve()),UV_HTTP_TIMEOUT='600')
py=Path('motor/Scripts/python.exe').resolve()
def cmd(*args):
 sp.run([str(x) for x in args],check=True)
def main():
 uv=Path(sys.executable).with_name('uv.exe')
 if not uv.exists():uv=shutil.which('uv')
 print('01   Python 3.11   /   Ayrı ortam hazırlanıyor')
 if not py.exists():
  os.environ['UV_CACHE_DIR']=str(Path('.cache/uv').resolve())
  cmd(uv,'venv','--python',sys.executable,'motor')
  os.environ['UV_CACHE_DIR']=str(Path('motor/cache').resolve())
 print('02   PyTorch 2.6.0   /   CUDA 12.4')
 cmd(uv,'pip','install','--python',py,'--no-deps','--index-url','https://download.pytorch.org/whl/cu124','torch==2.6.0+cu124','torchaudio==2.6.0+cu124')
 print('03   VoxCPM 2.0.3   /   Ses kütüphaneleri')
 cmd(uv,'pip','install','--python',py,'--no-deps','-r','paketler.txt')
 print('04   openbmb/VoxCPM2   /   Dosya denetimi')
 files=json.loads(Path('kontrol.json').read_text(encoding='utf-8-sig'))
 for f in files:
  p=Path('VoxCPM2')/f['n']
  if not p.is_file():
   print('     İndiriliyor   /   '+f['n'])
   cmd(py,'-c',"from huggingface_hub import hf_hub_download as d; import sys; d('openbmb/VoxCPM2',sys.argv[1],revision='7936080b41163874f38610f46f438e2c0757f9fd',local_dir='VoxCPM2')",f['n'])
  with p.open('rb') as src:
   if hashlib.file_digest(src,'sha256').hexdigest().upper()!=f['Hash']:raise RuntimeError('Dosya tutarsız. Farklı bir klasöre taşıyıp tekrar deneyin: '+str(p))
  if p.stat().st_size>10000000: print('     Doğrulandı   /   '+p.name)
 print('05   CUDA   /   Ekran kartı sınanıyor')
 cmd(py,'-c',"import torch,voxcpm,soundfile,librosa;assert torch.cuda.is_available() and torch.cuda.is_bf16_supported();assert torch.ones(8,device='cuda',dtype=torch.bfloat16).sum().item()==8")
 Path('motor/hazir').write_text('2.0.3')
 print('06   Hazır   /   Ses stüdyosu kullanılabilir')
if __name__=='__main__':main()
