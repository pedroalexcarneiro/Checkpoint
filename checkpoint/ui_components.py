from .library import display_status
from PySide6.QtCore import Qt, QSize, QSizeF, QRectF, QPointF,QRect
from PySide6.QtGui import QPixmap, QPainter, QColor, QLinearGradient, QFont, QIcon, QPen, QPolygonF, QRegion, QPainterPath
from .visual_tokens import SPACE,TYPE,RADIUS
from .playtime import format_time
from .cover_art import CoverArtwork,paint_art,cover_pixmap
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QFrame, QTabWidget, QSizePolicy,QTabBar,QApplication


def text(value, kind=None):
    label = QLabel(str(value)); label.setWordWrap(True); label.setTextFormat(Qt.PlainText)
    if kind: label.setObjectName(kind)
    return label


class TwoLineLabel(QLabel):
    """Resumo legível no feed; texto completo permanece na dica e na ficha."""
    def __init__(self,value,parent=None):
        super().__init__(parent);self.full_text=value;self.setObjectName('muted')
        self.setTextFormat(Qt.PlainText);self.setAlignment(Qt.AlignTop);self.setToolTip(value);self.setFixedHeight(36)
    def resizeEvent(self,event):
        super().resizeEvent(event);metrics=self.fontMetrics();words=self.full_text.split();line=''
        while words and metrics.horizontalAdvance((line+' '+words[0]).strip())<=self.width():line=(line+' '+words.pop(0)).strip()
        self.setText(line+('\n'+metrics.elidedText(' '.join(words),Qt.ElideRight,self.width()) if words else ''))


class FullTextLabel(QLabel):
    """Altura mínima acompanha a largura real; não corta instruções de estado vazio."""
    def __init__(self,value,parent=None):
        super().__init__(value,parent);self.setWordWrap(True);self.setTextFormat(Qt.PlainText)
        self.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Minimum)
    def resizeEvent(self,event):
        super().resizeEvent(event)
        needed=self.fontMetrics().boundingRect(QRect(0,0,max(1,self.width()),10000),Qt.TextWordWrap,self.text()).height()+2
        if self.minimumHeight()!=needed:self.setMinimumHeight(needed)


def action(title, callback, primary=False):
    symbols={'←':('back','Voltar'),'…':('more','Mais opções'),'⋯':('more','Mais opções'),'×':('close','Fechar')}
    symbol=symbols.get(title)
    caption='' if symbol else title[2:] if title.startswith('+ ') else title
    button = QPushButton(caption); button.clicked.connect(callback)
    if symbol or title.startswith('+ '):
        from .theme import get_theme
        from PySide6.QtWidgets import QApplication
        palette=get_theme(QApplication.instance().property('checkpointTheme')).colors
        color=palette['on_accent' if primary else 'text'];name=symbol[0] if symbol else 'plus'
        icon=QIcon(nav_icon(name,color,20))
        icon.addPixmap(nav_icon(name,palette['disabled'],20).pixmap(20,20),QIcon.Disabled)
        button.setIcon(icon);button.setIconSize(QSize(20,20))
        if symbol:button.setAccessibleName(symbol[1])
    button.setProperty('variant','primary' if primary else 'secondary')
    button.setSizePolicy(QSizePolicy.Maximum,QSizePolicy.Fixed);button.setMinimumHeight(40)
    if primary: button.setObjectName('primary')
    return button


class ElidedAction(QPushButton):
    def __init__(self,title,callback,parent=None):
        super().__init__(parent);self.full_title=title;self.setToolTip(title);self.setAccessibleName(title)
        self.setMinimumWidth(0);self.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Fixed)
        self.setMinimumHeight(32);self.clicked.connect(callback)
    def resizeEvent(self,event):
        super().resizeEvent(event)
        self.setText(self.fontMetrics().elidedText(self.full_title,Qt.ElideRight,max(0,self.width()-8)))


class ElidedLabel(QLabel):
    def __init__(self,value,kind=None):
        super().__init__(value);self.full_text=value;self.setTextFormat(Qt.PlainText)
        self.setWordWrap(False);self.setMinimumWidth(0);self.setToolTip(value);self.setAccessibleName(value)
        self.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Fixed)
        if kind:self.setObjectName(kind)
    def resizeEvent(self,event):
        super().resizeEvent(event)
        self.setText(self.fontMetrics().elidedText(self.full_text,Qt.ElideRight,max(0,self.width())))


def card():
    from .design_system import CardSurface
    from .visual_tokens import SPACE
    frame = CardSurface()
    layout = QVBoxLayout(frame); layout.setContentsMargins(*([SPACE['lg']]*4)); layout.setSpacing(SPACE['sm'])
    return frame, layout


