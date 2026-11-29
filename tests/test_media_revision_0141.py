from pathlib import Path
from PySide6.QtGui import QImage,QColor
from checkpoint.media_folders import managed_folder
from checkpoint.media_index import MediaFolderIndex,signature


def test_moved_memory_preserves_id_caption_and_date(library,app,folder):
    identity=library.save_game({'title':'Jogo'})
    original=folder/'captura.png';image=QImage(32,32,QImage.Format_RGB32);image.fill(QColor('red'));assert image.save(str(original))
    library.add_media(identity,original,'Minha legenda')
    before=dict(library.sql.execute('SELECT * FROM media_files').fetchone())
    target=managed_folder(library,identity);target.mkdir(parents=True);moved=target/original.name;original.rename(moved)
    index=MediaFolderIndex(library);index.timer.stop()
    try:
        index.accept(({}, {}, [(identity,str(moved),'image',signature(moved))],{str(original)},set()))
        after=dict(library.sql.execute('SELECT * FROM media_files').fetchone())
        assert after=={**before,'path':str(moved)}
        assert not index.missing and not original.exists() and moved.exists()
    finally:index.stop()


def test_video_thumbnail_decodes_real_frame_without_changing_original(app,tmp_path):
    import shutil,time
    from PySide6.QtTest import QTest
    from checkpoint.video_thumbnails import VideoThumbnails
    clip=tmp_path/'clip.mp4'
    shutil.copyfile(Path(__file__).parent/'fixtures'/'thumbnail-blue.mp4',clip)
    original=clip.read_bytes();service=VideoThumbnails(tmp_path/'cache')
    try:
        assert service.thumbnail(clip)==''
        end=time.monotonic()+15;path=''
        while not path and time.monotonic()<end:
            QTest.qWait(20);path=service.thumbnail(clip)
        assert path and Path(path).is_file()
        frame=QImage(path)
        assert not frame.isNull() and frame.pixelColor(frame.width()//2,frame.height()//2).blue()>220
        assert clip.read_bytes()==original
    finally:service.stop()


def test_closing_waits_for_background_memory_read_without_modal(library,app,monkeypatch):
    import time
    from checkpoint.window import MainWindow
    from checkpoint import media_index
    window=MainWindow(library)
    original=media_index.scan_library
    def slow_read(*args):
        time.sleep(.05);return original(*args)
    monkeypatch.setattr(media_index,'scan_library',slow_read)
    monkeypatch.setattr('checkpoint.window.QMessageBox.information',lambda *args:(_ for _ in ()).throw(AssertionError('Leitura de pastas não exige confirmação.')))
    window.media_index.scan();job=window.media_index.job
    assert window.close()
    assert not job.isRunning() and window.media_index.stopped
    app.processEvents()
