"""Perfil local em painel limitado, com rascunho e expansão a partir do avatar."""
import json
from copy import deepcopy
from math import hypot
from pathlib import Path
from PySide6.QtCore import Qt,QPoint,QRect,QRectF,QSize,QVariantAnimation,QEasingCurve,QEvent
from PySide6.QtGui import QPainter,QPainterPath,QColor,QPixmap,QRegion,QIcon
from PySide6.QtWidgets import (QDialog,QWidget,QLabel,QVBoxLayout,QHBoxLayout,QGridLayout,
    QLineEdit,QTextEdit,QScrollArea,QPushButton,QFileDialog,QListWidget,QListWidgetItem,QGraphicsBlurEffect,QSlider)
from .design_system import CardSurface,IconButton,colors,ArtworkButton
from .ui_components import text,action
from .profile_dialog import ProfileDialog,avatar_icon
from .integrations.images import ImageCache


class GamePicker(QDialog):
    def __init__(self,library,parent):
        super().__init__(parent);self.library=library;self.selected=None
        from .dialog_style import prepare_dialog
        prepare_dialog(self);self.setWindowTitle('Escolher jogo');self.resize(560,600)
        layout=QVBoxLayout(self);layout.setContentsMargins(24,24,24,24);layout.setSpacing(12)
        layout.addWidget(text('Escolher jogo','sectionTitle'))
        search=QLineEdit();search.setMaxLength(160);search.setPlaceholderText('Buscar na biblioteca');search.setClearButtonEnabled(True);layout.addWidget(search)
        self.games=QListWidget();self.games.setIconSize(QSize(48,72));layout.addWidget(self.games,1)
        for game in library.owned_games():
            item=QListWidgetItem(QIcon(game.get('cover') or ''),game['title']);item.setData(Qt.UserRole,{'id':game['id'],'title':game['title'],'cover':game.get('cover') or ''})
            item.setSizeHint(QSize(0,84));self.games.addItem(item)
        def filter_games(value):
            for index in range(self.games.count()):
                item=self.games.item(index);item.setHidden(value.casefold() not in item.text().casefold())
        search.textChanged.connect(filter_games);self.games.itemDoubleClicked.connect(self.choose)
        self.error=text('','error');layout.addWidget(self.error)
        buttons=QHBoxLayout();buttons.setSpacing(8);buttons.addWidget(action('Buscar no catálogo',lambda:self.catalog(search.text())))
        buttons.addWidget(action('Adicionar com capa',lambda:self.manual(search.text())))
        buttons.addStretch();buttons.addWidget(action('Cancelar',self.reject));buttons.addWidget(action('Escolher',self.choose,True));layout.addLayout(buttons)

    def choose(self,*args):
        item=self.games.currentItem()
        if item:self.selected=item.data(Qt.UserRole);self.accept()

    def manual(self,query):
        title=query.strip()
        if not title:self.error.setText('Digite o nome do jogo antes de escolher a capa.');return
        path,_=QFileDialog.getOpenFileName(self,'Capa do jogo','','Imagens (*.png *.jpg *.jpeg *.webp)')
        if not path:return
        if ProfileDialog.read_photo(path).isNull():self.error.setText('Use uma capa estática válida de até 25 MB.');return
        try:cover=ImageCache(self.library.db.path.parent/'images'/'profile').store(Path(path).read_bytes())
        except Exception:self.error.setText('Não foi possível guardar a capa.');return
        self.selected={'title':title,'cover':cover,'provider':'manual','external_id':title.casefold()};self.accept()

    def catalog(self,query):
        from .catalog_picker import CatalogPicker
        picker=CatalogPicker(query,self)
        if picker.exec()!=QDialog.Accepted:return
        result=picker.selected_result
        if not result:return
        # Escolher no perfil não cria posse, ROM ou registro na Biblioteca.
        self.selected={'provider':result.provider,'external_id':result.external_id,'title':result.title,'cover':''}
        image=result.images.get('cover') if result.images else None
        if image:
            from .jobs import Job
            self.job=Job(lambda:ImageCache(self.library.db.path.parent/'images'/'profile').download(image),self)
            self.setEnabled(False)
            self.job.succeeded.connect(self.cover_ready)
            self.job.failed.connect(lambda error:self.error.setText('Não foi possível obter a capa. Tente novamente ou escolha outro jogo.'))
            self.job.finished.connect(self.cover_finished);self.job.start()
        else:
            self.error.setText('O catálogo não retornou capa. Escolha outra fonte no catálogo.')

    def cover_ready(self,path):
        self.selected['cover']=path

    def cover_finished(self):
        self.setEnabled(True)
        if self.selected and self.selected.get('cover'):self.accept()

    def reject(self):
        if getattr(self,'job',None) is not None and self.job.isRunning():return
        super().reject()


