"""Frames de vídeos locais pelo backend multimídia Qt, com fila e cache em disco."""
from collections import deque
from hashlib import sha256
from pathlib import Path
from PySide6.QtCore import QObject,QTimer,QUrl,Signal
from PySide6.QtGui import QImage
from PySide6.QtMultimedia import QAudioOutput,QMediaPlayer,QVideoSink


class VideoThumbnails(QObject):
    ready=Signal()

    def __init__(self,directory,parent=None):
        super().__init__(parent)
        self.directory=Path(directory)
        self.queue=deque()
        self.pending=set()
        self.failed=set()
        self.current=None
        self.seeking=False
        self.player=QMediaPlayer(self)
        self.audio=QAudioOutput(self);self.audio.setMuted(True);self.player.setAudioOutput(self.audio)
        self.sink=QVideoSink(self);self.player.setVideoSink(self.sink)
        self.player.mediaStatusChanged.connect(self.status_changed)
        self.player.errorOccurred.connect(self.failed_current)
        self.sink.videoFrameChanged.connect(self.frame_ready)
        self.timer=QTimer(self);self.timer.setSingleShot(True);self.timer.setInterval(12000)
        self.timer.timeout.connect(self.failed_current)

    def thumbnail(self,path):
        source=Path(path)
        try:
            stat=source.stat()
        except OSError:
            return ''
        key=sha256((str(source.resolve())+str(stat.st_size)+str(stat.st_mtime_ns)).encode()).hexdigest()
        target=self.directory/(key+'.jpg')
        if target.is_file():
            return str(target)
        if key not in self.pending and key not in self.failed:
            self.pending.add(key);self.queue.append((key,source,target))
            if self.current is None:QTimer.singleShot(0,self,self.next)
        return ''

    def next(self):
        if self.current is not None or not self.queue:return
        self.current=self.queue.popleft();self.seeking=False
        self.timer.start();self.player.setSource(QUrl.fromLocalFile(str(self.current[1].resolve())))

    def status_changed(self,status):
        if self.current is None:return
        if status==QMediaPlayer.LoadedMedia:
            self.seeking=True
            self.player.setPosition(max(0,round(self.player.duration()*.3)))
            self.player.play()
        elif status==QMediaPlayer.InvalidMedia:
            self.failed_current()

    def frame_ready(self,frame):
        if self.current is None or not self.seeking or not frame.isValid():return
        image=frame.toImage()
        if image.isNull():return
        self.player.pause()
        target=self.current[2]
        try:
            self.directory.mkdir(parents=True,exist_ok=True)
            from PySide6.QtCore import Qt
            image=image.scaled(640,360,Qt.KeepAspectRatio,Qt.SmoothTransformation)
            temporary=target.with_suffix('.tmp')
            if not image.save(str(temporary),'JPEG',85):raise OSError('Frame inválido')
            temporary.replace(target)
        except OSError:
            self.failed.add(self.current[0])
        self.finish()

    def failed_current(self,*args):
        if self.current is None:return
        self.failed.add(self.current[0]);self.finish()

    def finish(self):
        self.timer.stop()
        self.pending.discard(self.current[0]);self.current=None;self.seeking=False
        self.player.stop();self.player.setSource(QUrl())
        self.ready.emit();QTimer.singleShot(0,self,self.next)

    def stop(self):
        self.timer.stop();self.queue.clear();self.pending.clear();self.current=None;self.seeking=False
        self.player.stop();self.player.setSource(QUrl())
