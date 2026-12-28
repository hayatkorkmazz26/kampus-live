class Ogrenci:
    def __init__(self, ogr_no, ad_soyad, tc="", telefon="", bolum="",
                 blok="", oda_no="", kan_grubu="", veli_tel="",
                 foto="", bakiye=0, izin_durumu="Yurtta"):
        self.ogr_no = ogr_no
        self.ad_soyad = ad_soyad
        self.tc = tc
        self.telefon = telefon
        self.bolum = bolum
        self.blok = blok
        self.oda_no = oda_no
        self.kan_grubu = kan_grubu
        self.veli_tel = veli_tel
        self.foto = foto
        self.bakiye = bakiye
        self.izin_durumu = izin_durumu

    def bakiye_yukle(self, tutar):
        if tutar <= 0:
            raise ValueError("Tutar 0'dan büyük olmalı!")
        self.bakiye += tutar

    def bakiye_harca(self, tutar):
        if tutar <= 0:
            raise ValueError("Tutar 0'dan büyük olmalı!")
        if tutar > self.bakiye:
            raise ValueError("Yetersiz bakiye!")
        self.bakiye -= tutar

    def izin_durumu_guncelle(self, yeni_durum):
        if yeni_durum not in ["Yurtta", "Dışarıda", "İzinli", "Geç Giriş"]:
            raise ValueError("Geçersiz durum!")
        self.izin_durumu = yeni_durum

    def sozluge_cevir(self):
        return dict(self.__dict__)


if __name__ == "__main__":
    ogrenci = Ogrenci("1001", "Test Öğrenci")
    ogrenci.bakiye_yukle(100)
    ogrenci.bakiye_harca(35)
    print("Kalan bakiye:", ogrenci.bakiye)

    try:
        ogrenci.bakiye_harca(500)
    except ValueError as hata:
        print("Hata:", hata)