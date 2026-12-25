# Vernar Voice · Ses Atölyesi

Vernar Voice, kısa bir ses kaydından yeni cümleler üretmek için [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) kullanan Türkçe bir Windows uygulamasıdır. İlk denemeyi paketteki sentetik sesle yapabilirsiniz. Kayıtlar ve ses üretimi bilgisayarınızda kalır.

[Windows paketini indir](https://github.com/VernarTech/Vernar-Voice/releases/latest/download/Vernar-Voice-Windows.zip) · [Sürümler ve SHA-256](https://github.com/VernarTech/Vernar-Voice/releases)

Eğitimde “Ses Atölyesi.zip” olarak görünen paket burada **Vernar-Voice-Windows.zip** adıyla sunuluyor. Arayüzdeki kurulum ve ses üretim adımları aynıdır. Kaynak kodundan çalıştırırsanız örnek kayıt ilk açılışta otomatik olarak yerleştirilir.

## Başlamadan önce

- Windows x64, Python 3.11 x64 ve Python Launcher gerekir. Terminalde `py -3.11 --version` komutuyla kontrol edin.
- Bu sürüm, CUDA 12.4 uyumlu güncel sürücü ve BF16 destekli NVIDIA ekran kartı gerektirir. RTX 4060 Ti 16 GB üzerinde denendi. CPU, AMD ve macOS desteği yoktur.
- İlk kurulum için internet ve en az 20 GB boş alan önerilir. Model ile Python paketleri ayrıca indirilir.

## İlk sesinizi üretin

1. ZIP dosyasını yazma izniniz olan bir klasöre tamamen çıkarın. Kaynak kodunu indirdiyseniz `Baslat.cmd` dosyasının bulunduğu klasörü açın.
2. **Baslat.cmd** dosyasına çift tıklayın. İlk açılışta arayüz kurulurken terminali açık bırakın.
3. **Kurulum → Sistemi kontrol et → Kurulumu başlat** adımlarını izleyin. Model dosyaları indirildikten sonra SHA-256 değerleri kontrol edilir.
4. **Ses Stüdyosu** sayfasında **Örnek ses** kaydını seçin. Üstte kaydın metni açılır. Alttaki alana en fazla 200 karakterlik yeni bir cümle yazın.
5. Kullanım iznini onaylayın, yeni bir dosya adı verin ve **Ses üret** düğmesine basın. İlk üretimde modelin belleğe yüklenmesini bekleyin.
6. **Sonuç** ile dinleyin. **Çıktılar → Klasörü aç** yoluyla `Ciktilar` klasöründeki 48 kHz, 16 bit WAV dosyanıza ulaşın.

## Kendi kaydınızla çalışın

Müziksiz, tek konuşmacılı, 5–10 saniyelik temiz bir PCM 16 bit WAV seçin. Mono önerilir. **WAV seç** düğmesini kullanabilir veya kaydı `Kayitlar` klasörüne koyabilirsiniz. Örneğin `Deneme.wav` yanına `Deneme.txt` adıyla UTF-8 metin kaydederseniz konuşma metni otomatik açılır. Duraklamalar dâhil kaydı dinleyin ve söylenen kelimeleri doğru yazdığınızdan emin olun.

Yalnızca kendi sesinizi veya sahibinden açık izin aldığınız kayıtları kullanın. Başkalarını yanıltacak taklitler yapmayın. Hata bildirirken kişisel ses dosyalarını ve özel bilgiler içeren günlükleri paylaşmayın.

## Sorun giderme

- **Arayüz açılmıyorsa** ZIP içinden çalıştırmadığınızı ve Python sürümünü kontrol edin.
- **Kurulum durduysa** `kurulum.log` dosyasını inceleyin. Doğrulaması başarısız olan model dosyasını başka dizine taşıyıp kurulumu yineleyin.
- **Üretim başarısızsa** kısa bir cümleyle tekrar deneyin, GPU belleği kullanan diğer uygulamaları kapatın ve `ses-motoru.log` dosyasına bakın.

## Proje ve kullanım koşulları

VERNAR TECH tarafından hazırlanan bağımsız bir arayüzdür. [VoxCPM kaynak kodu](https://github.com/OpenBMB/VoxCPM), [model dosyaları](https://huggingface.co/openbmb/VoxCPM2) ve üçüncü taraf bileşenlerin kendi kullanım koşulları geçerlidir.

## English

Vernar Voice is a Turkish-language Windows interface for running VoxCPM2 locally. Extract the archive, run `Baslat.cmd` with Python 3.11 x64 installed, then open **Kurulum** to install the engine. A compatible NVIDIA GPU with BF16 support is required. The included sample is synthetic. Only use voices you own or have explicit permission to use.
