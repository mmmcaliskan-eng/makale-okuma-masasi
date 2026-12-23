# Ön inceleme: kurallar, kontrol listesi, rapor biçimi

Her yeni makalede baştan uygulanır.

## 0. Başlamadan netleştir

- **Hedef dergiyi teyit et.** Şablon başlığı tek başına kanıt değildir; yanlış dergi varsayımı raporun en ağır bulgularını geçersiz kılar.
- **Kullanıcının rolünü anla**: editör, hakem ya da gönderim öncesi yazar/danışman. Çıktının dili ve kime gideceği buna göre değişir.
- **Gizlilik**: hakemlikteki bir makaleyi üçüncü bir araca yüklemeden önce derginin yapay zekâ ve gizlilik politikasını kontrol et.
- Derginin yazar yönergesini oku: özet sınırı, zorunlu bölümler, yapay zekâ beyanı, veri ve kod erişilebilirliği.

## 1. Masa başı kontrol listesi

- Kapsam uyumu ve masa başı ret riski. Güçlendirme önerileri makalenin kendi bulgularıyla yapılır, yeni analiz uydurulmaz.
- Şablon kalıntıları: yazar/kurum/ORCID yer tutucuları, boş araç adı ve sürümü, yönerge cümleleri.
- Özet, Bulgular, Tartışma ve Sonuç aynı bulguyu **aynı kesinlikte** mi anlatıyor?
- Özetteki örneklem ve veri iddiaları ana modelle uyumlu mu?
- Yöntem beyanları ile uygulama çelişiyor mu? (Ör. "hiçbir değer tahmin edilmedi" denirken enterpolasyon yapılması.)
- Metinde anılıp veri setinde olmayan seri var mı?
- Numaralandırma eksikleri, bozuk cümleler.
- Kaynaklar: hakemsiz çalışma ağırlığı, yeni kaynakların künyesi, aktarım doğruluğu. Doğrulayamadığını "doğrulanamadı" yaz; kaynak uydurma.

## 2. Sayısal tutarlılık (scripts/stat_checks.py)

- Her katsayı/SE çifti için t ve p. Serbestlik: Driscoll-Kraay için T−1, küme için G−1, GMM için normal. Sapma > 0.01 ise işaretle.
- **Yalnızca yıldızla verilen** katsayıları da tara.
- Yuvarlama tuzağı: 10⁻⁴ mertebesindeki katsayılar dört ondalıkta p'yi bozar; değişkeni yeniden ölçeklemeyi öner.
- Güven aralığı p-değerleriyle aynı dağılımdan mı hesaplanmış?
- Gözlem sayılarını örneklem tanımından yeniden kur: birim × dönem − eksikler; gecikmeli modellerde ilk dönem düşer.
- Betimsel tablo: log dönüşümleri, min/medyan/maks, sıfır minimumlar, %100'ü aşan oranlar.
- Marjinal etki şekli: uç noktalardan etkileşim katsayısını geri çöz, yorumu sıfır kesişimiyle kontrol et.
- Güç: en küçük saptanabilir etki (MDE), ortalamanın yüzdesi olarak da.
- Uzun dönem çarpanı: ρ'nun güven aralığı 1'i içeriyorsa delta yöntemi geçersizdir; birinci fark ya da yerel projeksiyon öner.

## 3. Ekonometri kontrol listesi

- Yıl sabit etkileri önerilen mekanizmayı emiyor mu?
- Oran değişkenlerinde payda etkisi test edilebilir mi?
- Yüksek kalıcılık: CIPS, Pesaran CD.
- Küçük T'de Driscoll-Kraay uygun değildir.
- GMM: araç sayısı, Hansen, AR(2), etkin N, Difference-in-Hansen, LSDVC karşılaştırması.
- Olay çalışması: öncül eğilim (HonestDiD, ortak F), örneklem bileşimi, ana modelden farklı örneklem.
- **Callaway-Sant'Anna / Sun-Abraham** kademeli giriş içindir; tek zamanlı şokta önerme.
- "Kontrolsüz" denen model gerçekten kontrolsüz mü?
- Kukla değişken yalnızca bir birimin değişiminden mi tanımlanıyor?
- Bir birimin örnekleme dahil olduğunu iddia etmeden önce kontrol et.
- Nedensel dil tanımlama stratejisini, politika önerileri test edilen kapsamı aşmasın.

## 4. Üslup

`humanizer-iktisat` skill'i kuruluysa kalıp dosyalarını uygula. Ayrıca bak:
- Gazeteci fiilleri: soak up, surged, flips, put a number on, push back, lean on.
- Aynı bulgu için dönüşümlü yedek ifadeler; "significant at the 10% level" gibi standart terimi kullan.
- Tekrar eden çekinceler, terim kayması, anlatıcı sesi değişimi (we / this study / this article).
- Boş önizleme cümleleri: "Each of the following paragraphs states…"
- **Ses değiştirince devamını da değiştir**: "We make three contributions" yapıp "First, it models…" bırakmak yeni hata üretir.

## 5. Dış incelemeyle karşılaştırma

- Bağımsız ikinci görüş için ilk turda kendi bulgularını verme; ikinci turda karşılaştırma iste. Şablonlar: `gemini-promptlari.md`.
- Gelen raporun **her iddiasını makaleye karşı doğrula**; sayısal olanları yeniden hesapla. Doğru / kısmen doğru / yanlış diye ayır, gerekçe yaz.
- Kendi hatalarını açıkça kabul et ve düzelt.
- Sık görülen hatalar: tanım yanlışları, veriyle uygulanamayacak öneriler, kaynağa bakmadan "doğrulanamadı" demek, abartılı kırmızı bayrak.

## 6. Rapor biçimi (.md)

1. Karar (hazır / küçük / orta / büyük düzeltme) ve 4-5 madde gerekçe.
2. Derginin gereklilikleri tablosu (kural | makalenin durumu).
3. Masa başı bulguları.
4. Veri ve tablo tutarlılığı: yapılan kontroller, yeniden hesap tabloları, düzeltilecekler.
5. Ekonometri: zorunlu / önerilen.
6. Kaynaklar.
7. Diğer raporlarla karşılaştırma.
8. Üslup: "konum | mevcut | öneri" tabloları.
9. Önceliklendirilmiş yapılacaklar.
Kaynak satırına derginin yönerge bağlantısı.
