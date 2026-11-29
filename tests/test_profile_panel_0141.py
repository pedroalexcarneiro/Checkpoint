from checkpoint.window import MainWindow
from checkpoint.profile_panel import ProfilePanel


def test_profile_draft_limits_persistence_and_cover_geometry(library,app):
    library.set_setting('prices.auto',False);library.set_setting('artwork.auto',False)
    window=MainWindow(library);panel=ProfilePanel(window)
    assert not panel.isWindow() and panel.parentWidget() is window.centralWidget()
    panel.name.setText('Yuwe');panel.bio.setPlainText('a'*250)
    assert len(panel.bio.toPlainText())==200 and panel.bio.height()==89
    assert library.setting('profile.name') is None
    panel.draft['favorites']=[{'title':'Jogo '+str(i),'cover':''} for i in range(4)]
    panel.draft['planned']=[{'title':'Plano '+str(i),'cover':''} for i in range(4)]
    panel.refresh_games()
    assert not panel.sections['planned'][1].isEnabled()
    holder=panel.sections['favorites'][0]
    for index in range(holder.layout().count()):
        tile=holder.layout().itemAt(index).widget();assert abs(tile.width()/tile.height()-2/3)<.01
        assert tile.rect().contains(tile.children()[0].geometry())
    assert panel.save()
    assert library.setting('profile.bio')=='a'*200 and library.setting('profile.name')=='Yuwe'
    assert len(library.setting('profile.planned'))==4
    assert library.owned_games()==[]
    panel.backdrop.deleteLater();panel.deleteLater();window.close();app.processEvents()


def test_unsaved_profile_choices_are_horizontal_and_respect_decision(library,app):
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QPushButton
    window=MainWindow(library);panel=ProfilePanel(window);panel.name.setText('Rascunho')
    failures=[]
    def choose(caption):
        def interact():
            try:
                dialog=app.activeModalWidget();buttons=dialog.findChildren(QPushButton)
                assert len(buttons)==3
                assert len({button.mapTo(dialog,button.rect().topLeft()).y() for button in buttons})==1
                next(button for button in buttons if button.text()==caption).click()
            except BaseException as error:
                failures.append(error);app.activeModalWidget().reject()
        QTimer.singleShot(0,interact)
    choose('Continuar editando');assert not panel.confirm_close()
    assert library.setting('profile.name') is None
    choose('Descartar alterações');assert panel.confirm_close()
    assert library.setting('profile.name') is None
    choose('Salvar e sair');assert panel.confirm_close()
    assert library.setting('profile.name')=='Rascunho'
    assert not failures
    panel.backdrop.deleteLater();panel.deleteLater();window.close();app.processEvents()


def test_game_detail_keeps_origin_on_refresh_and_back(library,app):
    from PySide6.QtWidgets import QPushButton
    identity=library.save_game({'title':'Jogo de teste'})
    window=MainWindow(library)
    for origin in (0,1,3,4):
        window.navigate(origin);window.detail(identity);window.detail(identity)
        assert window.detail_origin==origin and window.nav_buttons[origin].isChecked()
        window.detail_page.findChild(QPushButton,'detailBack').click()
        assert window.current_page==origin and window.current_game is None
    window.close()


def test_external_profile_game_can_use_local_cover_without_becoming_owned(library,app,folder,monkeypatch):
    from checkpoint.profile_panel import GamePicker
    from PySide6.QtGui import QImage,QColor
    from pathlib import Path
    path=folder/'capa.png';image=QImage(60,90,QImage.Format_RGB32);image.fill(QColor('blue'));assert image.save(str(path))
    original=path.read_bytes()
    monkeypatch.setattr('checkpoint.profile_panel.QFileDialog.getOpenFileName',lambda *args:(str(path),''))
    picker=GamePicker(library,None);picker.manual('Jogo fora da biblioteca')
    assert picker.selected['title']=='Jogo fora da biblioteca'
    assert Path(picker.selected['cover']).is_file() and picker.selected['cover']!=str(path)
    assert path.read_bytes()==original and library.owned_games()==[]


def test_new_panel_avatar_crop_saves_copy_and_preserves_source(library,app,folder,monkeypatch):
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QSlider
    from PySide6.QtGui import QImage,QColor
    from pathlib import Path
    path=folder/'original.png';image=QImage(120,80,QImage.Format_RGB32);image.fill(QColor('red'));assert image.save(str(path))
    original=path.read_bytes();window=MainWindow(library);panel=ProfilePanel(window)
    monkeypatch.setattr('checkpoint.profile_panel.QFileDialog.getOpenFileName',lambda *args:(str(path),''))
    def crop():
        dialog=app.activeModalWidget();dialog.findChild(QSlider).setValue(180);dialog.accept()
    QTimer.singleShot(0,crop);panel.choose_image('avatar')
    assert library.setting('profile.avatar') is None
    assert panel.save()
    cached=Path(library.setting('profile.avatar'))
    assert cached.is_file() and cached!=path and path.read_bytes()==original
    avatar=QImage(str(cached));assert avatar.width()==avatar.height()
    assert library.setting('profile.avatar_crop')['zoom']==1.8
    panel.backdrop.deleteLater();panel.deleteLater();window.close();app.processEvents()
