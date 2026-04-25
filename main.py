import flet as ft
import json
import os
from datetime import datetime

def main(page: ft.Page):
    page.title = "Fatih'in Takvimi"
    page.theme_mode = ft.ThemeMode.LIGHT
    
    # Tüm uygulama için Ana Renk Temasını (İndigo) belirliyoruz
    page.theme = ft.Theme(color_scheme_seed="#6366F1")
    page.bgcolor = "#F8FAFC" # Masaüstüyle aynı grimsi mavi arka plan
    page.window_width = 450
    page.window_height = 800
    page.scroll = "auto"
    page.padding = 20

    notlar_dosyasi = "notlar.json"
    rutinler_dosyasi = "rutinler.json"

    def verileri_yukle(dosya):
        if os.path.exists(dosya):
            with open(dosya, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    notlar = verileri_yukle(notlar_dosyasi)
    rutinler = verileri_yukle(rutinler_dosyasi)

    # UI Bileşenleri (Özel olarak stillendirildi)
    bugun_etiketi = ft.Text(size=20, weight="bold", color="#6366F1")
    
    ozel_not_input = ft.TextField(
        label="Günün Özel Notu", 
        multiline=True, 
        min_lines=4,
        border_color="#CBD5E1",
        focused_border_color="#6366F1",
        border_radius=8,
        bgcolor=ft.colors.WHITE
    )
    
    rutin_not_input = ft.TextField(
        label="Haftalık Rutin", 
        multiline=True, 
        min_lines=4,
        border_color="#CBD5E1",
        focused_border_color="#6366F1",
        border_radius=8,
        bgcolor=ft.colors.WHITE
    )
    
    def tarih_secildi(e):
        secilen_tarih = e.control.value
        tarih_str = secilen_tarih.strftime("%d.%m.%Y")
        gun_adi = secilen_tarih.strftime("%A") 
        
        bugun_etiketi.value = f"📍 {tarih_str} {gun_adi}"
        ozel_not_input.value = notlar.get(tarih_str, "")
        rutin_not_input.value = rutinler.get(gun_adi, "")
        page.update()

    datepicker = ft.DatePicker(
        on_change=tarih_secildi,
        first_date=datetime(2025, 1, 1),
        last_date=datetime(2027, 12, 31),
    )
    page.overlay.append(datepicker)

    def kaydet_click(e):
        if datepicker.value:
            tarih_str = datepicker.value.strftime("%d.%m.%Y")
            gun_adi = datepicker.value.strftime("%A")
            
            notlar[tarih_str] = ozel_not_input.value
            rutinler[gun_adi] = rutin_not_input.value
            
            with open(notlar_dosyasi, "w", encoding="utf-8") as f:
                json.dump(notlar, f, ensure_ascii=False, indent=4)
            with open(rutinler_dosyasi, "w", encoding="utf-8") as f:
                json.dump(rutinler, f, ensure_ascii=False, indent=4)
            
            # Kaydetme bildirimi (Zümrüt Yeşili)
            page.snack_bar = ft.SnackBar(
                ft.Text("Başarıyla Kaydedildi!", color=ft.colors.WHITE), 
                bgcolor="#10B981", 
                open=True
            )
            page.update()

    # Sayfa Düzeni (Daha havadar ve modern)
    ust_kart = ft.Container(
        content=ft.Row([
            ft.IconButton(
                icon=ft.icons.CALENDAR_MONTH, 
                on_click=lambda _: datepicker.pick_date(), 
                icon_size=28,
                icon_color="#6366F1"
            ),
            bugun_etiketi
        ], alignment=ft.MainAxisAlignment.CENTER),
        bgcolor=ft.colors.WHITE,
        padding=15,
        border_radius=10,
        border=ft.border.all(1, "#E2E8F0"),
        margin=ft.margin.only(bottom=20)
    )

    kaydet_butonu = ft.ElevatedButton(
        "Tümünü Kaydet", 
        on_click=kaydet_click, 
        icon=ft.icons.SAVE, 
        width=float("inf"),
        color=ft.colors.WHITE,
        bgcolor="#6366F1",
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=8),
            padding=15
        )
    )

    page.add(
        ust_kart,
        ft.Text("📅 ÖZEL NOTLAR", weight="bold", color="#475569", size=13),
        ozel_not_input,
        ft.Divider(height=10, color="transparent"),
        ft.Text("🔄 HAFTALIK RUTİN", weight="bold", color="#475569", size=13),
        rutin_not_input,
        ft.Divider(height=10, color="transparent"),
        kaydet_butonu
    )

    # Başlangıç Ayarı
    datepicker.value = datetime.now()
    tarih_secildi(ft.ControlEvent(target="", name="", data="", control=datepicker))

ft.app(target=main)