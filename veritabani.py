import re
from datetime import datetime
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from modeller import Ogrenci


class VeritabaniYoneticisi:
    def __init__(self):
        self.istemci = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)
        self.db = self.istemci["kampus_live"]
        self.ogrenciler = self.db["ogrenciler"]
        self.turnike_loglari = self.db["turnike_loglari"]
        self.harcamalar = self.db["harcamalar"]
        self.camasir_makineleri = self.db["camasir_makineleri"]

    def baglanti_testi(self):
        try:
            self.istemci.admin.command("ping")
            self._makineleri_hazirla()
            return True
        except PyMongoError:
            return False

    # ----------------- ÖĞRENCİ CRUD -----------------
    def ogrenci_ekle(self, ogrenci):
        if self.ogrenciler.find_one({"ogr_no": ogrenci.ogr_no}):
            raise ValueError("Bu öğrenci numarası zaten kayıtlı!")
        self.ogrenciler.insert_one(ogrenci.sozluge_cevir())

    def ogrenci_listele(self, arama="", durum="", blok=""):
        sorgu = {}
        if arama:
            kalip = {"$regex": re.escape(arama), "$options": "i"}
            sorgu["$or"] = [{"ad_soyad": kalip}, {"ogr_no": kalip}]
        if durum:
            sorgu["izin_durumu"] = durum
        if blok:
            sorgu["blok"] = blok
        return list(self.ogrenciler.find(sorgu, {"_id": 0}))

    def ogrenci_getir(self, ogr_no):
        return self.ogrenciler.find_one({"ogr_no": ogr_no}, {"_id": 0})

    def ogrenci_guncelle(self, ogrenci):
        sonuc = self.ogrenciler.update_one(
            {"ogr_no": ogrenci.ogr_no},
            {"$set": ogrenci.sozluge_cevir()}
        )
        return sonuc.matched_count == 1

    def ogrenci_sil(self, ogr_no):
        sonuc = self.ogrenciler.delete_one({"ogr_no": ogr_no})
        return sonuc.deleted_count == 1

    def durum_guncelle(self, ogr_no, yeni_durum):
        if yeni_durum not in ["Yurtta", "Dışarıda", "İzinli", "Geç Giriş"]:
            raise ValueError("Geçersiz durum!")
        sonuc = self.ogrenciler.update_one(
            {"ogr_no": ogr_no},
            {"$set": {"izin_durumu": yeni_durum}}
        )
        return sonuc.matched_count == 1

    def bakiye_islem(self, ogr_no, miktar):
        """miktar pozitifse yükler, negatifse harcar."""
        ogr = self.ogrenci_getir(ogr_no)
        if not ogr:
            raise ValueError("Öğrenci bulunamadı!")
        mevcut = float(ogr.get("bakiye", 0))
        yeni_bakiye = mevcut + float(miktar)
        if yeni_bakiye < 0:
            raise ValueError(f"Yetersiz bakiye! Mevcut bakiye: {mevcut:.2f} TL")
        self.ogrenciler.update_one(
            {"ogr_no": ogr_no},
            {"$set": {"bakiye": round(yeni_bakiye, 2)}}
        )
        return round(yeni_bakiye, 2)

    # ----------------- TURNİKE & İZİN LOGLARI -----------------
    def turnike_log_ekle(self, ogr_no, ad_soyad, gecis_tipi, durum, gecikme=False):
        simdi = datetime.now()
        kayit = {
            "ogr_no": ogr_no,
            "ad_soyad": ad_soyad,
            "gecis_tipi": gecis_tipi,
            "durum": durum,
            "tarih": simdi.strftime("%d.%m.%Y"),
            "saat": simdi.strftime("%H:%M:%S"),
            "gecikme": "Evet (Uyarı)" if gecikme else "Hayır"
        }
        self.turnike_loglari.insert_one(kayit)
        return kayit

    def turnike_log_listele(self, durum=""):
        sorgu = {}
        if durum and durum != "Tümü":
            sorgu["durum"] = durum
        return list(self.turnike_loglari.find(sorgu, {"_id": 0}).sort([("tarih", -1), ("saat", -1)]))

    # ----------------- YEMEKHANE & HARCAMALAR -----------------
    def harcama_ekle(self, ogr_no, ad_soyad, urun_adi, tutar):
        simdi = datetime.now()
        kayit = {
            "ogr_no": ogr_no,
            "ad_soyad": ad_soyad,
            "urun_adi": urun_adi,
            "tutar": float(tutar),
            "tarih_saat": simdi.strftime("%d.%m.%Y %H:%M")
        }
        self.harcamalar.insert_one(kayit)

    def harcama_listele(self):
        return list(self.harcamalar.find({}, {"_id": 0}).sort("tarih_saat", -1))

    # ----------------- ÇAMAŞIRHANE MAKİNELERİ -----------------
    def _makineleri_hazirla(self):
        if self.camasir_makineleri.count_documents({}) == 0:
            belgeler = [
                {
                    "makine_no": i,
                    "durum": "Boş",
                    "ogr_no": "",
                    "ad_soyad": "",
                    "kalan_sure_dk": 0
                }
                for i in range(1, 13)
            ]
            self.camasir_makineleri.insert_many(belgeler)

    def makineleri_getir(self):
        self._makineleri_hazirla()
        return list(self.camasir_makineleri.find({}, {"_id": 0}).sort("makine_no", 1))

    def makine_rezerve_et(self, makine_no, ogr_no, ad_soyad, sure_dk=45):
        makine = self.camasir_makineleri.find_one({"makine_no": makine_no})
        if not makine:
            raise ValueError("Makine bulunamadı!")
        if makine.get("durum") == "Dolu":
            raise ValueError(f"Makine {makine_no} şu anda kullanımda ({makine.get('ad_soyad')})!")
        self.camasir_makineleri.update_one(
            {"makine_no": makine_no},
            {"$set": {
                "durum": "Dolu",
                "ogr_no": ogr_no,
                "ad_soyad": ad_soyad,
                "kalan_sure_dk": sure_dk
            }}
        )

    def makine_bosalt(self, makine_no):
        self.camasir_makineleri.update_one(
            {"makine_no": makine_no},
            {"$set": {
                "durum": "Boş",
                "ogr_no": "",
                "ad_soyad": "",
                "kalan_sure_dk": 0
            }}
        )