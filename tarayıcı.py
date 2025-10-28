"""
PyQt6 mini-tarayıcı ve yerel .dk site desteği

Nasıl çalışır:
- Normal web URL'leri (http://, https://) gömülü QWebEngineView içinde yüklenir.
- Eğer girilen host ".dk" ile bitiyorsa (örnek: örnek.dk) ve dkwebfolder/<host>/index.html bu .py dosyasının yanında mevcutsa, tarayıcı bu yerel index.html'i açar.
- Eğer klasör yoksa, basit bir hata HTML sayfası gösterilir.

Gereksinimler:
- Python 3.8+
- pip install PyQt6 PyQt6-WebEngine

Klasör yapısı örneği (bu script ile aynı klasörde):
  /my-browser/
    PyQt6_browser_with_dk_support.py
    dkwebfolder/
      örnek.dk/
        index.html
      example.dk/
        index.html

Çalıştır:
  python PyQt6_browser_with_dk_support.py

"""

import sys
import os
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLineEdit, QPushButton, QLabel, QMessageBox
)
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtWebEngineWidgets import QWebEngineView

class DKAwareBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DK-tarayıcı PyQt6")
        self.resize(1000, 700)

        try:
            self.script_dir = Path(__file__).resolve().parent
        except NameError:
            self.script_dir = Path.cwd()

        self.dk_folder = self.script_dir / "dkwebfolder"

        central = QWidget()
        self.setCentralWidget(central)
        vbox = QVBoxLayout(central)

        top = QHBoxLayout()
        self.back_btn = QPushButton("◀")
        self.back_btn.setFixedWidth(40)
        self.back_btn.clicked.connect(self.go_back)
        top.addWidget(self.back_btn)

        self.forward_btn = QPushButton("▶")
        self.forward_btn.setFixedWidth(40)
        self.forward_btn.clicked.connect(self.go_forward)
        top.addWidget(self.forward_btn)

        self.reload_btn = QPushButton("⟳")
        self.reload_btn.setFixedWidth(40)
        self.reload_btn.clicked.connect(self.reload_page)
        top.addWidget(self.reload_btn)

        self.address_bar = QLineEdit()
        self.address_bar.setPlaceholderText("URL veya .dk host girin (örn: örnek.dk)")
        self.address_bar.returnPressed.connect(self.load_from_address)
        top.addWidget(self.address_bar, 1)

        self.go_btn = QPushButton("Git")
        self.go_btn.clicked.connect(self.load_from_address)
        top.addWidget(self.go_btn)

        vbox.addLayout(top)

        self.view = QWebEngineView()
        vbox.addWidget(self.view, 1)

        bottom = QHBoxLayout()
        self.info_label = QLabel(self._dk_folder_status_text())
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        bottom.addWidget(self.info_label)

        self.show_local_btn = QPushButton("dkwebfolder'u Aç")
        self.show_local_btn.clicked.connect(self.open_dk_folder_in_explorer)
        bottom.addWidget(self.show_local_btn)

        # Yeni: Anasayfa'da güncellemeleri gör düğmesi
        self.update_btn = QPushButton("Güncellemeleri Gör")
        self.update_btn.clicked.connect(self.open_update_website)
        bottom.addWidget(self.update_btn)

        vbox.addLayout(bottom)

        self.view.urlChanged.connect(self._update_address_bar_from_view)
        self.view.loadFinished.connect(self._update_nav_buttons)

        self.view.setHtml(self._default_start_html())

    def _dk_folder_status_text(self):
        if self.dk_folder.exists() and self.dk_folder.is_dir():
            return f"dkwebfolder bulundu: {self.dk_folder}"
        else:
            return "dkwebfolder bulunamadı. .dk yerel siteler kullanılamayacak."

    def open_dk_folder_in_explorer(self):
        if not self.dk_folder.exists():
            QMessageBox.information(self, "dkwebfolder", "dkwebfolder script'in yanında bulunamadı.")
            return
        path = str(self.dk_folder)
        if sys.platform.startswith('win'):
            os.startfile(path)
        elif sys.platform.startswith('darwin'):
            os.system(f'open "{path}"')
        else:
            os.system(f'xdg-open "{path}"')

    # Yeni: Güncellemeleri göster
    def open_update_website(self):
        url = QUrl("https://github.com/lattesiber/dkpyqt6-g-ncelleme")
        self.view.load(url)

    def _default_start_html(self):
        return """
        <!doctype html>
        <html>
        <head><meta charset='utf-8'><title>DK-tarayıcı</title></head>
        <body style='background:#111;color:#eee;font-family:sans-serif;padding:20px;'>
        <h1>DK-tarayıcı PyQt6</h1>
        <p>Adres çubuğuna normal bir URL (https://example.com) veya bir .dk hostu (örn: örnek.dk) yazın.</p>
        <p>Eğer <code>dkwebfolder/örnek.dk/index.html</code> klasörü script ile aynı yerde mevcutsa yerel olarak açılacaktır.</p>
        <p>Alt kısımdaki "Güncellemeleri Gör" düğmesi ile projenin GitHub sayfasına gidebilirsiniz.</p>
        </body></html>
        """

    def _make_local_index_url_for_dk(self, host: str) -> QUrl | None:
        candidate_index = self.dk_folder / host / "index.html"
        if candidate_index.exists() and candidate_index.is_file():
            return QUrl.fromLocalFile(str(candidate_index))
        return None

    def load_from_address(self):
        text = self.address_bar.text().strip()
        if not text:
            return
        lower = text.lower()
        if lower.endswith('.dk'):
            host = text
            if '://' in text:
                host = text.split('://', 1)[1]
            host = host.split('/', 1)[0]

            local_url = self._make_local_index_url_for_dk(host)
            if local_url:
                self.view.load(local_url)
                return
            else:
                self.view.setHtml(self._dk_not_found_html(host))
                return

        if '://' not in text:
            url_text = 'https://' + text
        else:
            url_text = text
        url = QUrl(url_text)
        if not url.isValid():
            self.view.setHtml(self._bad_url_html(text))
            return
        self.view.load(url)

    def _dk_not_found_html(self, host: str) -> str:
        return f"""
        <!doctype html>
        <html>
        <head><meta charset='utf-8'><title>{host} - Bulunamadı</title></head>
        <body style='background:#222;color:#fff;font-family:sans-serif;padding:20px;'>
        <h1>{host} bulunamadı</h1>
        <p>Yerel .dk sitesi <b>{host}</b> dkwebfolder içinde bulunamadı.</p>
        <p>Beklenen konum: <code>{self.dk_folder / host / 'index.html'}</code></p>
        <p>.dk web sitesini eklemek için bu web siteyi gidin:https://forms.gle/Za2yyk8NbPH3xN217</p>
        </body></html>
        """

    def _bad_url_html(self, text: str) -> str:
        return f"""
        <!doctype html>
        <html>
        <head><meta charset='utf-8'><title>Geçersiz URL</title></head>
        <body style='background:#222;color:#fff;font-family:sans-serif;padding:20px;'>
        <h1>Geçersiz URL</h1>
        <p>Şu URL anlaşılamadı: <b>{text}</b></p>
        </body></html>
        """

    def _update_address_bar_from_view(self, qurl: QUrl):
        if qurl.isLocalFile():
            local_path = Path(qurl.toLocalFile())
            try:
                rel = local_path.relative_to(self.dk_folder)
                host = rel.parts[0]
                self.address_bar.setText(host)
                return
            except Exception:
                pass
            self.address_bar.setText(qurl.toString())
            return
        self.address_bar.setText(qurl.toString())

    def _update_nav_buttons(self):
        self.back_btn.setEnabled(self.view.history().canGoBack())
        self.forward_btn.setEnabled(self.view.history().canGoForward())

    def go_back(self):
        if self.view.history().canGoBack():
            self.view.back()

    def go_forward(self):
        if self.view.history().canGoForward():
            self.view.forward()

    def reload_page(self):
        self.view.reload()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = DKAwareBrowser()
    win.show()
    sys.exit(app.exec())
