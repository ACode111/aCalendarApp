import requests
import hashlib
import json

class BulutVeritabani:
    def __init__(self):
        # URL'nin sonundaki / işaretini garantiye almak için temizliyoruz
        self.base_url = "https://acalendarapp-ccab2-default-rtdb.europe-west1.firebasedatabase.app"

    def veriyi_hashle(self, metin):
        return hashlib.sha256(metin.encode('utf-8')).hexdigest()

    def kayit_ol(self, kullanici_adi, sifre):
        kullanici_hash = self.veriyi_hashle(kullanici_adi)
        sifre_hash = self.veriyi_hashle(sifre)
        url = f"{self.base_url}/kullanicilar/{kullanici_hash}.json"
        
        try:
            response = requests.get(url)
            if response.json() is not None:
                return False, "This username is already taken!"
            
            yeni_kullanici = {
                "sifre_hash": sifre_hash,
                "veriler": {"notlar": {}, "rutinler": {}, "antrenmanlar": {}, "yillik_notlar": {}}
            }
            requests.put(url, json=yeni_kullanici)
            return True, "Registration successful!"
        except Exception as e:
            return False, f"Connection error: {e}"

    def giris_yap(self, kullanici_adi, sifre):
        kullanici_hash = self.veriyi_hashle(kullanici_adi)
        sifre_hash = self.veriyi_hashle(sifre)
        url = f"{self.base_url}/kullanicilar/{kullanici_hash}.json"
        
        try:
            response = requests.get(url)
            veri = response.json()
            if veri is None: return False, "User not found!"
            if veri.get("sifre_hash") == sifre_hash:
                return True, "Login successful!"
            return False, "Incorrect password!"
        except Exception as e:
            return False, f"Server error: {e}"

    def veri_indir(self, kullanici_adi, dosya_turu):
        kullanici_hash = self.veriyi_hashle(kullanici_adi)
        url = f"{self.base_url}/kullanicilar/{kullanici_hash}/veriler/{dosya_turu}.json"
        
        try:
            response = requests.get(url)
            if response.status_code == 200 and response.json() is not None:
                print(f"DEBUG: {dosya_turu} downloaded successfully.")
                return response.json()
        except:
            print(f"DEBUG: Failed to download {dosya_turu}")
        return {} 

    def veri_yukle(self, kullanici_adi, dosya_turu, veri):
        kullanici_hash = self.veriyi_hashle(kullanici_adi)
        url = f"{self.base_url}/kullanicilar/{kullanici_hash}/veriler/{dosya_turu}.json"
        
        try:
            # Boş veriyi göndermemek için bir kontrol (Opsiyonel ama güvenli)
            response = requests.put(url, json=veri)
            print(f"DEBUG: Uploading {dosya_turu}... Status: {response.status_code}")
            return response.status_code == 200
        except Exception as e:
            print(f"DEBUG: Upload Error: {e}")
            return False