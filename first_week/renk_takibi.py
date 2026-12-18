import sys
from pathlib import Path
import cv2
import numpy as np

DESTEKLENEN_UZANTILAR = {".jpg", ".jpeg", ".png", ".webp"}
MIN_KONTUR_ALANI = 500

RENK_ARALIKLARI = {
    "kirmizi": [
        (np.array([0, 100, 60], dtype=np.uint8), np.array([10, 255, 255], dtype=np.uint8)),
        (np.array([170, 100, 60], dtype=np.uint8), np.array([179, 255, 255], dtype=np.uint8)),
    ],
    "mavi": [
        (np.array([100, 95, 55], dtype=np.uint8), np.array([130, 255, 255], dtype=np.uint8)),
    ],
    "yesil": [
        (np.array([35, 70, 35], dtype=np.uint8), np.array([80, 255, 255], dtype=np.uint8)),
    ],
    "sari": [
        (np.array([19, 95, 55], dtype=np.uint8), np.array([35, 255, 255], dtype=np.uint8)),
    ],
}


def goruntuyu_oku(dosya_yolu: Path) -> np.ndarray:
    if dosya_yolu.suffix.lower() not in DESTEKLENEN_UZANTILAR:
        raise ValueError(
            f"Desteklenmeyen dosya türü: '{dosya_yolu.suffix}'. "
            "Lütfen JPG, PNG veya WebP uzantılı bir dosya verin."
        )
    if not dosya_yolu.is_file():
        raise FileNotFoundError(f"Dosya bulunamadı: {dosya_yolu}")

    veri = np.fromfile(str(dosya_yolu), dtype=np.uint8)
    goruntu = cv2.imdecode(veri, cv2.IMREAD_COLOR)
    if goruntu is None:
        raise ValueError(f"Görüntü dosyası okunamadı veya bozuk: {dosya_yolu}")
    return goruntu


def main() -> None:
    if len(sys.argv) < 2:
        print("Hata: Lütfen bir JPG, PNG veya WebP dosya yolu girin.")
        print("Kullanım: python renk_takibi.py <dosya_yolu> [kirmizi|mavi|yesil|sari] [--bekle <milisaniye>]")
        sys.exit(1)

    dosya_yolu = Path(sys.argv[1])
    renk = "kirmizi"
    bekleme_ms = 0
    kalan = sys.argv[2:]
    if kalan and not kalan[0].startswith("--"):
        renk = kalan[0].lower()
        kalan = kalan[1:]

    if renk not in RENK_ARALIKLARI:
        gecerli = ", ".join(RENK_ARALIKLARI.keys())
        print(f"Hata: Desteklenmeyen renk seçeneği: '{renk}'. Geçerli renkler: {gecerli}")
        sys.exit(1)

    if len(kalan) >= 2 and kalan[0] == "--bekle":
        try:
            bekleme_ms = max(0, int(kalan[1]))
        except ValueError:
            print("Hata: --bekle parametresi tam sayı (milisaniye) olmalıdır.")
            sys.exit(1)

    try:
        bgr = goruntuyu_oku(dosya_yolu)
    except (FileNotFoundError, ValueError, OSError) as hata:
        print(f"Hata: {hata}")
        sys.exit(1)

    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)

    maske = np.zeros(hsv.shape[:2], dtype=np.uint8)
    for alt_sinir, ust_sinir in RENK_ARALIKLARI[renk]:
        maske = cv2.bitwise_or(maske, cv2.inRange(hsv, alt_sinir, ust_sinir))

    yukseklik, genislik = bgr.shape[:2]
    eslesen_piksel = int(np.count_nonzero(maske))
    print(f"Dosya okundu: {dosya_yolu} ({genislik}x{yukseklik}) | Renk: {renk}")
    print(f"{renk.capitalize()} maske piksel sayısı: {eslesen_piksel}")

    konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    gecerli_konturlar = [k for k in konturlar if cv2.contourArea(k) >= MIN_KONTUR_ALANI]

    sonuc = bgr.copy()
    if gecerli_konturlar:
        en_buyuk = max(gecerli_konturlar, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(en_buyuk)
        merkez_x, merkez_y = x + w // 2, y + h // 2
        cv2.rectangle(sonuc, (x, y), (x + w, y + h), (255, 0, 255), 3)
        cv2.circle(sonuc, (merkez_x, merkez_y), 6, (255, 0, 255), -1)
        print(f"En büyük bölge bulundu: kutu=({x}, {y}, {w}x{h}), merkez=({merkez_x}, {merkez_y})")
    else:
        print(f"Uygun bölge bulunamadı (alan >= {MIN_KONTUR_ALANI}); fotoğraf kutusuz bırakıldı.")

    maske_cikti = dosya_yolu.parent / f"{dosya_yolu.stem}_{renk}_maske.png"
    sonuc_cikti = dosya_yolu.parent / f"{dosya_yolu.stem}_{renk}_sonuc.png"
    cv2.imencode(".png", maske)[1].tofile(str(maske_cikti))
    cv2.imencode(".png", sonuc)[1].tofile(str(sonuc_cikti))
    print(f"Kaydedildi: {maske_cikti} ve {sonuc_cikti}")

    cv2.imshow("Sonuc (Isaretli)", sonuc)
    cv2.imshow(f"Maske ({renk})", maske)
    cv2.waitKey(bekleme_ms)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