def nav_icon(name,color,size=24):
    from .icons import lucide_icon
    return lucide_icon(name,color,size)


class Hero(QWidget):
    def __init__(self, game, theme, parent=None):
        super().__init__(parent); self.game = game; self.theme = theme
        self.detail_mode=False
        self.banner = QPixmap(game.get('banner') or '')
        self.logo = QPixmap(game.get('logo') or '')
        if not self.logo.isNull() and self.logo.hasAlphaChannel():
            bounds=QRegion(self.logo.mask()).boundingRect()
            if not bounds.isEmpty():self.logo=self.logo.copy(bounds)
        self.setObjectName('gameHero');self._hero_height=0
        self.content = QVBoxLayout(self);self.content.setContentsMargins(SPACE['xl'],SPACE['md'],SPACE['xl'],SPACE['lg'])
        self.content.addStretch()

    def set_theme(self, theme):self.theme = theme;self.update()

    def hasHeightForWidth(self):return True

    def heightForWidth(self,width):
        if not self.banner.isNull():
            from math import ceil
            return max(1,ceil(width*self.banner.height()/self.banner.width()))
        return 200 if self.detail_mode and getattr(self,'compact',False) else 240 if self.detail_mode else 300

    def resizeEvent(self,event):
        super().resizeEvent(event)
        height=self.heightForWidth(event.size().width())
        if height!=self._hero_height:
            self._hero_height=height;self.setFixedHeight(height);self.updateGeometry()
        self.content.setGeometry(self.rect())

    def banner_target(self):
        if self.banner.isNull():return QRectF()
        size=QSizeF(self.banner.size()).scaled(QSizeF(self.size()),Qt.KeepAspectRatio)
        return QRectF((self.width()-size.width())/2,(self.height()-size.height())/2,size.width(),size.height())

    def banner_rect(self):return self.banner_target().toAlignedRect()

    def paintEvent(self, event):
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing)
        rect=self.rect();clip=QPainterPath();clip.addRoundedRect(QRectF(rect),RADIUS['card'],RADIUS['card']);p.setClipPath(clip)
        p.fillRect(rect,QColor(self.theme.colors['elevated']))
        if not self.banner.isNull():
            target=self.banner_target()
            image_left=target.left()
            p.setRenderHint(QPainter.SmoothPixmapTransform)
            p.drawPixmap(target,self.banner,QRectF(self.banner.rect()))
            if image_left>0:
                edge=QLinearGradient(image_left,0,image_left+100,0)
                edge.setColorAt(0,QColor('#15191e'));edge.setColorAt(1,QColor(21,25,30,0))
                p.fillRect(QRectF(image_left,0,100,self.height()),edge)
        shade=QLinearGradient(0,0,self.width()*.7,0)
        shade.setColorAt(0,QColor(9,12,17,245));shade.setColorAt(.65,QColor(9,12,17,185));shade.setColorAt(1,QColor(9,12,17,0));p.fillRect(rect,shade)
        x=SPACE['xl'];top=64 if self.detail_mode else 56
        if not self.detail_mode:
            font=QFont('Segoe UI');font.setPixelSize(TYPE['caption']);font.setWeight(QFont.DemiBold);p.setFont(font);p.setPen(QColor('#e4edf2'))
            p.drawText(QRectF(x,20,self.width()-2*x,20),Qt.AlignVCenter,' · '.join(filter(None,(self.game.get('platform'),display_status(self.game.get('status'))))))
        identity_height=min(100,max(60,self.height()*.34))
        if not self.logo.isNull():
            logo=self.logo.scaled(min(300 if self.detail_mode else 245,self.width()-52),round(identity_height),Qt.KeepAspectRatio,Qt.SmoothTransformation)
            p.drawPixmap(x,top,logo)
        elif not (self.detail_mode and getattr(self,'compact',False)):
            p.setPen(QColor('#ffffff'));font=QFont('Segoe UI');font.setPixelSize(TYPE['display']);font.setWeight(QFont.DemiBold);p.setFont(font)
            p.drawText(QRectF(x,top,min(self.width()-52,360),identity_height),Qt.AlignLeft|Qt.AlignVCenter|Qt.TextWordWrap,self.game['title'])
        p.end()


