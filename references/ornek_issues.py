# KURGUSAL örnek: gerçek bir makaleye ait değildir, yalnızca biçimi gösterir.
# cat: celiski, sayi, ekon, neden, uslup, terim, sablon, sistem (dergi uyumu), kaynak
# sev: y (yüksek), o (orta), d (düşük)
# fix_en / fix_tr verilirse "Düzelt" cümleyi bununla değiştirir; "" verilirse cümle silinir.
I = []
def add(id, cat, sev, title, note, fix_en=None, fix_tr=None, pair=None):
    I.append(dict(id=id, cat=cat, sev=sev, title=title, note=note, fix_en=fix_en, fix_tr=fix_tr, pair=pair))

add("s2", "neden", "y", "Nedensel dil",
    "Model bir tanımlama stratejisi raporlamıyor; 'causes' yerine ilişki dili kullanılmalı.",
    "Exchange rate depreciation is associated with higher consumer prices.",
    "Kurdaki değer kaybı, daha yüksek tüketici fiyatlarıyla ilişkilidir.")
add("s3", "uslup", "o", "Gazeteci üslubu: 'took off'",
    "Deyim yerine ölçülebilir bir ifade yazılmalı.",
    "Prices rose rapidly after 2018.",
    "Fiyatlar 2018'den sonra hızla artmıştır.")
add("s4", "uslup", "d", "İçi boş değerlendirme", "Cümle bilgi taşımıyor; silinebilir.", "", "")
add("s5", "ekon", "o", "Durağanlık raporlanmamış", "Birim kök testi sonuçları eklenmeli.")
