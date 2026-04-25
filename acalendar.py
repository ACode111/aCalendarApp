import sys
import re
from datetime import datetime
from PySide6.QtWidgets import (QApplication, QMainWindow, QCalendarWidget, 
                             QVBoxLayout, QHBoxLayout, QWidget, QTextEdit, 
                             QPushButton, QLabel, QMessageBox, QDialog, QLineEdit)
from PySide6.QtCore import Qt, QDate, QTime, QTimer, QLocale
from PySide6.QtGui import QPainter, QColor, QFont, QSyntaxHighlighter, QTextCharFormat

# Bulut bağlantısı
from bulut_api import BulutVeritabani

class ActiveTaskHighlighter(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)
        self.vurgu_formati = QTextCharFormat()
        self.vurgu_formati.setFontWeight(QFont.Bold)
        self.vurgu_formati.setForeground(QColor("#EF4444")) 

    def highlightBlock(self, text):
        desen = r'(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})'
        su_an = datetime.now().time()
        for match in re.finditer(desen, text):
            baslangic_str = match.group(1)
            bitis_str = match.group(2)
            try:
                bas_saat = datetime.strptime(baslangic_str, "%H:%M").time()
                bit_saat = datetime.strptime(bitis_str, "%H:%M").time()
                if bas_saat <= su_an <= bit_saat:
                    self.setFormat(0, len(text), self.vurgu_formati)
            except ValueError:
                pass

class ModernCalendar(QCalendarWidget):
    def __init__(self, notlar, yillik_notlar, parent=None):
        super().__init__(parent)
        self.notlar = notlar
        self.yillik_notlar = yillik_notlar
        self.setStyleSheet("QCalendarWidget QWidget { alternate-background-color: #F8FAFC; } QCalendarWidget QAbstractItemView:enabled { color: #334155; selection-background-color: transparent; selection-color: white; }")

    def paintCell(self, painter, rect, date):
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        is_today = (date == QDate.currentDate())
        is_selected = (date == self.selectedDate())

        if is_selected:
            painter.setBrush(QColor("#6366F1"))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(rect.adjusted(2, 2, -2, -2), 6, 6)
            painter.setPen(QColor("white"))
            font = self.font()
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(rect, Qt.AlignCenter, str(date.day()))
        elif is_today:
            painter.fillRect(rect, QColor("white"))
            painter.setPen(QColor("#10B981")) 
            font = self.font()
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(rect, Qt.AlignCenter, str(date.day()))
            painter.drawLine(rect.left() + 15, rect.bottom() - 6, rect.right() - 15, rect.bottom() - 6)
        else:
            painter.fillRect(rect, QColor("white"))
            if date.month() == self.monthShown():
                painter.setPen(QColor("#334155"))
            else:
                painter.setPen(QColor("#CBD5E1"))
            painter.drawText(rect, Qt.AlignCenter, str(date.day()))

        painter.setPen(QColor("#E2E8F0"))
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(rect)

        tarih_str = date.toString("dd.MM.yyyy")
        yillik_str = date.toString("dd.MM") 
        has_normal = tarih_str in self.notlar and self.notlar[tarih_str].strip()
        has_yearly = yillik_str in self.yillik_notlar and self.yillik_notlar[yillik_str].strip()

        if has_normal:
            painter.setBrush(QColor("white" if is_selected else "#EF4444"))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(rect.right() - 14, rect.top() + 6, 6, 6) 
        if has_yearly:
            painter.setBrush(QColor("white" if is_selected else "#F59E0B")) 
            painter.setPen(Qt.NoPen)
            offset = 24 if has_normal else 14
            painter.drawEllipse(rect.right() - offset, rect.top() + 6, 6, 6)
        painter.restore()

