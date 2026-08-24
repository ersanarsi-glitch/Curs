# Ege Demir Solar — A5 El İlanı (Matbaa Baskı Paketi)

Bu klasör, **Ege Demir Solar** el ilanının matbaaya teslim edilecek baskı dosyalarını içerir.

## Matbaaya verilecek dosya

| Dosya | Açıklama |
|---|---|
| `output/EgeDemirSolar_ElIlani_A5_Baski.pdf` | **Asıl baskı dosyası** — CMYK, 3 mm bleed, crop marks, gömülü fontlar |
| `output/EgeDemirSolar_ElIlani_A5_TrimOnizleme.png` | Kesim sonrası görünüm (önizleme, baskı için değil) |
| `output/EgeDemirSolar_ElIlani_A5_Onizleme.png` | Crop marks dahil önizleme |

## Baskı spesifikasyonu

| Özellik | Değer |
|---|---|
| Ürün | El ilanı (flyer), tek yüz |
| Kesim (trim) | **148 × 210 mm** (ISO A5) |
| Taşma (bleed) | **3 mm** her kenar |
| Dosya / media | 174 × 236 mm (bleed + crop mark payı) |
| Renk | **CMYK** |
| Çözünürlük | Görseller **300 DPI** |
| Font | Montserrat (PDF içine gömülü) |
| Önerilen kağıt | 135–170 gsm kuşe (mat veya parlak) / 150 gsm mat kuşe yaygın tercih |
| Önerilen baskı | Ofset veya dijital toner |

## Matbaa kontrol listesi

- [x] Gerçek boyutta (A5) tasarım
- [x] 3 mm taşma payı (arka plan / footer / hero bleed’e uzar)
- [x] Güvenli alan: kritik metinler kesimden ≥ 5 mm içeride
- [x] CMYK renkler (vektör metin/ikon + CMYK hero)
- [x] 300 DPI görsel
- [x] Fontlar gömülü
- [x] Crop / kesim işaretleri
- [x] Yazım düzeltmesi: “Atın Atın” → “Atın”

## İçerik

- Marka: Ege Demir Solar — ENERJİMİZ GELECEĞE
- Başlık: Güneşin gücünü keşfedin ve faturalardan kurtulun
- 4 fayda: tasarruf, yeşil enerji, mülk değeri, enerji bağımsızlığı
- İletişim: +90 536 239 54 01 · www.egedemirsolar.com · info@egedemirsolar.com

## Yeniden üretmek

```bash
python3 el-ilani/scripts/generate_flyer.py
```

Gereksinimler: `reportlab`, `pillow`, `pymupdf`

## Matbaaya not

PDF’deki dış kenardaki ince yazı ve crop marks **kesime dahil değildir**; yalnızca montaj/referans içindir. Kesim `148×210 mm` trim kutusundan yapılır. Bleed alanı kesilip atılır.
