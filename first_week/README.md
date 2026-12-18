# 1. Hafta: BGR'den HSV'ye Dönüşüm ve H Kanalı

Bu proje, verilen bir JPG, PNG veya WebP görüntüsünü okuyup BGR renk uzayından HSV renk uzayına çevirir, kaynak görüntüyü ve H (Hue / Ton) kanalını ekranda gösterir.

## Kurulum

`first_week` klasörü içinde sanal ortamı oluşturup bağımlılıkları kurun:

```powershell
cd first_week
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Çalıştırma

Örnek fotoğrafla çalıştırmak için (renk seçenekleri: `kirmizi`, `mavi`, `yesil`, `sari`):

```powershell
.\.venv\Scripts\python.exe renk_takibi.py ornek_foto.webp kirmizi
.\.venv\Scripts\python.exe renk_takibi.py mavi_defter.webp mavi
```

Program, maskeyi (`<dosya>_<renk>_maske.png`) ve en büyük kontur işaretlenmiş sonucu (`<dosya>_<renk>_sonuc.png`) ayrı görüntüler olarak kaydeder.

Pencerelerin belirli bir süre sonra otomatik kapanmasını isterseniz (örneğin 2 saniye):

```powershell
.\.venv\Scripts\python.exe renk_takibi.py ornek_foto.webp kirmizi --bekle 2000
```

## HSV Eşik Değişimi Notu

`yesil_yaprak.webp` üzerinde diğer tüm sınırlar (`H: 35–80`, `S: 70–255`, `V_max: 255`) sabit tutulup yalnızca `V_min` değeri `35` yerine `100` yapıldığında maskelenen piksel sayısı `57.359`'dan `4.045`'e düştü. Koyu yeşil yaprak yüzeyi düşük parlaklıkta kaldığı için elendi; yeşilde `V_min = 35` kullanmak tüm nesneyi korumak için gereklidir.

## OpenCV'de H (Ton) Kanalı Neden 0–179 Aralığındadır?

Standart HSV renk çemberinde ton (Hue) açısı 0°–360° arasındadır. OpenCV, görüntüyü 8-bit (`uint8`, 0–255) olarak sakladığı için 360 değeri tek bayta sığmaz; bu nedenle açılar ikiye bölünerek **0–179** aralığında tutulur:

- `0`: Kırmızı
- `30`: Sarı
- `60`: Yeşil
- `90`: Camgöbeği
- `120`: Mavi
- `150`: Mor
