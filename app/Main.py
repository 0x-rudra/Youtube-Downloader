"""Desktop launcher. Run with: python app/Main.py."""

import sys
from pathlib import Path


def main():
    try:
        from PySide6.QtCore import QUrl
        from PySide6.QtQml import QQmlApplicationEngine
        from PySide6.QtQuickControls2 import QQuickStyle
        from PySide6.QtWidgets import QApplication

        from downloader_bridge import DownloaderBridge
    except ModuleNotFoundError as error:
        print(f"Cannot start the GUI: {error}.\n"
              "Install dependencies with: python -m pip install -r app/requirements.txt",
              file=sys.stderr)
        return 1

    app = QApplication(sys.argv)
    app.setApplicationName("YouTube Downloader")
    QQuickStyle.setStyle("Basic")
    bridge = DownloaderBridge()
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("backend", bridge)
    engine.load(QUrl.fromLocalFile(str(Path(__file__).resolve().with_name("Main.qml"))))
    if not engine.rootObjects():
        return 1
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