class GameTile(CoverArtwork):
    """Mesmo desenho e posições em todos os DPI; sem layout dentro do botão."""
    def __init__(self, game, callback, width=148, parent=None):
        super().__init__(parent);self.setObjectName('gameTile');self.setFixedWidth(width)
        self.game=game;self.callback=callback;self.game_id=game['id'];self.pixmap=cover_pixmap(game)
        self.set_tile_width(width)
        self.setAccessibleName(game['title']);self.setAccessibleDescription(game.get('status') or '');self.setToolTip(game['title'])
        self.clicked.connect(self.open_game)

    def set_tile_width(self,width):
        self.setFixedWidth(width);self.art_height=round(width*1.5);self.setFixedHeight(self.art_height+48)

    def paintEvent(self,event):
        from .theme import get_theme
        from PySide6.QtWidgets import QApplication
        colors=get_theme(QApplication.instance().property('checkpointTheme')).colors
        p=QPainter(self);p.setRenderHint(QPainter.Antialiasing)
        art=QRectF(0,0,self.width(),self.art_height)
        paint_art(p,art,self.pixmap,self.game['title'],colors,self.hasFocus() or self.underMouse(),fill=True)
        font=QFont('Segoe UI');font.setPixelSize(14);font.setWeight(QFont.DemiBold);p.setFont(font);p.setPen(QColor(colors['text']))
        p.drawText(QRectF(0,self.art_height+5,self.width(),20),Qt.AlignVCenter,p.fontMetrics().elidedText(self.game['title'],Qt.ElideRight,self.width()))
        font.setPixelSize(12);font.setWeight(QFont.Normal);p.setFont(font);p.setPen(QColor(colors['muted']))
        p.drawText(QRectF(0,self.art_height+25,self.width(),18),Qt.AlignVCenter,' · '.join(filter(None,[display_status(self.game.get('status')),format_time(self.game['seconds']) if self.game.get('seconds') else ''])))
        if self.hasFocus():p.setPen(QPen(QColor(colors['accent']),1));p.setBrush(Qt.NoBrush);p.drawRoundedRect(self.rect().adjusted(1,1,-1,-1),RADIUS['card'],RADIUS['card'])
        p.end()

    def open_game(self):self.callback(self.game_id)


class ClickTabBar(QTabBar):
    """Seleciona ao completar um clique, sem trocar abas por arrasto ou roda."""
    def __init__(self,parent=None):
        super().__init__(parent);self.setDrawBase(False);self.press_position=None;self.dragged=False
    def mousePressEvent(self,event):
        if event.button()==Qt.LeftButton:
            self.press_position=event.position().toPoint();self.dragged=False;event.accept()
        else:super().mousePressEvent(event)
    def mouseMoveEvent(self,event):
        if self.press_position is not None:
            self.dragged|=(event.position().toPoint()-self.press_position).manhattanLength()>=QApplication.startDragDistance()
            event.accept()
        else:super().mouseMoveEvent(event)
    def mouseReleaseEvent(self,event):
        if event.button()==Qt.LeftButton and self.press_position is not None:
            position=event.position().toPoint();index=self.tabAt(position)
            moved=(position-self.press_position).manhattanLength()>=QApplication.startDragDistance()
            if not self.dragged and not moved and index>=0 and index==self.tabAt(self.press_position) and self.isTabEnabled(index):
                self.setCurrentIndex(index);self.setFocus(Qt.MouseFocusReason)
            self.press_position=None;event.accept()
        else:super().mouseReleaseEvent(event)
    def wheelEvent(self,event):event.ignore()


class CurrentPageTabs(QTabWidget):
    """Mede só a aba ativa, sem reentrar no cálculo de geometria do Qt."""
    def __init__(self,parent=None):
        self._measuring=False;self._last_hint=QSize(320,200)
        super().__init__(parent);self.setTabBar(ClickTabBar(self));self.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Maximum)
        self.currentChanged.connect(self.page_changed)

    def _page_hint(self,width):
        # No Windows, o layout pode pedir sizeHint novamente enquanto calcula
        # heightForWidth. Nunca chamar outro virtual Qt durante essa reentrada.
        if self._measuring:return QSize(self._last_hint)
        self._measuring=True
        try:
            page=self.currentWidget();bar=self.tabBar().sizeHint()
            if page is None:return QSize(max(0,bar.width()),max(0,bar.height()))
            layout=page.layout()
            hint=layout.sizeHint() if layout is not None else page.sizeHint()
            height=(layout.heightForWidth(max(1,width)) if layout is not None and layout.hasHeightForWidth()
                    else hint.height())
            result=QSize(max(0,hint.width(),bar.width()),max(0,height)+max(0,bar.height())+8)
            self._last_hint=QSize(result)
            return result
        finally:self._measuring=False

    def sizeHint(self):return self._page_hint(max(1,self.width()))

    def minimumSizeHint(self):return QSize(0,self._page_hint(max(1,self.width())).height())

    def hasHeightForWidth(self):return True

    def resizeEvent(self,event):
        super().resizeEvent(event)
        if event.oldSize().width()!=event.size().width():self.updateGeometry()

    def heightForWidth(self,width):return self._page_hint(max(1,width)).height()

    def page_changed(self,index):self.updateGeometry()