class LoginWindow(QDialog):
    def __init__(self, api):
        super().__init__()
        self.api = api
        self.basarili_kullanici = None
        self.setWindowTitle("Login - Personal Assistant")
        self.setFixedSize(350, 300)
        self.setStyleSheet("""
            QDialog { background-color: #F8FAFC; }
            QLabel { color: #334155; font-weight: bold; font-family: 'Segoe UI'; font-size: 14px;}
            QLineEdit { border: 1px solid #CBD5E1; border-radius: 8px; padding: 10px; font-size: 14px; background-color: white;}
            QPushButton { background-color: #6366F1; color: white; border-radius: 8px; padding: 10px; font-weight: bold; font-size: 14px; }
            #BtnKayıt { background-color: #10B981; }
        """)
        layout = QVBoxLayout()
        self.kullanici_input = QLineEdit(); self.kullanici_input.setPlaceholderText("Username")
        self.sifre_input = QLineEdit(); self.sifre_input.setPlaceholderText("Password"); self.sifre_input.setEchoMode(QLineEdit.Password)
        btn_giris = QPushButton("Login"); btn_giris.clicked.connect(self.giris_yap)
        btn_kayit = QPushButton("Register"); btn_kayit.setObjectName("BtnKayıt"); btn_kayit.clicked.connect(self.kayit_ol)
        layout.addWidget(QLabel("Welcome")); layout.addWidget(self.kullanici_input); layout.addWidget(self.sifre_input)
        layout.addWidget(btn_giris); layout.addWidget(btn_kayit)
        self.setLayout(layout)

    def giris_yap(self):
        kadi = self.kullanici_input.text().strip()
        sifre = self.sifre_input.text().strip()
        basarili, mesaj = self.api.giris_yap(kadi, sifre)
        if basarili: self.basarili_kullanici = kadi; self.accept()
        else: QMessageBox.critical(self, "Error", mesaj)

    def kayit_ol(self):
        kadi = self.kullanici_input.text().strip()
        sifre = self.sifre_input.text().strip()
        basarili, mesaj = self.api.kayit_ol(kadi, sifre)
        if basarili: QMessageBox.information(self, "Success", mesaj)
        else: QMessageBox.warning(self, "Error", mesaj)

