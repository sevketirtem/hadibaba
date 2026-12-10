# Film Üretim Kuralları (Hadi vs Yürü)

Amaç: sınırlı Vertex kredisini (₺14.694, 28 Ocak 2027'de biter) **dandik hatalara** harcamamak. Her "film üret" isteğinde bu dosya baştan sona okunur ve sırayla uygulanır.

## 0. Sahibinin kuralları (değişmez)
1. **Ücretli üretimden (Veo, Lyria, görsel) önce maliyeti yaz ve açık "evet" al.** "Krediyi kullan" demek her üretime onay değildir. Para faydalı işe gider.
2. **Aynı içeriği silip yeniden yeniden üretme.** Tekrar üretim yalnızca sahibi isterse, tek sahne için, maliyeti söyleyerek.
3. **Sahibi iptal derse hemen dur.** İptalden sonra yeni üretim başlatma.
4. Yayın (YouTube, Instagram vb.) için ayrıca onay: "bas / her yerde bas" denmeden yayınlanmaz.
5. Para sahibin kendi cebinden harcanmaz; yalnızca deneme kredisi.

## 1. Kalite standardı: "gerçek film"
Sahibi "film üret" dediğinde hedef: **gerçek oyuncu görünümü + dudak uyumlu gerçek ses + ortam sesi + altyazısız**. Çizgi film görünümü, üstüne bindirilmiş yapay ses ve altyazı **kabul edilmez** (ilk deneme tam böyle çöpe gitti, ≈₺1.000).

### Görüntü
- Çizgi referans (`ref-hadi.png`) Veo'ya doğrudan verilirse çizgi film çıkar. **Önce gerçekçi portre referansı üret** (`gercek_portre.yml`, Nano Banana Pro / `gemini-3-pro-image-preview`), sahibi görsün, sonra filmde onu kullan. Hazır: `assets/kart/gercek-hadi.png`, `assets/kart/gercek-yuru.png`.
- Karakter sabitleri: **Hadi** yuvarlak yüzlü, tombul, kalın siyah bıyık, **gözlüksüz**. **Yürü** zayıf, dikdörtgen gözlüklü, şakakları kırlaşmış, siyah bıyık, ifadesiz.
- **Bir sahnede tek karakter.** İki karakter aynı karede olursa tasarım bozuluyor.
- Kostüm her sahnede aynı cümleyle yazılır (aynı üniforma, aynı kep). Gerçek ülke adı, bayrak, arma, forma, yazı yok.
- Konuşan karakter kameraya dönük, ağzı net görünür olsun (dudak uyumu için). Konuşmadığında ağzı kapalı yazılır.

### Ses
- **Gerçek filmde ses Veo'nun kendisinden gelir** (`VEO_SES=1`, `generateAudio: true`). Replik istemde tırnak içinde, ses tarifiyle yazılır: `says in a low, dry, deadpan Istanbul Turkish voice: "..."`. Ortam sesi de yazılır (rüzgâr, kum, uzak otobüs).
- **Ayrı TTS sesini videonun üstüne bindirme.** Dudak uyumu bozuluyor, ortam sesi kayboluyor, "yapay" duyuluyor. (Gemini TTS yalnızca çizgi film/podcast içindir.)
- Her sahne 8 sn üretilir; konuşma bitişine göre kesilir (ses seviyesi/yoğunluk analiziyle), son 0,12 sn ses kısılır, sahne başına `loudnorm`, sonunda genel `loudnorm`.

### Altyazı
- Sahibi altyazı istemiyor. Veo "no subtitles" yazılsa bile **kendiliğinden yazı basabilir** (örn. "ouu Haidi"). **Her sahnenin alt şeridi kontrol edilir**; yazı varsa kadraj dışına alınır (üstten %82 kırp + ölçekle).
- Duvarda "çizik" istenirse "vertical chalk tally marks, groups of four crossed by a diagonal" yazılır; yoksa rakam çıkar.

## 2. Üretim sırası (para harcama adımları ★)
1. Senaryo + replikler + sahne istemleri yazılır (ücretsiz). Sahibine kısaca gösterilir.
2. ★ Gerekirse gerçekçi portre (≈₺0,5/görsel). Sahibi görür.
3. ★ **Tek sahne denemesi** (en zor sahne, ≈₺140, Veo 3.1 Standard 8 sn). Dudak uyumu + Türkçe + altyazı yok mu bakılır. Sahibi onaylamadan tam üretime geçilmez.
4. ★ Tam üretim: sahne sayısı × ≈₺140 (7 sahne ≈ ₺1.000). **Maliyet söylenir, evet beklenir.**
5. Birleştirme (ücretsiz, ffmpeg): kes, kadrajla, `loudnorm`, yatay + dikey.
6. Kontrol (aşağıdaki liste) → sahibine önizleme → onay → yayın.

## 3. Teknik tuzaklar (bu oturumda yaşananlar)
| Hata | Sonuç | Kural |
|---|---|---|
| Çıktı adımında `cp a b c && ...` bir dosya yoktu (`baslik.json`), adım çöktü | ₺1.000'lık sahneler kayboldu | Çıktı dalına koyma adımı `set +e` ile, dosya yoksa bile çökmeden çalışır. **Sahneler üretilir üretilmez dala push edilir**, birleştirme sonra yapılır. |
| `gh` / `GH_TOKEN` geçersiz, API ile iş akışı tetiklenemiyor | Tetikleme yapılamadı | İş akışlarına `push` tetikleyicisi koy (`tetik/*.txt` değişince çalışır). Dosyayı commit'leyip push etmek yeter. |
| İptal edilen çalışmanın `if: always()` adımı yine çalıştı | Sahneler beklenmedik dalda çıktı (iyi şans) | İptal ≠ silme; çıktı dalını kontrol et, üretilmiş dosyaları kurtar. Yeniden üretmeden önce **dalları ve ara klasörleri ara**. |
| Yeni çalışma aynı çıktı dalını `-f` ile ezdi | Eski sahneler ezilebilirdi | Her denemeye **ayrı dal adı** ver; kurtarılan dosyaları hemen yerel kopyala. |
| `komedi_film.py` içe aktarılınca `main()` çalışıyor | Test edilemedi | Yeni script'lerde `if __name__ == "__main__"` kullan. |
| `veo_video.py` `generateAudio: False` sabit | Sessiz sahneler | `VEO_SES=1` ile açılır; `VERTEX_VIDEO_MODEL=veo-3.1-generate-001` (Standard). |

## 4. Üretimden önce kontrol listesi
- [ ] Maliyet sahibine yazıldı ve **evet** alındı mı?
- [ ] Aynı içerik daha önce üretilmiş mi? (dallar: `siper-cikti`, `siper2-cikti`, `film-cikti`, `gercek-portre`, `*-yayin-*`; yerel ara klasörler) Varsa **yeniden üretme**, kurtar.
- [ ] Portre referansları gerçekçi ve sahibi tarafından görüldü mü?
- [ ] İstemlerde replik (tırnaklı), ses tarifi, ortam sesi, "tek karakter", "no subtitles" var mı?
- [ ] Çıktı adımı çökmeye dayanıklı mı, sahneler hemen dala gidiyor mu?
- [ ] Tek sahne denemesi onaylandı mı?

## 5. Üretimden sonra kontrol listesi
- [ ] Her sahneden kare ızgarası: karakter tutarlı mı (gözlük, bıyık, kep)?
- [ ] Alt şerit taraması: gömülü altyazı var mı? Varsa kadrajla kaldır.
- [ ] Ses: her sahnede konuşma var mı, seviyeler dengeli mi (hedef -16 LUFS)?
- [ ] Süre: konuşma kesilmedi, ölü hava yok.
- [ ] Sahibine yatay + dikey önizleme gönder, **onay almadan yayınlama**.

## 6. Referans: "Siper" filmi (10 Aralık 2026)
- 7 sahne, 48 sn, Veo 3.1 Standard, Veo'nun kendi sesi, altyazısız. Spec: `video/film/siper2.json`, script: `scripts/gercek_film2.py`, iş akışı: `.github/workflows/gercek_film.yml`.
- Toplam harcama ≈ ₺2.000+ (ilk sessiz/TTS deneme ≈ ₺1.000; sesli üretim ≈ ₺1.000; yarıda iptal edilen yeniden üretim; iptal edilen tek sahne denemesi). Kullanılabilir sonuç sesli üretimden kurtarıldı.
- Sorumluluk dersi: sahibi "film üret" dedi, tek bir iyi film beklendi; üstüne üstüne üretim bütçeyi yedi. **Önce tek sahne, sonra onay, sonra tam üretim.**
