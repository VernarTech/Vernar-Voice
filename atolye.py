import os,sys,time,json,shutil,subprocess,wave,struct,math,winsound,re
from pathlib import Path
from PySide6.QtCore import *
from PySide6.QtWidgets import *
from PySide6.QtGui import *
D=Path(__file__).resolve().parent
os.chdir(D)
for k in ['Kayitlar','Ciktilar']:Path(k).mkdir(exist_ok=True)
# The source checkout keeps the sample next to the launcher.
for suffix in ('wav','txt'):
 sample=Path('Ornek.'+suffix)
 dest=Path('Kayitlar')/sample.name
 if sample.is_file() and not dest.exists():
  with dest.open('xb') as fp:fp.write(sample.read_bytes())
DARK='#0a101c';CARD='#121d2f';LINE='#283954';MUTE='#9caec9';INK='#f1f6ff';BLUE='#57cfff';MINT='#58e1be';GOLD='#ffc986'
def font(n,b=False,mono=False):
 f=QFont('Consolas' if mono else 'Segoe UI');f.setPixelSize(n);f.setWeight(QFont.Weight.DemiBold if b else QFont.Weight.Normal);return f
class Wave(QWidget):
 def __init__(self,parent,col):
  super().__init__(parent);self.col=col;self.path=None;self.bars=[];self.at=0;self.length=0;self.rate=0
 def load(self,f):
  with wave.open(str(f)) as w:
   self.rate=w.getframerate();self.length=w.getnframes()/self.rate
   if w.getsampwidth()!=2 or self.length<0.3 or self.length>90:raise ValueError
   import array
   a=array.array('h',w.readframes(w.getnframes()))
   step=max(1,len(a)//250)
   bars=[max(abs(min(a[i:i+step])),max(a[i:i+step])) for i in range(0,len(a),step)]
   self.bars=[(b/max(1,max(bars)))**.74 for b in bars]
  self.at=0;self.path=f;self.update()
 def paintEvent(self,e):
  p=QPainter(self);p.setRenderHint(QPainter.Antialiasing)
  w=self.width();h=self.height()
  for i in range(13):
   p.setPen(QPen(QColor('#243650'),1));p.drawLine(i*(w-1)//12,3,i*(w-1)//12,h-3)
  if not self.bars:
   p.setPen(QColor(MUTE));p.setFont(font(16));p.drawText(self.rect(),Qt.AlignCenter,'Ses dalgası burada görünecek');p.end();return
  n=len(self.bars)
  for i,b in enumerate(self.bars):
   x=(i+.5)*w/n;v=max(1,b*(h*.47))
   p.setPen(QPen(QColor(INK if i/n<self.at else self.col),max(1.3,w/n*.60),Qt.SolidLine,Qt.RoundCap));p.drawLine(QPointF(x,h/2-v),QPointF(x,h/2+v))
  if self.at>0:
   x=self.at*w;p.setPen(QPen(QColor(INK),1.6));p.drawLine(QPointF(x,1),QPointF(x,h-1))
  p.end()
class Main(QWidget):
 def __init__(self):
  super().__init__();self.setWindowTitle('Vernar Voice  •  Ses Atölyesi');self.setFixedSize(1280,720)
  self.setStyleSheet('QWidget{background:#0a101c;color:#f1f6ff} QLabel{background:transparent} QToolTip{font-size:16px} QTextEdit,QLineEdit{border:1px solid #38506c;background:#0a1423;border-radius:9px;padding:8px;color:white;selection-background-color:#1c6197;} QTextEdit:focus,QLineEdit:focus{border:2px solid #57cfff;padding:7px} QCheckBox{background:transparent;color:#dce6fa} QCheckBox::indicator{width:20px;height:20px} QCheckBox::indicator:unchecked{border:1px solid #697e9d;border-radius:5px;background:#0b1423} QCheckBox::indicator:checked{background:#56e1c1;border:4px solid #30655d;border-radius:5px}')
  self.parts={};self.pages=[];self.buttons={};self.busy=False;self.ready=Path('motor/hazir').exists();self.proc=None;self.player=None;self.logs=[];self.ref=None;self.output=None;self.pulse=0
  self.timer=QTimer(self);self.timer.timeout.connect(self.tick);self.timer.start(33)
  self.lab(self,'brand','VERNAR',32,22,175,32,24,INK,True)
  self.lab(self,'tech','T E C H',34,53,175,23,15,BLUE,True)
  self.lab(self,'head','Ses Atölyesi',262,19,400,52,31,INK,True)
  self.lab(self,'state','',802,24,432,46,17,MINT,True).setAlignment(Qt.AlignRight|Qt.AlignVCenter)
  for i,t in enumerate(['Başlangıç','Kurulum','Ses Stüdyosu','Çıktılar']):
   w=QWidget(self);w.setGeometry(234,92,1046,628);w.setStyleSheet('background:transparent');self.pages.append(w)
   self.btn(self,'tab'+str(i),f'0{i+1}    '+t,17,142+i*61,202,48,lambda checked=False,j=i:self.go(j),'nav')
  self.lab(self,'local','YEREL MOTOR',32,582,188,29,14,MUTE,True)
  self.lab(self,'md','VoxCPM2',31,611,200,32,23,INK,True)
  self.lab(self,'mode','Windows  /  CUDA',32,650,180,28,16,BLUE)
  self.pageIntro();self.pageSetup();self.pageStudio();self.pageFiles()
  self.go(2 if self.ready else 0)
 def paintEvent(self,e):
  p=QPainter(self);p.fillRect(self.rect(),QColor(DARK));p.fillRect(0,0,234,720,QColor('#0d1626'))
  p.fillRect(233,0,1,720,QColor(LINE));p.fillRect(235,91,1045,1,QColor(LINE));p.end()
 def tick(self):
  if self.player:
   v=(time.perf_counter()-self.start)/self.player.length
   self.player.at=min(1,v);self.player.update()
   if v>=1:self.player=None
  if self.busy:
   self.pulse=(self.pulse+1)%60;self.parts['state'].setText(self.stage+'  '+('•'*(1+self.pulse//20)))
 def add(self,k,w,x,y,a,b):
  w.setGeometry(x,y,a,b);self.parts[k]=w;return w
 def lab(self,c,k,t,x,y,w,h,n=18,col=INK,b=False,mono=False):
  z=QLabel(t,c);z.setFont(font(n,b,mono));z.setStyleSheet('color:'+col+';background:transparent');z.setTextFormat(Qt.PlainText);return self.add(k,z,x,y,w,h)
 def btn(self,c,k,t,x,y,w,h,fn,kind='sec'):
  z=QPushButton(t,c);z.setCursor(Qt.PointingHandCursor);z.clicked.connect(fn);z.setFont(font(17,True));self.buttons[k]=kind;self.add(k,z,x,y,w,h);self.style(k);return z
 def style(self,k,active=False):
  kind=self.buttons[k];c=self.parts[k];bg,fg,border,hover={'nav':('#0d1626',MUTE,'#0d1626','#1a2c46'),'sec':('#1d304a',INK,'#344d6d','#284666'),'cta':(BLUE,'#06182e',BLUE,'#9deaff'),'play':('#143d42',MINT,'#285358','#1a5558'),'file':('#131f33',INK,LINE,'#1c3352')}[kind]
  if active:bg,fg,border,hover='#123858',BLUE,'#265477','#174369'
  extra='text-align:left;padding-left:15px;' if kind in ['nav','file'] else ''
  c.setStyleSheet('QPushButton{'+extra+'background:'+bg+';color:'+fg+';border:1px solid '+border+';border-radius:9px;} QPushButton:hover{background:'+hover+'} QPushButton:pressed{background:#2584b0;color:white} QPushButton:disabled{background:#1b2a41;color:#8092ac;border:1px solid #30435e}')
 def card(self,c,x,y,w,h):
  z=QFrame(c);z.setGeometry(x,y,w,h);z.setStyleSheet('background:'+CARD+';border:1px solid '+LINE+';border-radius:15px;')
 def sub(self,c,k,t,x,y,w=500):return self.lab(c,k,t,x,y,w,35,23,INK,True)
 def go(self,j):
  for i,p in enumerate(self.pages):p.setVisible(i==j);self.style('tab'+str(i),i==j)
  self.page=j
  if j==3:self.files()
  if j==2:self.listrefs()
  self.parts['head'].setText(['Ses Atölyesi','Sistem ve kurulum','Ses Stüdyosu','Ses dosyaları'][j])
  self.state()
 def state(self):
  if not self.busy:self.parts['state'].setText('●   Yerel motor hazır' if self.ready else '○   Kurulum gerekli')
 def pageIntro(self):
  c=self.pages[0];self.card(c,28,22,990,580)
  self.lab(c,'sub','BAŞLANGIÇ     /     WINDOWS',58,42,700,30,15,BLUE,True)
  self.sub(c,'pack','Vernar-Voice-Windows.zip',58,86,393)
  self.lab(c,'expand','Tümünü ayıkla    →    Ses',58,132,420,35,20,MINT,True)
  self.pack=[]
  for i,name in enumerate(['Baslat.cmd','atolye.py','kur.py','uret.py','paketler.txt','kontrol.json','Kayitlar']):
   if Path(name).exists():
    self.pack.append(name);self.btn(c,'doc'+str(i),'  '+name,58,188+i*49,348,41,lambda check=False,t=name:self.inspect(t),'file')
  self.sub(c,'docname','',453,88,508)
  self.lab(c,'docinfo','',453,139,528,229,20,INK).setWordWrap(True)
  self.lab(c,'pyt','Python 3.11   •   Windows x64',453,388,530,43,21,BLUE,True)
  self.lab(c,'where','python.org   /   Downloads   /   Windows',453,436,536,38,18,MUTE)
  self.btn(c,'next','Kuruluma geç    →',731,520,248,55,lambda:self.go(1),'cta')
  self.inspect('Baslat.cmd')
 def inspect(self,t):
  for i,n in enumerate(self.pack):self.style('doc'+str(i),n==t)
  self.parts['docname'].setText(t)
  msg={'Baslat.cmd':'Klasörü açtıktan sonra bu dosyaya çift tıklayın.\n\nPython Launcher ile Python 3.11 aranır. İlk açılışta arayüz ve paket yöneticisi kurulur.\n\nBu pencere açılana kadar bekleyin.','Kayitlar':'Kendi ses örneğinizi bu klasöre kopyalayın.\n\nWAV  •  16 bit PCM  •  Tercihen mono\n\nTek konuşmacı, temiz ve müziksiz bir kayıt seçin.','atolye.py':'Ekranda gördüğünüz Türkçe arayüz. Ses dosyalarınızı seçip metni girebilir ve sonuçları dinleyebilirsiniz.','kur.py':'Modeli ve gerekli kütüphaneleri kurar. İnternet bağlantısı ilk kurulumda gereklidir.','uret.py':'VoxCPM2 ile yerel ses üretimi. Dinleme kopyaları Ciktilar klasörüne yazılır.','paketler.txt':'Ses motoru için kullanılan Python paketlerinin sürüm listesi.','kontrol.json':'İndirilen model dosyalarının doğruluğunu denetlemek için kullanılan özetler.'}
  self.parts['docinfo'].setText(msg[t])
 def pageSetup(self):
  c=self.pages[1];self.card(c,28,22,990,228);self.card(c,28,269,990,333)
  self.sub(c,'sys','Sistem kontrolü',55,42)
  self.btn(c,'test','Sistemi kontrol et',765,43,219,47,self.check,'sec')
  for i,t in enumerate(['Ekran kartı','Video belleği','Boş disk alanı']):
   x=[55,537,769][i];self.lab(c,'k'+str(i),t,x,106,215,24,16,MUTE,True)
   self.lab(c,'v'+str(i),'—',x,135,[480,220,225][i],43,21,INK,True)
  self.lab(c,'path','Windows x64     /     Python 3.11     /     NVIDIA CUDA',55,193,920,30,17,BLUE)
  self.sub(c,'set','Model kurulumu',55,288)
  self.lab(c,'hf','Hugging Face    /    openbmb/VoxCPM2    •    4,96 GB',55,333,908,30,18,MUTE)
  self.btn(c,'setup','Kurulumu başlat',761,296,222,51,self.install,'cta')
  self.log=QPlainTextEdit(c);self.log.setReadOnly(True);self.log.setGeometry(55,379,927,190);self.log.setFont(font(18,False,True))
  self.log.setStyleSheet('background:#09121f;color:#78e6ce;border:none;padding:12px;border-radius:10px')
  self.log.setPlainText('Sistem kontrolünden sonra kurulumu başlatın.')
  self.parts['setup'].setEnabled(False)
 def check(self):
  try:
   gpu= subprocess.check_output(['nvidia-smi','--query-gpu=name,memory.total','--format=csv,noheader,nounits'],creationflags=0x08000000,timeout=8).decode().splitlines()[0].split(',')
   name=gpu[0];mem=f'{int(gpu[1])/1024:.1f} GB'; self.parts['setup'].setEnabled(not self.busy)
  except Exception:name='NVIDIA sürücüsünü kontrol edin';mem='—'
  for i,t in enumerate([name,mem,'%.1f GB'%(shutil.disk_usage(D).free/1e9)]):self.parts['v'+str(i)].setText(t)
  self.log.setPlainText('Model ve paketler için en az 20 GB boş alan önerilir.\nÖnceden indirilen dosyalar varsa doğrulanır.')
 def install(self):
  if self.busy:return
  self.busy=True;self.stage='Kuruluyor';self.log.clear();self.parts['setup'].setEnabled(False)
  self.loader=QProcess(self);self.loader.setWorkingDirectory(str(D))
  self.loader.readyReadStandardOutput.connect(lambda:self.log.appendPlainText(bytes(self.loader.readAllStandardOutput()).decode('utf8','replace').rstrip()))
  self.loader.setStandardErrorFile(str(D/'kurulum.log'))
  self.loader.finished.connect(self.installed)
  self.loader.start(sys.executable,['-u','kur.py'])
 def installed(self,code,*a):
  self.busy=False;self.ready=code==0;self.state();self.parts['setup'].setEnabled(True)
  if not self.ready:self.log.appendPlainText('Kurulum tamamlanamadı. Ayrıntılar için kurulum.log dosyasını açın.')
  else:self.parts['setup'].setText('Yeniden denetle')

 def pageStudio(self):
  c=self.pages[2];self.card(c,28,20,273,582);self.card(c,318,20,700,240);self.card(c,318,277,700,325)
  self.sub(c,'refTitle','Kayıtlar',48,40)
  self.lab(c,'reffolder','Kayitlar  /  WAV',49,83,245,27,16,BLUE,True)
  self.rbtn=[]
  for i in range(5):
   self.rbtn.append(self.btn(c,'ref'+str(i),'',45,125+i*52,238,44,lambda _,i=i:self.pick(self.refs[i]),'file'))
  self.btn(c,'more','+   WAV seç',45,397,238,46,self.choose)
  self.lab(c,'tip','Tek konuşmacı\n16 bit PCM WAV\nTemiz ve müziksiz',49,464,233,102,17,MUTE)
  self.sub(c,'reffile','Referans ses',341,32,390)
  self.lab(c,'reftime','',721,34,135,32,16,BLUE,True)
  self.btn(c,'playref','▶   Dinle',864,33,130,40,lambda:self.play(self.rwave))
  self.rwave=self.add('rwave',Wave(c,BLUE),342,83,651,50)
  self.lab(c,'srcTitle','Kayıtta ne söyleniyor?',342,138,615,27,16,MUTE,True)
  self.src=self.add('src',QTextEdit(c),340,169,654,77);self.src.setFont(font(17));self.src.setAcceptRichText(False);self.src.setPlaceholderText('Duyduğunuz sözleri aynen yazın.')
  self.sub(c,'target','Yeni metin',340,286,399)
  self.lab(c,'count','0 / 200',886,290,120,29,16,MUTE)
  self.dst=self.add('dst',QTextEdit(c),340,329,654,80);self.dst.setFont(font(20));self.dst.setAcceptRichText(False);self.dst.setPlaceholderText('Sesin okumasını istediğiniz yeni cümle…')
  self.dst.textChanged.connect(lambda:self.parts['count'].setText(str(len(self.dst.toPlainText()))+' / 200'))
  self.name=self.add('name',QLineEdit('deneme',c),340,421,175,42);self.name.setFont(font(17))
  self.lab(c,'suffix','.wav',520,421,60,42,17,MUTE)
  self.permission=self.add('yes',QCheckBox('  Kendi sesim veya izinli bir örnek',c),590,421,410,42);self.permission.setFont(font(17))
  self.btn(c,'make','Ses üret   →',340,478,175,48,self.generate,'cta')
  self.lab(c,'status','Önce soldan bir kayıt seçin.',532,474,466,52,16,MINT,True).setWordWrap(True)
  self.owave=self.add('owave',Wave(c,MINT),341,541,495,42)
  self.btn(c,'playout','▶   Sonuç',849,537,144,48,lambda:self.play(self.owave),'play')
 def status(self,t):self.parts['status'].setText(t)
 def listrefs(self):
  self.refs=sorted(Path('Kayitlar').glob('*.wav'),key=lambda f:(f.name=='Ornek.wav',f.name))
  for i,b in enumerate(self.rbtn):
   b.setVisible(i<len(self.refs))
   if i<len(self.refs):b.setText(('  Örnek ses' if self.refs[i].name=='Ornek.wav' else '  '+self.refs[i].name[:20]));self.style('ref'+str(i),self.refs[i]==self.ref)
 def choose(self):
  f=QFileDialog.getOpenFileName(self,'WAV seç',str(D/'Kayitlar'),'Ses (*.wav)')[0]
  if f:self.pick(Path(f))
 def pick(self,f):
  if self.busy:return
  try:self.rwave.load(f)
  except Exception:self.status('16 bit PCM WAV seçin. Kayıt açılamadı.');return
  self.ref=f;self.listrefs();self.permission.setChecked(False)
  self.parts['reffile'].setText(f.name[:27]);self.parts['reftime'].setText('%.2f sn'%self.rwave.length)
  txt=f.with_suffix('.txt');self.src.setPlainText(txt.read_text(encoding='utf-8-sig') if txt.is_file() else '')
  self.status('Referans seçildi. Metni kontrol edin.')
 def play(self,w):
  if not w.path:return
  winsound.PlaySound(str(w.path),winsound.SND_FILENAME|winsound.SND_ASYNC|winsound.SND_NODEFAULT)
  self.player=w;self.start=time.perf_counter()
 def generate(self):
  if self.busy:return
  if not self.ready:self.status('Önce Kurulum sayfasına gidin.');return
  if not self.ref or not self.permission.isChecked():self.status('Kayıt seçin ve kullanım iznini onaylayın.');return
  src=self.src.toPlainText().strip();txt=self.dst.toPlainText().strip();n=self.name.text().strip()
  if not src or not txt or len(txt)>200 or len(src)>420:self.status('İki metni de kontrol edin. Yeni metin en çok 200 karakter.');return
  if not re.fullmatch(r'[\w\- ]{1,36}',n):self.status('Ad için yalnızca harf, rakam, boşluk ve tire kullanın.');return
  self.target=Path('Ciktilar')/(n+'.wav')
  if self.target.exists():self.status('Bu ad kullanılmış. Yeni bir dosya adı seçin.');return
  self.busy=True;self.stage='Hazırlanıyor';self.status('Motor başlatılıyor…');self.parts['make'].setEnabled(False)
  if self.proc is None or self.proc.state()==QProcess.NotRunning:
   self.proc=QProcess(self);self.proc.setWorkingDirectory(str(D))
   self.proc.setStandardErrorFile(str(D/'ses-motoru.log'));self.proc.readyReadStandardOutput.connect(self.progress)
   self.proc.finished.connect(self.ended)
   self.proc.start(str(D/'motor/Scripts/python.exe'),['-X','utf8','-u','uret.py'])
  self.proc.write((json.dumps(dict(ref=str(self.ref),text=txt,src=src,out=str(self.target)))+'\n').encode('ascii'))
 def progress(self):
  while self.proc.canReadLine():
   t=bytes(self.proc.readLine()).decode('utf8','replace').strip()
   if t.startswith(('Model yükleniyor','Üretiliyor')):self.stage=t;self.status(t+'…')
   if t.startswith(('Bitti','Hata')):
    self.parts['make'].setEnabled(True);self.busy=False;self.state()
    if t.startswith('Bitti'):
     self.owave.load(self.target);self.status(self.target.name+'    /    %.2f sn    /    48 kHz'%self.owave.length)
     if self.page==3:self.files()
    else:self.status('Üretim hatası. ses-motoru.log dosyasına bakın.')
 def ended(self,*a):
  if self.busy:self.busy=False;self.state();self.parts['make'].setEnabled(True);self.status('Ses motoru kapandı. Hata günlüğünü kontrol edin.')
 def pageFiles(self):
  c=self.pages[3];self.card(c,28,20,990,582);self.sub(c,'ft','Ciktilar   /   WAV',58,48)
  self.btn(c,'open','Klasörü aç   ↗',762,47,226,50,lambda:os.startfile(str(D/'Ciktilar')),'cta')
  self.lab(c,'fileinfo','Yeni kayıtlar en üstte görünür.',58,96,670,29,17,MUTE)
  self.fbtn=[]
  for i in range(5):self.fbtn.append(self.btn(c,'f'+str(i),'',55,148+i*61,934,51,lambda _,i=i:self.selected(i),'file'))
  self.fwave=self.add('fwave',Wave(c,MINT),58,492,705,66)
  self.btn(c,'playfile','▶   Dinle',805,495,184,55,lambda:self.play(self.fwave),'play')
 def files(self):
  self.outputs=sorted(Path('Ciktilar').glob('*.wav'),key=lambda f:-f.stat().st_mtime)
  for i,b in enumerate(self.fbtn):
   b.setVisible(i<len(self.outputs))
   if i<len(self.outputs):
    f=self.outputs[i]
    try:
     with wave.open(str(f)) as w:b.setText('  '+f.name+'       /       %.2f sn       /       %.1f kHz       /       %d bit'%(w.getnframes()/w.getframerate(),w.getframerate()/1000,w.getsampwidth()*8))
    except Exception:b.setText(f.name[:35])
    self.style('f'+str(i),False)
  self.parts['fileinfo'].setText(f'{len(self.outputs)} kayıt     •     Son beş dosya     /     Tümü için klasörü açın.')
  if self.outputs:self.selected(0)
 def selected(self,i):
  for j in range(5):self.style('f'+str(j),j==i)
  try:self.fwave.load(self.outputs[i])
  except Exception:self.parts['fileinfo'].setText('Bu dosya okunamadı.')
 def closeEvent(self,e):
  if self.busy:e.ignore();return
  if self.proc and self.proc.state()!=QProcess.NotRunning:self.proc.closeWriteChannel();self.proc.waitForFinished(2000)
  e.accept()
if __name__=='__main__':
 app=QApplication(sys.argv);m=Main();m.show();sys.exit(app.exec())