class CalendarAssistant(QMainWindow):
    def __init__(self, api, kullanici_adi):
        super().__init__()
        self.api = api
        self.kullanici_adi = kullanici_adi
        self.setWindowTitle(f"{self.kullanici_adi.capitalize()}'s Assistant")
        self.resize(850, 850)

        # 1. VERİLERİ İNDİR
        self.verileri_tazele()

        # 2. ARAYÜZ
        self.setStyleSheet("""
            QMainWindow { background-color: #F8FAFC; }
            QWidget { color: #334155; font-family: 'Segoe UI'; }
            #BugunHeader { background-color: #FFFFFF; padding: 15px; border-radius: 10px; border: 1px solid #E2E8F0; font-size: 18px; color: #6366F1; font-weight: bold; }
            QTextEdit { border: 1px solid #CBD5E1; border-radius: 8px; background: #FFFFFF; font-size: 14px; padding: 8px; }
            QPushButton { background-color: #6366F1; color: white; border-radius: 8px; padding: 12px; font-weight: bold; }
        """)

        main_layout = QVBoxLayout()
        self.header = QLabel(); self.header.setObjectName("BugunHeader"); self.header.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.header)

        content_layout = QHBoxLayout()
        self.takvim = ModernCalendar(self.notlar, self.yillik_notlar)
        self.takvim.selectionChanged.connect(self.ekrani_guncelle)
        content_layout.addWidget(self.takvim, 5)

        right_panel = QVBoxLayout()
        self.rutin_label = QLabel("🔄 Routine:"); self.rutin_not = QTextEdit()
        self.antrenman_label = QLabel("💪 Workout:"); self.antrenman_not = QTextEdit()
        self.yillik_label = QLabel("🎂 Yearly Event:"); self.yillik_not = QTextEdit()
        self.ozel_label = QLabel("📅 Special Notes:"); self.ozel_not = QTextEdit()
        
        # Highlighterları bağla
        ActiveTaskHighlighter(self.rutin_not.document())
        ActiveTaskHighlighter(self.antrenman_not.document())
        ActiveTaskHighlighter(self.yillik_not.document())
        ActiveTaskHighlighter(self.ozel_not.document())

        btn_save = QPushButton("Save Schedule to Cloud")
        btn_save.clicked.connect(self.kaydet_islem)

        right_panel.addWidget(self.rutin_label); right_panel.addWidget(self.rutin_not)
        right_panel.addWidget(self.antrenman_label); right_panel.addWidget(self.antrenman_not)
        right_panel.addWidget(self.yillik_label); right_panel.addWidget(self.yillik_not)
        right_panel.addWidget(self.ozel_label); right_panel.addWidget(self.ozel_not)
        right_panel.addWidget(btn_save)
        
        content_layout.addLayout(right_panel, 4)
        main_layout.addLayout(content_layout)

        central = QWidget(); central.setLayout(main_layout); self.setCentralWidget(central)
        
        self.ekrani_guncelle()
        timer = QTimer(self); timer.timeout.connect(self.canli_saat); timer.start(1000)

    def verileri_tazele(self):
        self.notlar = self.api.veri_indir(self.kullanici_adi, "notlar")
        self.rutinler = self.api.veri_indir(self.kullanici_adi, "rutinler")
        self.antrenmanlar = self.api.veri_indir(self.kullanici_adi, "antrenmanlar")
        self.yillik_notlar = self.api.veri_indir(self.kullanici_adi, "yillik_notlar")

    def canli_saat(self):
        tarih = QDate.currentDate().toString("dd MMMM yyyy dddd")
        saat = QTime.currentTime().toString("hh:mm:ss")
        self.header.setText(f"📍 Today: {tarih}   |   🕒 Time: {saat}")

    def ekrani_guncelle(self):
        tarih = self.takvim.selectedDate()
        gun = tarih.toString("dddd")
        yillik_key = tarih.toString("dd.MM")
        tarih_key = tarih.toString("dd.MM.yyyy")

        self.rutin_label.setText(f"🔄 Every {gun}:")
        self.antrenman_label.setText(f"💪 {gun} Workout:")
        
        self.rutin_not.setPlainText(self.rutinler.get(gun, ""))
        self.antrenman_not.setPlainText(self.antrenmanlar.get(gun, ""))
        self.yillik_not.setPlainText(self.yillik_notlar.get(yillik_key, ""))
        self.ozel_not.setPlainText(self.notlar.get(tarih_key, ""))

    def kaydet_islem(self):
        tarih = self.takvim.selectedDate()
        tarih_key = tarih.toString("dd.MM.yyyy")
        yillik_key = tarih.toString("dd.MM")
        gun = tarih.toString("dddd")

        # UI'daki güncel metinleri al
        txt_ozel = self.ozel_not.toPlainText().strip()
        txt_rutin = self.rutin_not.toPlainText().strip()
        txt_antrenman = self.antrenman_not.toPlainText().strip()
        txt_yillik = self.yillik_not.toPlainText().strip()

        changed = False

        # --- KONTROLLER (Hata payını kaldırmak için tek tek) ---
        if txt_ozel != self.notlar.get(tarih_key, ""):
            if txt_ozel: self.notlar[tarih_key] = txt_ozel
            elif tarih_key in self.notlar: del self.notlar[tarih_key]
            changed = True

        if txt_rutin != self.rutinler.get(gun, ""):
            if txt_rutin: self.rutinler[gun] = txt_rutin
            elif gun in self.rutinler: del self.rutinler[gun]
            changed = True

        if txt_antrenman != self.antrenmanlar.get(gun, ""):
            if txt_antrenman: self.antrenmanlar[gun] = txt_antrenman
            elif gun in self.antrenmanlar: del self.antrenmanlar[gun]
            changed = True

        if txt_yillik != self.yillik_notlar.get(yillik_key, ""):
            if txt_yillik: self.yillik_notlar[yillik_key] = txt_yillik
            elif yillik_key in self.yillik_notlar: del self.yillik_notlar[yillik_key]
            changed = True

        if not changed:
            QMessageBox.warning(self, "Warning", "No changes detected to save.")
            return

        try:
            self.api.veri_yukle(self.kullanici_adi, "notlar", self.notlar)
            self.api.veri_yukle(self.kullanici_adi, "rutinler", self.rutinler)
            self.api.veri_yukle(self.kullanici_adi, "antrenmanlar", self.antrenmanlar)
            self.api.veri_yukle(self.kullanici_adi, "yillik_notlar", self.yillik_notlar)
            self.takvim.update()
            QMessageBox.information(self, "Success", "Saved to Cloud!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Upload failed: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    QLocale.setDefault(QLocale(QLocale.English, QLocale.UnitedStates))
    api = BulutVeritabani()
    login = LoginWindow(api)
    if login.exec() == QDialog.Accepted:
        pencere = CalendarAssistant(api, login.basarili_kullanici)
        pencere.show()
        sys.exit(app.exec())