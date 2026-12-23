# Gemini (veya başka model) ile bağımsız ikinci inceleme

Model/mod: en güncel Pro model; Deep Think görünüyorsa onu, yoksa en yüksek düşünme düzeyi. Deep Research'ü bu iş için kullanma (yüklenen makaleyi derin okumaz). Word dosyasını yükle; tablolar bozuk okunursa PDF de ekle. Menü adlarını o anki haberlerle teyit et.

## 1. tur (bizim bulgular verilmeden)

```
Ekteki makaleyi <DERGİ> dergisine gönderilmeden önce bağımsız olarak incelemeni istiyorum. Rolün: hem dergi editörü (desk review) hem de <ALAN> konusunda uzman bir hakem. Raporu Türkçe yaz; makaleden alıntıları İngilizce orijinaliyle ver.

Derginin bilinen kuralları:
<YÖNERGEDEN MADDELER: özet sınırı, Highlights, anahtar kelime, YZ beyanı, veri/kod>

Yapılacaklar:
1. KAPSAM UYUMU: masa başı ret riski (düşük/orta/yüksek) ve makalenin KENDİ bulgularıyla güçlendirme önerileri.
2. MASA BAŞI KONTROL: şablon kalıntıları, eksik beyanlar, bozuk cümleler, bölümler arası çelişkiler, metin–tablo uyumu.
3. SAYISAL TUTARLILIK (kodla hesapla, tahmin yürütme): her katsayı/SE çifti için t ve p (DK için df=T−1, küme için G−1); gözlem sayılarını yeniden kur; betimsel tablo iç tutarlılığı; şekil–tablo tutarlılığı; hesaplayamadığını "hesaplanamadı" yaz.
4. EKONOMETRİK DEĞERLENDİRME: tanımlama, sabit etkilerin emdiği varyans, kalıcılık/durağanlık, küçük T'de DK, GMM tasarımı, olay çalışması/DiD, çoklu test, güç. Her eleştiriye somut ek analiz; "zorunlu" ve "önerilen" diye ayır.
5. KAYNAKLAR: 2025 sonrası kaynakların künye ve aktarım doğruluğu; doğrulayamadığını "doğrulanamadı" yaz; asla uydurma.
6. YAPAY ZEKÂ YAZIM İZLERİ VE HUMANIZE: kelimeler, tekrar eden kalıplar, dönüşümlü ifadeler, terim kayması, boş önizleme cümleleri, gazeteci fiilleri, tekdüze ritim, anlatıcı sesi kayması; her biri için bölüm, alıntı, önerilen düzeltme. Sayılara, atıflara, terimlere dokunma. Nedensellik dilini ayrıca kontrol et.

Çıktı: 5 maddelik yönetici özeti ve karar; sonra 6 başlık; her bulgu: konum, sorun, kanıt, öneri, önem. Sonda yalnızca senin yakaladığını düşündüğün 5 özgün bulgu. Genel tavsiye verme.
```

## 2. tur (aynı sohbette)

```
Aşağıda aynı makale için başka bir incelemenin bulguları var. Karşılaştır:
1. Katıldıkların / katılmadıkların (gerekçeyle).
2. Senin bulup onun kaçırdıkların.
3. Onun bulup senin kaçırdıkların; şimdi doğrula ya da çürüt.
4. İkisinde de olmayan ama olması gereken.
Sonunda birleştirilmiş, önceliklendirilmiş tek düzeltme listesi.

[BİZİM RAPORU YAPIŞTIR]
```

Gelen raporu kullanıcı yapıştırınca: her iddiayı makaleye karşı doğrula (inceleme.md §5), sonra nihai birleşik raporu .md olarak ver.