class ProfileBanner(QWidget):
    def __init__(self,panel):
        super().__init__();self.panel=panel;self.setFixedHeight(230)
        self.avatar=QPushButton(self);self.avatar.setFixedSize(92,92);self.avatar.setIconSize(QSize(86,86));self.avatar.setAccessibleName('Alterar foto de perfil');self.avatar.setStyleSheet('border-radius: 46px; padding: 0px; font-size: 28px; font-weight: 600;')
        self.avatar.clicked.connect(lambda:panel.choose_image('avatar'))
        self.camera=IconButton('camera','Alterar foto de perfil',lambda:panel.choose_image('avatar'),self);self.camera.setFixedSize(24,24);self.camera.setStyleSheet('QPushButton#iconButton {background: '+colors()['input']+'; border: 1px solid '+colors()['border']+'; border-radius: 12px;}')
        self.name=text(panel.name.text(),'title');self.name.setParent(self);self.name.setWordWrap(False);self.name.setFixedHeight(40)
        self.edit=IconButton('edit','Editar banner',lambda:panel.choose_image('banner'),self);self.edit.setStyleSheet('QPushButton#iconButton {background: '+colors()['input']+'; border: 1px solid '+colors()['border']+'; border-radius: 8px;}')
        self.refresh()

    def refresh(self):
        icon=avatar_icon(self.panel.draft['avatar'],86)
        if getattr(self.panel,'cropped_avatar',None) is not None:
            from .profile_dialog import avatar_icon_from_image
            icon=QIcon(avatar_icon_from_image(self.panel.cropped_avatar,86))
        self.avatar.setIcon(icon)
        self.avatar.setText('' if self.panel.draft['avatar'] else (self.panel.name.text() or 'P')[:1].upper())
        self.name.setToolTip(self.panel.name.text() or 'Meu perfil');self.name.setText(self.name.fontMetrics().elidedText(self.name.toolTip(),Qt.ElideRight,max(1,self.name.width())))
        if getattr(self,'art_path',None)!=self.panel.draft['banner']:
            self.art_path=self.panel.draft['banner'];self.art=QPixmap(self.art_path)
        self.update()

    def resizeEvent(self,event):
        self.avatar.move(24,self.height()-112);self.camera.move(98,self.height()-38);self.name.move(134,self.height()-84);self.name.setFixedWidth(max(1,self.width()-202));self.name.setText(self.name.fontMetrics().elidedText(self.name.toolTip(),Qt.ElideRight,self.name.width()))
        self.edit.move(self.width()-52,self.height()-48);super().resizeEvent(event)

    def paintEvent(self,event):
        painter=QPainter(self);painter.setRenderHint(QPainter.SmoothPixmapTransform)
        painter.fillRect(self.rect(),QColor(colors()['selected']))
        pix=self.art
        if not pix.isNull():
            pix=pix.scaled(self.size(),Qt.KeepAspectRatioByExpanding,Qt.SmoothTransformation)
            painter.drawPixmap((self.width()-pix.width())//2,(self.height()-pix.height())//2,pix)
        from PySide6.QtGui import QLinearGradient
        gradient=QLinearGradient(0,40,0,self.height());gradient.setColorAt(0,QColor(0,0,0,0));gradient.setColorAt(1,QColor(0,0,0,190));painter.fillRect(self.rect(),gradient)


class ProfilePanel(QDialog):
    def __init__(self,window):
        super().__init__(window.centralWidget());self.setWindowFlags(Qt.Widget)
        self.window=window;self.library=window.library;self.closing=False;self.animating=False
        self.draft={key:self.library.setting('profile.'+key,default) for key,default in
                    [('name','Meu perfil'),('avatar',''),('avatar_original',''),('avatar_crop',{}),('banner',''),('bio',''),('favorite',None),('favorites',[]),('planned',[])]}
        self.original=deepcopy(self.draft)
        self.setObjectName('profilePanel');self.setWindowTitle('Meu perfil')
        self.setAttribute(Qt.WA_StyledBackground)
        self.setStyleSheet('QDialog#profilePanel { background: '+colors()['surface']+'; border: 1px solid '+colors()['border']+'; border-radius: 18px; }')
        self.backdrop=QLabel(window.centralWidget());self.backdrop.setPixmap(window.centralWidget().grab());self.backdrop.setScaledContents(True)
        effect=QGraphicsBlurEffect(self.backdrop);effect.setBlurRadius(22);self.backdrop.setGraphicsEffect(effect)
        self.backdrop.installEventFilter(self);window.centralWidget().installEventFilter(self)
        layout=QVBoxLayout(self);layout.setContentsMargins(1,1,1,12);layout.setSpacing(0)
        top=QHBoxLayout();top.setContentsMargins(20,8,12,8);top.addWidget(text('Meu perfil','cardTitle'));top.addStretch();top.addWidget(IconButton('close','Fechar perfil',self.reject));layout.addLayout(top)
        self.name=QLineEdit(self.draft['name']);self.name.setMaxLength(40);self.name.setAccessibleName('Nome de exibição')
        self.banner=ProfileBanner(self);layout.addWidget(self.banner)
        scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(QScrollArea.NoFrame);layout.addWidget(scroll,1)
        body=QWidget();form=QVBoxLayout(body);form.setContentsMargins(24,18,24,18);form.setSpacing(14);scroll.setWidget(body)
        form.addWidget(text('Nome de exibição','caption'));form.addWidget(self.name)
        form.addWidget(text('Bio','caption'));self.bio=QTextEdit();self.bio.setAcceptRichText(False);self.bio.setPlainText(self.draft['bio']);self.bio.setFixedHeight(89);self.bio.setAccessibleName('Bio, até 200 caracteres');form.addWidget(self.bio)
        self.counter=text('','caption');self.counter.setAlignment(Qt.AlignRight);form.addWidget(self.counter)
        self.bio.textChanged.connect(self.bio_changed);self.bio_changed();self.name.textChanged.connect(self.name_changed)
        self.sections={}
        for key,title,limit in [('favorite','Jogo favorito',1),('favorites','Jogos favoritos',20),('planned','Quero jogar',4)]:
            card=CardSurface();inside=QVBoxLayout(card);inside.setContentsMargins(16,16,16,16);inside.setSpacing(12)
            head=QHBoxLayout();head.addWidget(text(title,'cardTitle'));head.addStretch();add=IconButton('plus','Escolher '+title.lower(),lambda checked=False,k=key:self.add_game(k));head.addWidget(add);inside.addLayout(head)
            if key=='favorites':inside.addWidget(text('Adicionar até 20 jogos','caption'))
            holder=QWidget();inside.addWidget(holder);self.sections[key]=(holder,add,limit);form.addWidget(card)
        self.refresh_games();form.addStretch()
        self.error=text('','error');layout.addWidget(self.error)
        footer=QHBoxLayout();footer.setSpacing(10);footer.setContentsMargins(20,10,20,0);footer.addStretch();footer.addWidget(action('Cancelar',self.reject));footer.addWidget(action('Salvar alterações',self.save_and_close,True));layout.addLayout(footer)
        self.animation=QVariantAnimation(self);self.animation.setDuration(420);self.animation.setEasingCurve(QEasingCurve.InOutCubic)
        self.animation.valueChanged.connect(self.reveal);self.animation.finished.connect(self.animation_finished)
        self.position_panel();self.backdrop.setGeometry(window.centralWidget().rect());self.backdrop.show();self.backdrop.raise_()

    def resizeEvent(self,event):
        super().resizeEvent(event)
        width=min(120,max(72,(self.width()-116)//4))
        if hasattr(self,'sections') and getattr(self,'cover_width',None)!=width:
            self.cover_width=width;self.refresh_games()

    def position_panel(self):
        root=self.window.centralWidget();self.resize(min(780,max(500,round(root.width()*.51))),max(560,root.height()-40))
        self.move(QPoint(root.width()-self.width()-20,20))

    def open_from_avatar(self):
        self.show();self.raise_();self.animation.setStartValue(0.0);self.animation.setEndValue(1.0);self.animating=True;self.animation.start()

    def reveal(self,value):
        origin=self.mapFromGlobal(self.window.profile_button.mapToGlobal(QPoint(24,self.window.profile_button.height()//2)))
        radius=20+float(value)*hypot(self.width(),self.height())
        self.setMask(QRegion(QRect(round(origin.x()-radius),round(origin.y()-radius),round(radius*2),round(radius*2)),QRegion.Ellipse))

    def animation_finished(self):
        self.animating=False
        if self.closing:
            self.backdrop.deleteLater();self.window.centralWidget().removeEventFilter(self);super().reject();self.deleteLater()
        else:self.clearMask()

    def eventFilter(self,obj,event):
        if obj is self.backdrop and event.type()==QEvent.MouseButtonPress:self.reject();return True
        if obj is self.window.centralWidget() and event.type()==QEvent.Resize:
            self.backdrop.setGeometry(obj.rect());self.position_panel()
        return super().eventFilter(obj,event)

    def name_changed(self,value):
        self.draft['name']=value;self.banner.refresh()

    def bio_changed(self):
        value=self.bio.toPlainText()
        if len(value)>200:
            cursor=self.bio.textCursor();position=cursor.position();self.bio.blockSignals(True);self.bio.setPlainText(value[:200]);cursor=self.bio.textCursor();cursor.setPosition(min(position,200));self.bio.setTextCursor(cursor);self.bio.blockSignals(False);value=value[:200]
        self.draft['bio']=value;self.counter.setText(f'{len(value)}/200')

    def choose_image(self,key):
        path,_=QFileDialog.getOpenFileName(self,'Foto de perfil' if key=='avatar' else 'Banner do perfil','','Imagens (*.png *.jpg *.jpeg *.webp)')
        if not path:return
        if ProfileDialog.read_photo(path).isNull():self.error.setText('Use uma imagem estática válida de até 25 MB.');return
        if key=='avatar':
            from .avatar_crop import AvatarCrop
            from .dialog_style import prepare_dialog
            crop_dialog=prepare_dialog(QDialog(self));crop_dialog.setWindowTitle('Ajustar foto');crop_layout=QVBoxLayout(crop_dialog)
            crop=AvatarCrop(crop_dialog);crop.set_source(ProfileDialog.read_photo(path));crop_layout.addWidget(crop,0,Qt.AlignCenter)
            slider=QSlider(Qt.Horizontal);slider.setRange(100,400);slider.setValue(100);slider.setAccessibleName('Zoom da foto');slider.valueChanged.connect(crop.set_zoom);crop_layout.addWidget(slider)
            controls=QHBoxLayout();controls.setSpacing(10);controls.addWidget(action('Cancelar',crop_dialog.reject));controls.addWidget(action('Usar foto',crop_dialog.accept,True));crop_layout.addLayout(controls)
            if crop_dialog.exec()!=QDialog.Accepted:return
            self.cropped_avatar=crop.render_avatar();self.draft['avatar_original']=path;self.draft['avatar_crop']=crop.state()
        self.draft[key]=path;self.banner.refresh();self.error.clear()

    def add_game(self,key):
        holder,add,limit=self.sections[key]
        if key!='favorite' and len(self.draft[key])>=limit:return
        picker=GamePicker(self.library,self)
        if picker.exec()!=QDialog.Accepted:return
        game=picker.selected
        def game_key(row):
            if row.get('id') is not None:return ('library',row['id'])
            return (row.get('provider') or 'manual',str(row.get('external_id') or row['title']).casefold())
        if key=='favorite':
            previous=self.draft[key]
            note=previous.get('note','') if previous and game_key(previous)==game_key(game) else ''
            self.draft[key]={**game,'note':note}
        elif not any(game_key(item)==game_key(game) for item in self.draft[key]):self.draft[key].append(game)
        self.refresh_games()

    def remove_game(self,key,index):
        if key=='favorite':self.draft[key]=None
        else:self.draft[key].pop(index)
        self.refresh_games()

    def refresh_games(self):
        width=min(120,max(72,(self.width()-116)//4));height=width*3//2;self.cover_width=width
        for key,(holder,add,limit) in self.sections.items():
            grid=holder.layout()
            if grid is None:grid=QGridLayout(holder);grid.setContentsMargins(0,0,0,0);grid.setSpacing(12)
            while grid.count():
                item=grid.takeAt(0)
                if item.widget():
                    item.widget().hide()
                    item.widget().deleteLater()
            games=[self.draft[key]] if key=='favorite' and self.draft[key] else [] if key=='favorite' else self.draft[key]
            add.setEnabled(key=='favorite' or len(games)<limit)
            for index,game in enumerate(games):
                tile=QWidget();tile.setFixedSize(width,height)
                from .memory_artwork import MemoryArtwork,memory_cache
                cover=MemoryArtwork(game.get('cover') or '',game['title'],lambda:None,memory_cache(self.window),height,tile);cover.setMinimumWidth(0);cover.setFixedSize(width,height)
                remove=IconButton('close','Remover '+game['title'],lambda checked=False,k=key,i=index:self.remove_game(k,i),tile);remove.setFixedSize(24,24);remove.setStyleSheet('QPushButton#iconButton {background: '+colors()['input']+'; border-radius: 12px;}');remove.move(width-26,2)
                grid.addWidget(tile,index//4,index%4,Qt.AlignLeft)
                if key=='favorite':
                    info=QWidget();inside=QVBoxLayout(info);inside.addWidget(text(game['title'],'cardTitle'))
                    note=QLineEdit(game.get('note',''));note.setMaxLength(90);note.setPlaceholderText('O que esse jogo significa para você?');note.textChanged.connect(lambda value:self.draft['favorite'].update(note=value));inside.addWidget(note);inside.addStretch();grid.addWidget(info,0,1,1,3)
            if not games:grid.addWidget(text('Escolha um jogo' if key=='favorite' else 'Nenhum jogo escolhido','caption'),0,0,1,4)
            for column in range(4):grid.setColumnStretch(column,1)

    def save(self):
        values=deepcopy(self.draft);values['name']=values['name'].strip() or 'Meu perfil'
        try:
            cache=ImageCache(self.library.db.path.parent/'images'/'profile')
            for key in ('avatar','banner'):
                if values[key] and values[key]!=self.original[key]:values[key]=cache.store(Path(values[key]).read_bytes())
            if getattr(self,'cropped_avatar',None) is not None:
                from PySide6.QtCore import QBuffer,QIODevice
                values['avatar_original']=cache.store(Path(self.draft['avatar_original']).read_bytes())
                buffer=QBuffer();buffer.open(QIODevice.WriteOnly)
                if not self.cropped_avatar.save(buffer,'PNG'):raise ValueError('Recorte inválido')
                values['avatar']=cache.store(bytes(buffer.data()))
            values['favorites']=values['favorites'][:20];values['planned']=values['planned'][:4]
            with self.library.sql:
                self.library.sql.executemany('INSERT INTO settings VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',
                    [('profile.'+key,json.dumps(value)) for key,value in values.items()])
        except Exception:self.error.setText('Não foi possível salvar o perfil. Confira as imagens e o espaço disponível.');return False
        self.draft=values;self.original=deepcopy(values);self.window.refresh_profile();return True

    def save_and_close(self):
        if self.save():self.finish_close()

    def confirm_close(self):
        if self.draft==self.original:return True
        dialog=QDialog(self);dialog.setWindowTitle('Sair sem salvar?')
        from .dialog_style import prepare_dialog
        prepare_dialog(dialog);layout=QVBoxLayout(dialog);layout.setContentsMargins(24,24,24,24);layout.setSpacing(16)
        layout.addWidget(text('Sair sem salvar?','sectionTitle'));layout.addWidget(text('Você tem alterações no perfil.'))
        row=QHBoxLayout();row.setSpacing(10);row.addWidget(action('Continuar editando',dialog.reject));row.addWidget(action('Descartar alterações',lambda:dialog.done(2)));row.addWidget(action('Salvar e sair',lambda:dialog.done(3),True));layout.addLayout(row)
        choice=dialog.exec()
        return choice==2 or choice==3 and self.save()

    def reject(self):
        if self.closing:return
        if self.confirm_close():self.finish_close()

    def finish_close(self):
        self.closing=True;self.animation.stop();self.animation.setStartValue(1.0);self.animation.setEndValue(0.0);self.animating=True;self.animation.start()

    def closeEvent(self,event):
        event.ignore();self.reject()