def service_icon(provider):
    """Marcas de serviços preservadas: Steam usa steam.ico, nunca as iniciais ST do mockup. Lucide só em ações/navegação."""
    pixmap=QPixmap(48,48);pixmap.fill(Qt.transparent)
    p=QPainter(pixmap);p.setRenderHint(QPainter.Antialiasing);p.setPen(Qt.NoPen)
    backgrounds={'Steam':'#152b49','Google Drive':'#202933','SteamGridDB':'#204659','RAWG':'#191b20'}
    p.setBrush(QColor(backgrounds.get(provider,'#25323c')));p.drawRoundedRect(QRectF(0,0,48,48),10,10)
    if provider in ('Steam','Google Drive'):
        from pathlib import Path
        source=Path(__file__).resolve().parent/'assets'/'services'/('steam.ico' if provider=='Steam' else 'google-drive.png')
        official=QIcon(str(source)).pixmap(QSize(48,48),1.0).scaled(32,32,Qt.KeepAspectRatio,Qt.SmoothTransformation) if provider=='Steam' else QPixmap(str(source)).scaled(36,36,Qt.KeepAspectRatio,Qt.SmoothTransformation)
        official.setDevicePixelRatio(1)
        # Centro de massa dos pixels claros da marca: compensação óptica medida no raster de 32px.
        dx,dy=(2,-1) if provider=='Steam' else (0,0)
        p.drawPixmap((48-official.width())//2+dx,(48-official.height())//2+dy,official)
    else:
        p.setPen(QColor('#ffffff'));font=QFont('Segoe UI');font.setPixelSize(16 if provider=='SteamGridDB' else 20);font.setWeight(QFont.Bold);p.setFont(font)
        p.drawText(QRectF(0,0,48,48),Qt.AlignCenter,'SG' if provider=='SteamGridDB' else 'R')
    p.end();return pixmap


class ResponsiveToolbar(QWidget):
    """Filtros ao lado das abas; segunda linha quando a janela é estreita."""
    def __init__(self,left,right,parent=None):
        super().__init__(parent)
        from PySide6.QtWidgets import QBoxLayout,QLayout
        self.left=left;self.right=right;self.row=QBoxLayout(QBoxLayout.LeftToRight,self)
        self.row.setContentsMargins(0,0,0,0);self.row.setSpacing(10);self.row.setSizeConstraint(QLayout.SetNoConstraint)
        self.row.addWidget(left,0,Qt.AlignLeft);self.row.addStretch();self.row.addWidget(right,0,Qt.AlignRight)
        self.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Fixed)
    def minimumSizeHint(self):return QSize(0,self.sizeHint().height())
    def resizeEvent(self,event):
        from PySide6.QtWidgets import QBoxLayout
        width=self.left.sizeHint().width()+self.right.sizeHint().width()+20
        direction=QBoxLayout.LeftToRight if self.width()>=width else QBoxLayout.TopToBottom
        if self.row.direction()!=direction:
            self.row.setDirection(direction)
            self.row.setStretch(1,1 if direction==QBoxLayout.LeftToRight else 0)
            self.row.setAlignment(self.right,Qt.AlignRight if direction==QBoxLayout.LeftToRight else Qt.AlignLeft)
            self.updateGeometry()
        super().resizeEvent(event)


def relative_date(value):
    from datetime import datetime,timezone
    try:
        date=datetime.fromisoformat(value.replace('Z','+00:00'))
        if date.tzinfo is None:date=date.replace(tzinfo=timezone.utc)
        seconds=max(0,(datetime.now(timezone.utc)-date).total_seconds())
        if seconds<60:return 'agora'
        if seconds<3600:return f'há {int(seconds//60)} min'
        if seconds<86400:return f'há {int(seconds//3600)} h'
        if seconds<172800:return 'ontem'
        return date.strftime('%d/%m/%Y')
    except (ValueError,AttributeError):return str(value or '')[:10]


class ProfileButton(QPushButton):
    def __init__(self,title,callback,parent=None):
        super().__init__(title,parent);self.clicked.connect(callback)
    def paintEvent(self,event):
        super().paintEvent(event)
