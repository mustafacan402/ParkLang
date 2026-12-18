"""Masaüstü uygulamasının giriş noktası."""
import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from .ui import BaslangicPenceresi


def main() -> int:
    uygulama = QApplication(sys.argv)
    uygulama.setApplicationName("ParkLang")
    try:
        pencere = BaslangicPenceresi()
    except (OSError, UnicodeError, ValueError) as hata:
        QMessageBox.critical(None, "ParkLang", f"Grammar dosyası yüklenemedi.\n{hata}")
        return 1
    pencere.show()
    return uygulama.exec()


if __name__ == "__main__":
    sys.exit(main())
