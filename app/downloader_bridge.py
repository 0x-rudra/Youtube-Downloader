"""Python backend exposed to Qt Quick; reuses the existing download modules."""
import os
import threading
import time
from pathlib import Path
from PySide6.QtCore import QObject, Signal, Slot, Property, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtWidgets import QFileDialog
from download_engine import DownloadStopped, build_download_options, describe_download_error, download, is_youtube_url
from download_history import load_history, save_history
from download_quality import AUDIO_QUALITIES, VIDEO_QUALITIES
from video_metadata import fetch_details

class DownloaderBridge(QObject):
    previewReady = Signal(str, str, str, 'QVariantMap')
    previewFailed = Signal(str)
    progressChanged = Signal(str, float)
    finished = Signal(str, str)
    historyChanged = Signal()
    directoryChanged = Signal(str)
    themeChanged = Signal()
    _previewEnded = Signal(int, 'QVariantMap', str)
    _fileSaved = Signal(str)
    _downloadEnded = Signal(str, str)

    def __init__(self):
        super().__init__()
        self.stop_flag = threading.Event()
        self.pause_flag = threading.Event()
        self.busy = False
        self.request_id = 0
        self._theme = 'dark'
        self.history_path = str(Path.home() / '.youtube_downloader_history.json')
        self.entries = load_history(self.history_path)
        self._previewEnded.connect(self.finishPreview, Qt.ConnectionType.QueuedConnection)
        self._fileSaved.connect(self.recordFile, Qt.ConnectionType.QueuedConnection)
        self._downloadEnded.connect(self.finishDownload, Qt.ConnectionType.QueuedConnection)
        self.folder = str(Path.home() / 'Downloads')

    @Property(str, notify=themeChanged)
    def theme(self): return self._theme

    @Slot()
    def toggleTheme(self):
        self._theme = 'light' if self._theme == 'dark' else 'dark'
        self.themeChanged.emit()

    @Property('QStringList', constant=True)
    def qualities(self): return VIDEO_QUALITIES

    @Property('QStringList', constant=True)
    def audioQualities(self): return AUDIO_QUALITIES

    @Property(str, constant=True)
    def defaultFolder(self): return self.folder

    @Property('QVariantList', notify=historyChanged)
    def history(self): return list(self.entries)

    @Slot(result=str)
    def clipboardText(self): return QGuiApplication.clipboard().text().strip()

    @Slot(str, bool)
    def preview(self, url, playlist=False):
        self.request_id += 1
        rid = self.request_id
        url = url.strip()
        if not is_youtube_url(url):
            self.previewFailed.emit('Enter a valid YouTube URL.')
            return
        def work():
            try:
                self._previewEnded.emit(rid, fetch_details(url, playlist), '')
            except Exception as exc:
                self._previewEnded.emit(rid, {}, describe_download_error(exc))
        threading.Thread(target=work, daemon=True).start()

    @Slot(int, 'QVariantMap', str)
    def finishPreview(self, rid, details, error):
        if rid != self.request_id:
            return
        if error:
            self.previewFailed.emit(error)
            return
        title = str(details.get('title', 'Untitled'))
        summary = f"{details.get('uploader', 'Unknown channel')}  ·  {details.get('duration', '—')}  ·  {details.get('views', '—')}"
        self.previewReady.emit(title, summary, details.get('thumbnail') or '', details.get('estimates', {}))

    @Slot()
    def invalidatePreview(self): self.request_id += 1

    @Slot()
    def browseFolder(self):
        path = QFileDialog.getExistingDirectory(None, 'Select download folder', self.folder)
        if path:
            self.folder = path
            self.directoryChanged.emit(path)

    @Slot(str)
    def openFolder(self, path):
        path = os.path.abspath(os.path.expanduser(path))
        if os.path.isdir(path): QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    @Slot(str)
    def openFile(self, path):
        if os.path.isfile(path): QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    @Slot(str)
    def openFileFolder(self, path):
        if path:
            self.openFolder(os.path.dirname(os.path.abspath(path)))

    @Slot()
    def clearHistory(self):
        self.entries.clear()
        save_history(self.history_path, self.entries)
        self.historyChanged.emit()

    @Slot(str, str, str, str, str, str, bool, bool)
    def start(self, url, folder, media, quality, fmt, filename, subtitles, playlist):
        if self.busy:
            return
        url = url.strip()
        if not is_youtube_url(url):
            self.finished.emit('failed', 'Enter a valid YouTube URL.')
            return
        folder = os.path.abspath(os.path.expanduser(folder.strip() or self.folder))
        try:
            opts = build_download_options(folder, filename.strip(), playlist, media, fmt, quality, subtitles)
        except (ValueError, OSError) as exc:
            self.finished.emit('failed', str(exc))
            return
        self.busy = True
        self.stop_flag.clear()
        self.pause_flag.clear()
        def work():
            def progress(status, fraction=None):
                self.progressChanged.emit(str(status), float(fraction) if fraction is not None else -1.0)
            try:
                download(url, folder, opts, stop=self.stop_flag, pause=self.pause_flag, report_progress=progress, report_file=self._fileSaved.emit, max_retries=3)
            except DownloadStopped:
                self._downloadEnded.emit('stopped', '')
            except Exception as exc:
                self._downloadEnded.emit('failed', str(exc) if isinstance(exc, ValueError) else describe_download_error(exc))
            else:
                self._downloadEnded.emit('complete', '')
        threading.Thread(target=work, daemon=True).start()

    @Slot(str)
    def recordFile(self, file_path):
        self.entries.insert(0, {
            'filename': os.path.basename(file_path),
            'path': file_path,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        })
        self.entries = self.entries[:50]
        try:
            save_history(self.history_path, self.entries)
        except OSError as exc:
            self.progressChanged.emit(f"Could not save download history: {exc}", -1.0)
        self.historyChanged.emit()

    @Slot(str, str)
    def finishDownload(self, outcome, message):
        self.busy = False
        self.finished.emit(outcome, message)

    @Slot(bool)
    def setPaused(self, paused):
        if paused: self.pause_flag.set()
        else: self.pause_flag.clear()

    @Slot()
    def stop(self):
        self.stop_flag.set()
        self.pause_flag.clear()
