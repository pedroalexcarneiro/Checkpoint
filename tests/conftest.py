import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import shutil
from pathlib import Path
from uuid import uuid4
import pytest
from checkpoint.database import Database
from checkpoint.library import Library

@pytest.fixture
def folder():
    # tempfile cria diretórios sem acesso neste host; mkdir usa ACL herdada.
    path=Path(os.environ.get('CHECKPOINT_TEST_ROOT','.test-data'))/uuid4().hex
    path.mkdir(parents=True)
    yield path
    resolved=path.resolve()
    assert Path(os.environ.get('CHECKPOINT_TEST_ROOT','.test-data')).resolve() in resolved.parents
    shutil.rmtree(resolved)

@pytest.fixture
def library(folder):
    db=Database(folder/'library.sqlite')
    yield Library(db)
    db.close()


@pytest.fixture(scope='session')
def app():
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QFontDatabase
    from checkpoint.theme import DARK
    application=QApplication.instance() or QApplication([])
    font=Path('C:/Windows/Fonts/segoeui.ttf')
    if font.exists(): QFontDatabase.addApplicationFont(str(font))
    application.setStyle('Fusion'); application.setStyleSheet(DARK)
    yield application


@pytest.fixture(autouse=True)
def dispose_test_widgets_while_application_is_alive(request):
    """Qt deve destruir os widgets antes da coleta final do QApplication."""
    yield
    if 'app' not in request.fixturenames:
        return
    from PySide6.QtCore import QCoreApplication,QEvent,QThread
    from PySide6.QtWidgets import QApplication
    from shiboken6 import isValid
    application=QApplication.instance()
    if application is None:
        return
    # Arte e leitores usam somente fixtures locais, mas podem terminar depois
    # da última asserção. Não destruir QThread/raster ativo na limpeza do teste.
    import sys
    module=sys.modules.get('checkpoint.artwork_cache')
    pool=getattr(module,'_pool',None)
    if pool is not None:
        assert pool.waitForDone(5000),'Raster de teste não terminou.'
    widgets=list(application.topLevelWidgets())
    for widget in widgets:
        if not isValid(widget):
            continue
        for job in widget.findChildren(QThread):
            assert not job.isRunning() or job.wait(5000),'Trabalho de teste não terminou.'
        widget.deleteLater()
    QCoreApplication.sendPostedEvents(None,QEvent.DeferredDelete)
    application.processEvents()
