"""Atividade do Início derivada das memórias e sessões reais do usuário."""
from datetime import timedelta
from PySide6.QtCore import Qt,QRectF
from PySide6.QtGui import QPainter,QColor
from PySide6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout
from .design_system import CardSurface,Badge,colors
from .ui_components import text,action,ElidedAction,TwoLineLabel,relative_date
from .home_data import recent_memories,execution_history
from .playtime import format_time
from .memory_artwork import memory_cache,MemoryArtwork


class WeekBars(QWidget):
    def __init__(self,summary):
        super().__init__();self.setFixedHeight(92)
        first=summary['dates'][0]
        self.values=[(first+timedelta(days=i),summary['daily'].get((first+timedelta(days=i)).isoformat(),0)) for i in range(7)]
        self.setAccessibleName('Tempo jogado nos dias da semana')
        self.setToolTip('\n'.join(day.strftime('%d/%m')+': '+format_time(seconds) for day,seconds in self.values))

    def paintEvent(self,event):
        painter=QPainter(self);painter.setRenderHint(QPainter.Antialiasing)
        maximum=max(1,max(value for _,value in self.values));step=self.width()/7
        for index,(day,value) in enumerate(self.values):
            height=max(3,value/maximum*58);width=min(30,step*.5);x=step*index+(step-width)/2
            painter.setPen(Qt.NoPen);painter.setBrush(QColor(colors()['accent'] if value else colors()['border_subtle']))
            painter.drawRoundedRect(QRectF(x,64-height,width,height),4,4)
            painter.setPen(QColor(colors()['muted']));painter.drawText(QRectF(step*index,70,step,20),Qt.AlignCenter,('S','T','Q','Q','S','S','D')[day.weekday()])


class FeedImage(MemoryArtwork):
    def resizeEvent(self,event):
        super().resizeEvent(event)
        height=max(160,min(400,round(self.width()/1.9)))
        if self.height()!=height:self.setFixedHeight(height)


class ActivityFeed(QWidget):
    """Publicações de memórias e sessões compactas na coluna de contexto."""
    def __init__(self,window):
        super().__init__();self.setObjectName('homeActivityFeed')
        from .design_system import AdaptiveColumns
        from .profile_dialog import avatar_icon
        from PySide6.QtWidgets import QLabel,QSizePolicy
        from .home_components import HomeSectionHeader
        layout=QVBoxLayout(self);layout.setContentsMargins(0,8,0,0);layout.setSpacing(16)
        layout.addWidget(HomeSectionHeader('Sua atividade',None,''))
        stream=QWidget();posts=QVBoxLayout(stream);posts.setContentsMargins(0,0,0,0);posts.setSpacing(14)
        records=recent_memories(window.library)[:8]
        name=window.library.setting('profile.name','Meu perfil')
        photo=avatar_icon(window.library.setting('profile.avatar',''),34)
        for record in records:
            post=CardSurface();post.setObjectName('feedPost');inside=QVBoxLayout(post)
            inside.setContentsMargins(18,16,18,14);inside.setSpacing(12)
            head=QHBoxLayout();head.setSpacing(10)
            avatar=QLabel();avatar.setFixedSize(34,34)
            if not photo.isNull():avatar.setPixmap(photo.pixmap(34,34))
            else:
                avatar.setText(name[:1].upper());avatar.setAlignment(Qt.AlignCenter)
                avatar.setStyleSheet('background: '+colors()['selected']+'; border-radius: 17px;')
            head.addWidget(avatar)
            who=QVBoxLayout();who.setSpacing(2);who.addWidget(text(name,'cardTitle'))
            who.addWidget(text('Escreveu no diário' if record['kind']=='diary' else 'Guardou uma memória','caption'))
            head.addLayout(who,1);head.addWidget(text(relative_date(record['created_at']),'caption'));inside.addLayout(head)
            game=ElidedAction(record['title'],lambda checked=False,identity=record['game_id']:window.detail(identity))
            game.setObjectName('activityLink');inside.addWidget(game)
            if record['kind']=='diary':
                inside.addWidget(TwoLineLabel(record['text']))
            else:
                art=FeedImage(record['path'],record.get('caption') or record['title'],
                              lambda checked=False,r=record:window.show_media(r),memory_cache(window),240)
                art.setObjectName('feedImage');inside.addWidget(art)
                if record.get('caption'):inside.addWidget(TwoLineLabel(record['caption']))
            foot=QHBoxLayout();foot.addWidget(text('Diário de jogo' if record['kind']=='diary' else 'Memória','caption'));foot.addStretch()
            from .home_components import open_memory
            link=action('Abrir anotação' if record['kind']=='diary' else 'Abrir memória',
                              lambda checked=False,r=record:open_memory(window,r))
            link.setObjectName('quiet');foot.addWidget(link);inside.addLayout(foot);posts.addWidget(post)
        if not records:
            from .design_system import empty_state
            posts.addWidget(empty_state('memories','Nenhuma memória registrada','',lambda:window.navigate(3),'Abrir memórias'))
        posts.addStretch()
        context=CardSurface();context.setObjectName('feedSessions');context.setMinimumWidth(0)
        sessions=QVBoxLayout(context);sessions.setContentsMargins(18,18,18,18);sessions.setSpacing(14)
        sessions.addWidget(text('Últimas sessões','sectionTitle'))
        rows=[s for s in execution_history(window.library,limit=12) if s['state']=='finished' and s['duration_seconds']>0][:5]
        for session in rows:
            row=QHBoxLayout();row.setSpacing(10)
            game=session['game'];cover=MemoryArtwork(game.get('cover') or '',game['title'],
                lambda checked=False,identity=game['id']:window.detail(identity),memory_cache(window),60)
            cover.setFixedWidth(40);row.addWidget(cover)
            words=QVBoxLayout();words.setSpacing(3)
            title=ElidedAction(game['title'],lambda checked=False,identity=game['id']:window.detail(identity));title.setObjectName('activityLink');words.addWidget(title)
            words.addWidget(text(format_time(session['duration_seconds'])+' · '+relative_date(session['started_at']),'caption'))
            row.addLayout(words,1);sessions.addLayout(row)
        if not rows:sessions.addWidget(text('Nenhuma sessão concluída.','muted'))
        sessions.addWidget(ElidedAction('Abrir memórias',lambda:window.navigate(3)))
        columns=AdaptiveColumns(stream,context,ratio=(19,10),breakpoint=800)
        columns.setObjectName('feedColumns');layout.addWidget(columns)
        self.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Maximum)
