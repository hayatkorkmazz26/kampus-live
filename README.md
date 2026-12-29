# Kampüs Live — Akıllı Öğrenci Yurdu ve Kampüs Yaşam Otomasyonu

## Projenin Amacı
Öğrenci yurdu yönetimindeki öğrenci/oda kayıtları, turnike giriş-çıkış takibi, izin onayları, çamaşırhane makine sırası ve yemekhane sanal cüzdan işlemlerini tek bir masaüstü uygulamasında dijitalleştirmek.

## Kullanılan Teknolojiler
- Python 3
- PyQt6 & Qt Designer (`ana_pencere.ui`)
- MongoDB (`pymongo`)
- Matplotlib

## Çalıştırma Adımları
1. MongoDB servisini (veya Compass'ı) başlatın.
2. Gerekli kütüphaneleri kurun:
   `py -m pip install -r requirements.txt`
3. Uygulamayı başlatın:
   `py main.py`

## Ekranlar
1. **Dashboard:** Canlı yurt kapasitesi barı, özet kartlar ve Matplotlib öğrenci durum grafiği.
2. **Öğrenci ve Oda Yönetimi:** Ekle/Listele/Güncelle/Sil (CRUD), canlı arama, blok ve durum filtreleme, veri doğrulama.
3. **İzin ve Turnike Logları:** Turnike giriş-çıkış simülasyonu, hafta sonu izni, geç giriş uyarısı ve CSV dışa aktarma.
4. **Çamaşırhane ve Yemekhane Cüzdan:** 1-12 arası renkli makine rezervasyon ızgarası, bakiye yükleme ve tabldot/kantin satışı.

## Ekran Görüntüleri

### Dashboard
![Dashboard](ekran_goruntuleri/1_dashboard.png)

### Öğrenci Yönetimi
![Öğrenci Yönetimi](ekran_goruntuleri/2_ogrenci_yonetimi.png)

### İzin ve Turnike
![İzin ve Turnike](ekran_goruntuleri/3_izin_turnike.png)

### Çamaşırhane ve Cüzdan
![Çamaşırhane ve Cüzdan](ekran_goruntuleri/4_camasirhane_cuzdan.png)