import sys
import json
import os
from PySide6.QtWidgets import (QApplication, QMainWindow, QCalendarWidget, 
                             QVBoxLayout, QHBoxLayout, QWidget, QTextEdit, 
                             QPushButton, QLabel, QMessageBox)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QPainter, QColor, QFont

class ModernTakvim(QCalendarWidget):
    def __init__(self, notlar, parent=None):
        super().__init__(parent)
        self.notlar = notlar

    def paintCell(self, painter, rect, date):
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)

        # 1. Tablo Çizgileri
        painter.setPen(QColor("#DCDCDC"))
        painter.drawRect(rect)

        # 2. BUGÜN GÖSTERGESİ (Takvim Üstünde)
        is_today = (date == QDate.currentDate())
        is_selected = (date == self.selectedDate())

        if is_selected:
            # Seçili Gün: Mavi Arka Plan
            painter.setBrush(QColor("#0078D4"))
            painter.setPen(Qt.NoPen)
            painter.drawRect(rect.adjusted(1, 1, -1, -1))
            painter.setPen(QColor("white"))
            painter.drawText(rect, Qt.AlignCenter, str(date.day()))
        elif is_today:
            # Bugün: Yeşil Kalın Yazı ve Alt Çizgi
            painter.setPen(QColor("#2ECC71")) # Canlı Yeşil
            font = self.font()
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(rect, Qt.AlignCenter, str(date.day()))
            # Altına küçük bir çizgi
            line_pen = QColor("#2ECC71")
            painter.setPen(line_pen)
            painter.drawLine(rect.left() + 10, rect.bottom() - 5, rect.right() - 10, rect.bottom() - 5)
        else:
            # Standart Günler
            painter.restore()
            super().paintCell(painter, rect, date)
            painter.save()

        # 3. Not Noktası (Sağ Üst)
        tarih_str = date.toString("dd.MM.yyyy")
        if tarih_str in self.notlar and self.notlar[tarih_str].strip():
            painter.setBrush(QColor("white" if is_selected else "#FF0000"))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(rect.right() - 10, rect.top() + 4, 6, 6)
        
        painter.restore()

class TakvimAsistani(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Fatih'in Kişisel Asistanı")
        self.resize(800, 650)
        
        # Veri Yükleme
        self.notlar = self.verileri_yukle("notlar.json")
        self.rutinler = self.verileri_yukle("rutinler.json")

        # Stil (Modern Beyaz)
        self.setStyleSheet("""
            QMainWindow, QWidget { background-color: white; color: #333; font-family: 'Segoe UI'; }
            #BugunHeader { 
                background-color: #F8F9FA; 
                padding: 15px; 
                border-bottom: 2px solid #2ECC71;
                font-size: 18px;
                color: #2ECC71;
                font-weight: bold;
            }
            QTextEdit { border: 1px solid #DDD; border-radius: 5px; background: #FDFDFD; font-size: 14px; }
            QPushButton { background-color: #0078D4; color: white; border-radius: 5px; padding: 10px; font-weight: bold; }
        """)

        ana_dikey_layout = QVBoxLayout()

        # ÜST PANEL: Bugünün Yazılı Göstergesi
        bugun_str = QDate.currentDate().toString("dd MMMM yyyy dddd")
        self.bugun_etiketi = QLabel(f"📍 Bugün: {bugun_str}")
        self.bugun_etiketi.setObjectName("BugunHeader")
        self.bugun_etiketi.setAlignment(Qt.AlignCenter)
        ana_dikey_layout.addWidget(self.bugun_etiketi)

        # ORTA PANEL: Takvim ve Notlar (Yan Yana)
        icerik_layout = QHBoxLayout()
        
        # Sol: Takvim
        self.takvim = ModernTakvim(self.notlar)
        self.takvim.selectionChanged.connect(self.ekrani_guncelle)
        icerik_layout.addWidget(self.takvim, 2)

        # Sağ: Planlayıcı
        sag_panel = QVBoxLayout()
        self.rutin_baslik = QLabel("🔄 Rutin:")
        self.rutin_not = QTextEdit()
        self.ozel_baslik = QLabel("📅 Özel Notlar:")
        self.ozel_not = QTextEdit()
        
        kaydet = QPushButton("Programı Güncelle")
        kaydet.clicked.connect(self.kaydet_islem)

        sag_panel.addWidget(self.rutin_baslik)
        sag_panel.addWidget(self.rutin_not)
        sag_panel.addWidget(self.ozel_baslik)
        sag_panel.addWidget(self.ozel_not)
        sag_panel.addWidget(kaydet)
        
        icerik_layout.addLayout(sag_panel, 1)
        ana_dikey_layout.addLayout(icerik_layout)

        merkezi_widget = QWidget()
        merkezi_widget.setLayout(ana_dikey_layout)
        self.setCentralWidget(merkezi_widget)
        self.ekrani_guncelle()

    def verileri_yukle(self, dosya):
        if os.path.exists(dosya):
            with open(dosya, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def ekrani_guncelle(self):
        tarih = self.takvim.selectedDate()
        gun_adi = tarih.toString("dddd")
        self.rutin_baslik.setText(f"🔄 Her {gun_adi}:")
        self.ozel_not.setPlainText(self.notlar.get(tarih.toString("dd.MM.yyyy"), ""))
        self.rutin_not.setPlainText(self.rutinler.get(gun_adi, ""))

    def kaydet_islem(self):
        # ... (Önceki kayıt mantığıyla aynı)
        pass

if __name__ == "__main__":
    app = QApplication(sys.argv)
    import locale
    try: locale.setlocale(locale.LC_ALL, 'turkish')
    except: pass
    pencere = TakvimAsistani()
    pencere.show()
    sys.exit(app.exec())