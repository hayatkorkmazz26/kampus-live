import csv
import sys
from PyQt6 import uic
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QMessageBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QAbstractItemView, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QProgressBar, QFrame, QPushButton, QComboBox, QLineEdit,
    QFileDialog, QGroupBox
)

from modeller import Ogrenci
from veritabani import VeritabaniYoneticisi

try:
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    MATPLOTLIB_VAR = True
except ImportError:
    MATPLOTLIB_VAR = False


class AnaPencere(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("ana_pencere.ui", self)

        # Veritabanı bağlantısı
        self.vt = VeritabaniYoneticisi()
        if not self.vt.baglanti_testi():
            QMessageBox.critical(
                self,
                "Veritabanı Hatası",
                "MongoDB'ye bağlanılamadı!\nLütfen MongoDB servisinin / Compass'ın açık olduğundan emin olun."
            )

        # Sol menü butonları (4 sayfa arası geçiş)
        self.btnDashboard.clicked.connect(self.dashboard_ac)
        self.btnOgrenci.clicked.connect(lambda: self.sayfalar.setCurrentIndex(1))
        self.btnIzin.clicked.connect(self.izin_sayfasi_ac)
        self.btnCamasirhane.clicked.connect(self.camasirhane_sayfasi_ac)

        # 1. Sayfa: Dashboard
        self.dashboard_olustur()

        # 2. Sayfa: Öğrenci & Oda Yönetimi
        self.tablo_ayarla()
        self.btnOgrEkle.clicked.connect(self.ogrenci_ekle)
        self.btnOgrGuncelle.clicked.connect(self.ogrenci_guncelle)
        self.btnOgrSil.clicked.connect(self.ogrenci_sil)
        self.btnOgrTemizle.clicked.connect(self.formu_temizle)
        self.tblOgrenciler.cellClicked.connect(self.satir_secildi)
        self.txtArama.textChanged.connect(self.tabloyu_doldur)
        self.cmbBlokFiltre.currentTextChanged.connect(self.tabloyu_doldur)
        self.cmbDurumFiltre.currentTextChanged.connect(self.tabloyu_doldur)

        # 3. Sayfa: İzin & Turnike Logları
        self.izin_sayfasi_olustur()

        # 4. Sayfa: Çamaşırhane & Yemekhane Cüzdan
        self.camasirhane_sayfasi_olustur()

        # Açılışta verileri yükle ve Dashboard ile başla
        self.tabloyu_doldur()
        self.ogrenci_combolarini_guncelle()
        self.dashboard_guncelle()
        self.sayfalar.setCurrentIndex(0)

    # ----------------- ORTAK YARDIMCI -----------------
    def ogrenci_combolarini_guncelle(self):
        kayitlar = self.vt.ogrenci_listele()
        for cmb in (self.cmbTurnikeOgr, self.cmbCuzdanOgr):
            secili = cmb.currentData()
            cmb.clear()
            for o in kayitlar:
                metin = f"{o['ogr_no']} - {o['ad_soyad']} ({float(o.get('bakiye', 0)):.2f} TL)"
                cmb.addItem(metin, o["ogr_no"])
            if secili:
                idx = cmb.findData(secili)
                if idx >= 0:
                    cmb.setCurrentIndex(idx)

    # ----------------- 1. SAYFA: DASHBOARD -----------------
    # ----------------- 1. SAYFA: DASHBOARD -----------------
    def _kart_olustur(self, baslik, deger_renk="#8f6cae"):
        kart = QFrame()
        kart.setStyleSheet(
            "QFrame { background-color: #ffffff; border: 1px solid #ead8f0; border-radius: 12px; padding: 10px; }"
        )
        duzen = QVBoxLayout(kart)
        lbl_baslik = QLabel(baslik)
        lbl_baslik.setStyleSheet("color: #8b749c; font-size: 11px; font-weight: bold; border: none;")
        lbl_deger = QLabel("0")
        lbl_deger.setStyleSheet(f"color: {deger_renk}; font-size: 22px; font-weight: bold; border: none;")
        duzen.addWidget(lbl_baslik)
        duzen.addWidget(lbl_deger)
        return kart, lbl_deger

    def dashboard_olustur(self):
        sayfa = self.sayfalar.widget(0)
        duzen = QVBoxLayout(sayfa)
        duzen.setSpacing(15)

        baslik = QLabel("CANLI YURT KAPASİTESİ VE GENEL DURUM")
        baslik.setStyleSheet("font-size: 16px; font-weight: bold; color: #5b3f73;")
        duzen.addWidget(baslik)

        self.lblKapasite = QLabel("Doluluk: %0 (0 / 250 Öğrenci)")
        self.lblKapasite.setStyleSheet("color: #6f5682;")
        duzen.addWidget(self.lblKapasite)

        self.barKapasite = QProgressBar()
        self.barKapasite.setRange(0, 250)
        self.barKapasite.setMinimumHeight(26)
        self.barKapasite.setTextVisible(True)
        duzen.addWidget(self.barKapasite)

        kartlar_satiri = QHBoxLayout()
        k1, self.lblToplamOgr = self._kart_olustur("TOPLAM ÖĞRENCİ", "#8a68a8")
        k2, self.lblYurtta = self._kart_olustur("YURTTA", "#6f9c60")
        k3, self.lblIzinli = self._kart_olustur("İZİNLİ / DIŞARIDA", "#e082ad")
        k4, self.lblToplamBakiye = self._kart_olustur("TOPLAM CÜZDAN (TL)", "#c86d94")
        for k in (k1, k2, k3, k4):
            kartlar_satiri.addWidget(k)
        duzen.addLayout(kartlar_satiri)

        if MATPLOTLIB_VAR:
            self.fig = Figure(figsize=(6, 3), facecolor="#faf6fb")
            self.ax = self.fig.add_subplot(111)
            self.canvas = FigureCanvas(self.fig)
            duzen.addWidget(self.canvas, 1)
        else:
            uyari = QLabel("Grafik için terminalde şunu çalıştırın: py -m pip install matplotlib")
            uyari.setAlignment(Qt.AlignmentFlag.AlignCenter)
            duzen.addWidget(uyari, 1)

    def dashboard_ac(self):
        self.dashboard_guncelle()
        self.sayfalar.setCurrentIndex(0)

    def dashboard_guncelle(self):
        kapasite = 250
        kayitlar = self.vt.ogrenci_listele()
        toplam = len(kayitlar)
        yurtta = sum(1 for o in kayitlar if o.get("izin_durumu", "Yurtta") == "Yurtta")
        izinli = sum(1 for o in kayitlar if o.get("izin_durumu") in ("İzinli", "Dışarıda"))
        gec_giris = sum(1 for o in kayitlar if o.get("izin_durumu") == "Geç Giriş")
        toplam_bakiye = sum(float(o.get("bakiye", 0)) for o in kayitlar)

        oran = min(100, int((yurtta / kapasite) * 100)) if kapasite > 0 else 0
        self.barKapasite.setValue(min(yurtta, kapasite))
        self.barKapasite.setFormat(f"%{oran} Doluluk ({yurtta}/{kapasite})")
        self.lblKapasite.setText(f"Yurtta Bulunan: {yurtta} / {kapasite} Öğrenci  |  Geç Giriş Uyarısı: {gec_giris}")

        if oran >= 90:
            renk = "#c85d88"   # koyu gül pembe
        elif oran >= 80:
            renk = "#e38eb2"   # lale pembesi
        else:
            renk = "#7fa86f"   # lale sapı yeşili
        self.barKapasite.setStyleSheet(
            f"QProgressBar {{ background-color: #f1e6f5; border: 1px solid #d8c2e3; border-radius: 8px; text-align: center; color: #3d2c4a; font-weight: bold; }}"
            f"QProgressBar::chunk {{ background-color: {renk}; border-radius: 7px; }}"
        )

        self.lblToplamOgr.setText(str(toplam))
        self.lblYurtta.setText(str(yurtta))
        self.lblIzinli.setText(str(izinli))
        self.lblToplamBakiye.setText(f"{toplam_bakiye:,.2f} ₺")

        if MATPLOTLIB_VAR:
            self.ax.clear()
            self.ax.set_facecolor("#ffffff")
            kategoriler = ["Yurtta", "İzinli/Dışarıda", "Geç Giriş"]
            degerler = [yurtta, izinli, gec_giris]
            renkler = ["#7fa86f", "#e38eb2", "#8f6cae"]  # lale yeşili, lale pembesi, lavanta moru
            self.ax.bar(kategoriler, degerler, color=renkler, width=0.55)
            self.ax.set_title("Öğrenci Durum Dağılımı", color="#5b3f73", fontweight="bold")
            self.ax.tick_params(colors="#5b3f73")
            for kenar in ("top", "right"):
                self.ax.spines[kenar].set_visible(False)
            for kenar in ("left", "bottom"):
                self.ax.spines[kenar].set_color("#d8c2e3")
            self.canvas.draw()
    # ----------------- 2. SAYFA: ÖĞRENCİ & ODA YÖNETİMİ -----------------
    def tablo_ayarla(self):
        basliklar = [
            "Öğrenci No", "Ad Soyad", "Telefon", "Blok",
            "Oda No", "Bölüm", "Bakiye (TL)", "Durum"
        ]
        self.tblOgrenciler.setColumnCount(len(basliklar))
        self.tblOgrenciler.setHorizontalHeaderLabels(basliklar)
        self.tblOgrenciler.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tblOgrenciler.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tblOgrenciler.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

    def formdan_ogrenci_olustur(self):
        ogr_no = self.txtOgrNo.text().strip()
        ad_soyad = self.txtAdSoyad.text().strip()
        telefon = self.txtTelefon.text().strip()
        blok = self.cmbBlok.currentText()
        oda_no = self.txtOdaNo.text().strip()
        bolum = self.cmbBolum.currentText()
        bakiye_metin = self.txtBakiye.text().strip().replace(",", ".")

        if not ogr_no or not ad_soyad:
            raise ValueError("Öğrenci No ve Ad Soyad alanları boş bırakılamaz!")

        if bakiye_metin == "":
            bakiye = 0.0
        else:
            try:
                bakiye = float(bakiye_metin)
            except ValueError:
                raise ValueError("Bakiye alanına geçerli bir sayı giriniz! (Örn: 150 veya 150.50)")
            if bakiye < 0:
                raise ValueError("Bakiye negatif olamaz!")

        return Ogrenci(
            ogr_no=ogr_no,
            ad_soyad=ad_soyad,
            telefon=telefon,
            bolum=bolum,
            blok=blok,
            oda_no=oda_no,
            bakiye=bakiye
        )

    def tabloyu_doldur(self):
        arama = self.txtArama.text().strip()
        blok = self.cmbBlokFiltre.currentText()
        durum = self.cmbDurumFiltre.currentText()

        if blok == "Tümü":
            blok = ""
        if durum == "Tümü":
            durum = ""

        kayitlar = self.vt.ogrenci_listele(arama=arama, durum=durum, blok=blok)
        self.tblOgrenciler.setRowCount(len(kayitlar))

        for satir, ogr in enumerate(kayitlar):
            degerler = [
                str(ogr.get("ogr_no", "")),
                str(ogr.get("ad_soyad", "")),
                str(ogr.get("telefon", "")),
                str(ogr.get("blok", "")),
                str(ogr.get("oda_no", "")),
                str(ogr.get("bolum", "")),
                f"{float(ogr.get('bakiye', 0)):.2f}",
                str(ogr.get("izin_durumu", "Yurtta"))
            ]
            for sutun, deger in enumerate(degerler):
                self.tblOgrenciler.setItem(satir, sutun, QTableWidgetItem(deger))

    def ogrenci_ekle(self):
        try:
            ogrenci = self.formdan_ogrenci_olustur()
            self.vt.ogrenci_ekle(ogrenci)
            self.tabloyu_doldur()
            self.ogrenci_combolarini_guncelle()
            self.dashboard_guncelle()
            self.formu_temizle()
            QMessageBox.information(self, "Başarılı", "Öğrenci kaydı oluşturuldu.")
        except ValueError as hata:
            QMessageBox.warning(self, "Uyarı", str(hata))
        except Exception as hata:
            QMessageBox.critical(self, "Hata", f"Beklenmeyen bir hata oluştu:\n{hata}")

    def ogrenci_guncelle(self):
        try:
            ogrenci = self.formdan_ogrenci_olustur()
            if self.vt.ogrenci_guncelle(ogrenci):
                self.tabloyu_doldur()
                self.ogrenci_combolarini_guncelle()
                self.dashboard_guncelle()
                QMessageBox.information(self, "Başarılı", "Öğrenci bilgileri güncellendi.")
            else:
                QMessageBox.warning(self, "Bulunamadı", "Bu öğrenci numarasına ait kayıt bulunamadı!")
        except ValueError as hata:
            QMessageBox.warning(self, "Uyarı", str(hata))
        except Exception as hata:
            QMessageBox.critical(self, "Hata", f"Beklenmeyen bir hata oluştu:\n{hata}")

    def ogrenci_sil(self):
        ogr_no = self.txtOgrNo.text().strip()
        if not ogr_no:
            QMessageBox.warning(self, "Uyarı", "Silmek için tablodan bir öğrenci seçin veya Öğrenci No girin.")
            return

        onay = QMessageBox.question(
            self,
            "Silme Onayı",
            f"{ogr_no} numaralı öğrenciyi silmek istediğinize emin misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if onay == QMessageBox.StandardButton.Yes:
            if self.vt.ogrenci_sil(ogr_no):
                self.tabloyu_doldur()
                self.ogrenci_combolarini_guncelle()
                self.dashboard_guncelle()
                self.formu_temizle()
                QMessageBox.information(self, "Başarılı", "Öğrenci kaydı silindi.")
            else:
                QMessageBox.warning(self, "Bulunamadı", "Bu öğrenci numarasına ait kayıt bulunamadı!")

    def satir_secildi(self, satir, _sutun):
        self.txtOgrNo.setText(self.tblOgrenciler.item(satir, 0).text())
        self.txtAdSoyad.setText(self.tblOgrenciler.item(satir, 1).text())
        self.txtTelefon.setText(self.tblOgrenciler.item(satir, 2).text())
        self.cmbBlok.setCurrentText(self.tblOgrenciler.item(satir, 3).text())
        self.txtOdaNo.setText(self.tblOgrenciler.item(satir, 4).text())
        self.cmbBolum.setCurrentText(self.tblOgrenciler.item(satir, 5).text())
        self.txtBakiye.setText(self.tblOgrenciler.item(satir, 6).text())

    def formu_temizle(self):
        self.txtOgrNo.clear()
        self.txtAdSoyad.clear()
        self.txtTelefon.clear()
        self.txtOdaNo.clear()
        self.txtBakiye.clear()
        self.cmbBlok.setCurrentIndex(0)
        self.cmbBolum.setCurrentIndex(0)

    # ----------------- 3. SAYFA: İZİN & TURNİKE LOGLARI -----------------
    def izin_sayfasi_olustur(self):
        sayfa = self.sayfalar.widget(2)
        duzen = QVBoxLayout(sayfa)
        duzen.setSpacing(12)

        baslik = QLabel("İZİN TALEPLERİ VE TURNİKE GEÇİŞ LOGLARI")
        baslik.setStyleSheet("font-size: 16px; font-weight: bold;")
        duzen.addWidget(baslik)

        # Üst Kontrol Satırı
        ust = QHBoxLayout()
        ust.addWidget(QLabel("Öğrenci:"))
        self.cmbTurnikeOgr = QComboBox()
        self.cmbTurnikeOgr.setMinimumWidth(260)
        ust.addWidget(self.cmbTurnikeOgr, 1)

        ust.addWidget(QLabel("Log Filtresi:"))
        self.cmbLogFiltre = QComboBox()
        self.cmbLogFiltre.addItems(["Tümü", "Yurtta", "Dışarıda", "İzinli", "Geç Giriş"])
        self.cmbLogFiltre.currentTextChanged.connect(self.log_tablosunu_doldur)
        ust.addWidget(self.cmbLogFiltre)
        duzen.addLayout(ust)

        # Aksiyon Butonları
        butonlar = QHBoxLayout()
        btn_giris = QPushButton("Turnike Giriş (Yurtta)")
        btn_giris.clicked.connect(lambda: self.turnike_islem("Giriş", "Yurtta", False))
        btn_cikis = QPushButton("Turnike Çıkış (Dışarıda)")
        btn_cikis.clicked.connect(lambda: self.turnike_islem("Çıkış", "Dışarıda", False))
        btn_izin = QPushButton("Hafta Sonu İzni Onayla")
        btn_izin.clicked.connect(lambda: self.turnike_islem("İzin", "İzinli", False))
        btn_gec = QPushButton("Geç Giriş İşaretle")
        btn_gec.clicked.connect(lambda: self.turnike_islem("Giriş", "Geç Giriş", True))
        btn_csv = QPushButton("CSV Dışa Aktar")
        btn_csv.clicked.connect(self.loglari_csv_aktar)

        for b in (btn_giris, btn_cikis, btn_izin, btn_gec, btn_csv):
            b.setMinimumHeight(34)
            butonlar.addWidget(b)
        duzen.addLayout(butonlar)

        # Log Tablosu
        self.tblLoglar = QTableWidget()
        self.tblLoglar.setColumnCount(7)
        self.tblLoglar.setHorizontalHeaderLabels([
            "Öğrenci No", "Ad Soyad", "İşlem Tipi", "Durum", "Tarih", "Saat", "Gecikme"
        ])
        self.tblLoglar.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tblLoglar.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tblLoglar.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        duzen.addWidget(self.tblLoglar, 1)

    def izin_sayfasi_ac(self):
        self.ogrenci_combolarini_guncelle()
        self.log_tablosunu_doldur()
        self.sayfalar.setCurrentIndex(2)

    def turnike_islem(self, gecis_tipi, yeni_durum, gecikme):
        ogr_no = self.cmbTurnikeOgr.currentData()
        if not ogr_no:
            QMessageBox.warning(self, "Uyarı", "Önce kayıtlı bir öğrenci seçin.")
            return
        ogr = self.vt.ogrenci_getir(ogr_no)
        if not ogr:
            return
        self.vt.durum_guncelle(ogr_no, yeni_durum)
        self.vt.turnike_log_ekle(ogr_no, ogr["ad_soyad"], gecis_tipi, yeni_durum, gecikme)
        self.log_tablosunu_doldur()
        self.tabloyu_doldur()
        self.dashboard_guncelle()

        if gecikme:
            QMessageBox.warning(self, "Geç Giriş Uyarısı", f"{ogr['ad_soyad']} için geç giriş kaydedildi!")
        else:
            QMessageBox.information(self, "İşlem Tamam", f"{ogr['ad_soyad']} → {yeni_durum}")

    def log_tablosunu_doldur(self):
        durum = self.cmbLogFiltre.currentText()
        kayitlar = self.vt.turnike_log_listele(durum=durum)
        self.tblLoglar.setRowCount(len(kayitlar))
        for satir, log in enumerate(kayitlar):
            degerler = [
                str(log.get("ogr_no", "")),
                str(log.get("ad_soyad", "")),
                str(log.get("gecis_tipi", "")),
                str(log.get("durum", "")),
                str(log.get("tarih", "")),
                str(log.get("saat", "")),
                str(log.get("gecikme", ""))
            ]
            for sutun, deger in enumerate(degerler):
                self.tblLoglar.setItem(satir, sutun, QTableWidgetItem(deger))

    def loglari_csv_aktar(self):
        dosya_yolu, _ = QFileDialog.getSaveFileName(
            self, "Logları CSV Olarak Kaydet", "turnike_loglari.csv", "CSV Dosyası (*.csv)"
        )
        if not dosya_yolu:
            return
        kayitlar = self.vt.turnike_log_listele()
        with open(dosya_yolu, "w", newline="", encoding="utf-8-sig") as dosya:
            yazici = csv.writer(dosya, delimiter=";")
            yazici.writerow(["Öğrenci No", "Ad Soyad", "İşlem Tipi", "Durum", "Tarih", "Saat", "Gecikme"])
            for log in kayitlar:
                yazici.writerow([
                    log.get("ogr_no", ""), log.get("ad_soyad", ""),
                    log.get("gecis_tipi", ""), log.get("durum", ""),
                    log.get("tarih", ""), log.get("saat", ""), log.get("gecikme", "")
                ])
        QMessageBox.information(self, "Başarılı", f"Loglar dışa aktarıldı:\n{dosya_yolu}")

    # ----------------- 4. SAYFA: ÇAMAŞIRHANE & YEMEKHANE CÜZDAN -----------------
    def camasirhane_sayfasi_olustur(self):
        sayfa = self.sayfalar.widget(3)
        duzen = QVBoxLayout(sayfa)
        duzen.setSpacing(12)

        baslik = QLabel("ÇAMAŞIRHANE RANDEVU VE KAMPÜS CÜZDAN MODÜLÜ")
        baslik.setStyleSheet("font-size: 16px; font-weight: bold;")
        duzen.addWidget(baslik)

        # Öğrenci seçimi & bakiye yükleme
        ust_kutu = QGroupBox("Öğrenci Seçimi ve Cüzdan İşlemleri")
        ust_duzen = QHBoxLayout(ust_kutu)
        ust_duzen.addWidget(QLabel("Öğrenci:"))
        self.cmbCuzdanOgr = QComboBox()
        self.cmbCuzdanOgr.setMinimumWidth(260)
        ust_duzen.addWidget(self.cmbCuzdanOgr, 1)

        self.txtYukleTutar = QLineEdit()
        self.txtYukleTutar.setPlaceholderText("Yüklenecek tutar (TL)")
        self.txtYukleTutar.setMaximumWidth(150)
        ust_duzen.addWidget(self.txtYukleTutar)

        btn_yukle = QPushButton("Bakiye Yükle")
        btn_yukle.clicked.connect(self.bakiye_yukle_tiklandi)
        ust_duzen.addWidget(btn_yukle)

        btn_tabldot = QPushButton("Akşam Yemeği (35 TL)")
        btn_tabldot.clicked.connect(lambda: self.yemekhane_satis("Akşam Yemeği Tabldot", 35.0))
        ust_duzen.addWidget(btn_tabldot)

        btn_kahve = QPushButton("Kahve / Sandviç (25 TL)")
        btn_kahve.clicked.connect(lambda: self.yemekhane_satis("Kantin Kahve/Sandviç", 25.0))
        ust_duzen.addWidget(btn_kahve)
        duzen.addWidget(ust_kutu)

        # 1-12 Çamaşır Makinesi Izgarası
        makine_kutu = QGroupBox("Çamaşır Makineleri (Boş: Açık Lila | Dolu: Pembe — Tıklayarak Ayırt / Boşalt)")
        izgara = QGridLayout(makine_kutu)
        self.makine_butonlari = {}
        for i in range(1, 13):
            btn = QPushButton(f"Makine {i}\nBoş")
            btn.setMinimumHeight(55)
            btn.clicked.connect(lambda _, mno=i: self.makine_tiklandi(mno))
            izgara.addWidget(btn, (i - 1) // 4, (i - 1) % 4)
            self.makine_butonlari[i] = btn
        duzen.addWidget(makine_kutu)

        # Son Harcamalar Tablosu
        self.tblHarcamalar = QTableWidget()
        self.tblHarcamalar.setColumnCount(5)
        self.tblHarcamalar.setHorizontalHeaderLabels([
            "Öğrenci No", "Ad Soyad", "Ürün / Menü", "Tutar (TL)", "Tarih / Saat"
        ])
        self.tblHarcamalar.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tblHarcamalar.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        duzen.addWidget(self.tblHarcamalar, 1)

    def camasirhane_sayfasi_ac(self):
        self.ogrenci_combolarini_guncelle()
        self.makineleri_guncelle()
        self.harcama_tablosunu_doldur()
        self.sayfalar.setCurrentIndex(3)

    def makineleri_guncelle(self):
        for m in self.vt.makineleri_getir():
            mno = m["makine_no"]
            btn = self.makine_butonlari[mno]
            if m["durum"] == "Boş":
                btn.setText(f"Makine {mno}\nBoş (Müsait)")
                btn.setStyleSheet(
                    "QPushButton { background-color: #f3ebf7; color: #4a315e; "
                    "border: 1px solid #d5bfe0; font-weight: bold; border-radius: 8px; }"
                    "QPushButton:hover { background-color: #eadcf2; border-color: #9b7bb8; }"
                )
            else:
                btn.setText(f"Makine {mno}\n{m['ad_soyad']} ({m['kalan_sure_dk']} dk)")
                btn.setStyleSheet(
                    "QPushButton { background-color: #e38eb2; color: #ffffff; "
                    "border: 1px solid #c86d94; font-weight: bold; border-radius: 8px; }"
                    "QPushButton:hover { background-color: #d4759d; }"
                )

    def makine_tiklandi(self, makine_no):
        makineler = {m["makine_no"]: m for m in self.vt.makineleri_getir()}
        makine = makineler.get(makine_no)
        if makine and makine["durum"] == "Dolu":
            onay = QMessageBox.question(
                self,
                "Makineyi Boşalt",
                f"Makine {makine_no} şu an {makine['ad_soyad']} adına rezerve.\nBoşaltmak istiyor musunuz?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if onay == QMessageBox.StandardButton.Yes:
                self.vt.makine_bosalt(makine_no)
                self.makineleri_guncelle()
            return

        ogr_no = self.cmbCuzdanOgr.currentData()
        if not ogr_no:
            QMessageBox.warning(self, "Uyarı", "Makine ayırtmak için üstten bir öğrenci seçin.")
            return
        ogr = self.vt.ogrenci_getir(ogr_no)
        try:
            self.vt.makine_rezerve_et(makine_no, ogr_no, ogr["ad_soyad"], sure_dk=45)
            self.makineleri_guncelle()
            QMessageBox.information(self, "Başarılı", f"Makine {makine_no}, {ogr['ad_soyad']} adına 45 dk ayrıldı.")
        except ValueError as hata:
            QMessageBox.warning(self, "Uyarı", str(hata))

    def bakiye_yukle_tiklandi(self):
        ogr_no = self.cmbCuzdanOgr.currentData()
        if not ogr_no:
            QMessageBox.warning(self, "Uyarı", "Önce bir öğrenci seçin.")
            return
        metin = self.txtYukleTutar.text().strip().replace(",", ".")
        try:
            tutar = float(metin)
            if tutar <= 0:
                raise ValueError("Tutar 0'dan büyük olmalıdır!")
            yeni = self.vt.bakiye_islem(ogr_no, tutar)
            self.txtYukleTutar.clear()
            self.ogrenci_combolarini_guncelle()
            self.tabloyu_doldur()
            self.dashboard_guncelle()
            QMessageBox.information(self, "Başarılı", f"Bakiye yüklendi. Güncel bakiye: {yeni:.2f} TL")
        except ValueError as hata:
            QMessageBox.warning(self, "Uyarı", str(hata))

    def yemekhane_satis(self, urun_adi, fiyat):
        ogr_no = self.cmbCuzdanOgr.currentData()
        if not ogr_no:
            QMessageBox.warning(self, "Uyarı", "Önce bir öğrenci seçin.")
            return
        ogr = self.vt.ogrenci_getir(ogr_no)
        try:
            yeni = self.vt.bakiye_islem(ogr_no, -fiyat)
            self.vt.harcama_ekle(ogr_no, ogr["ad_soyad"], urun_adi, fiyat)
            self.ogrenci_combolarini_guncelle()
            self.harcama_tablosunu_doldur()
            self.tabloyu_doldur()
            self.dashboard_guncelle()
            QMessageBox.information(
                self, "Satış Onaylandı",
                f"{urun_adi} ({fiyat:.2f} TL) düşüldü.\nKalan bakiye: {yeni:.2f} TL"
            )
        except ValueError as hata:
            QMessageBox.warning(self, "Uyarı", str(hata))

    def harcama_tablosunu_doldur(self):
        kayitlar = self.vt.harcama_listele()
        self.tblHarcamalar.setRowCount(len(kayitlar))
        for satir, h in enumerate(kayitlar):
            degerler = [
                str(h.get("ogr_no", "")),
                str(h.get("ad_soyad", "")),
                str(h.get("urun_adi", "")),
                f"{float(h.get('tutar', 0)):.2f}",
                str(h.get("tarih_saat", ""))
            ]
            for sutun, deger in enumerate(degerler):
                self.tblHarcamalar.setItem(satir, sutun, QTableWidgetItem(deger))


if __name__ == "__main__":
    from tema import PEMBE_MOR_TEMA
    app = QApplication(sys.argv)
    app.setStyleSheet(PEMBE_MOR_TEMA)
    pencere = AnaPencere()
    pencere.show()
    sys.exit(app.exec())