"""Atividade do Início derivada das memórias e sessões reais do usuário."""
from datetime import timedelta
from PySide6.QtCore import Qt,QRectF
from PySide6.QtGui import QPainter,QColor
from PySide6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout
from .design_system import CardSurface,Badge,colors
from .ui_components import text,ElidedAction,TwoLineLabel,relative_date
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


class ActivityFeed(CardSurface):
    def __init__(self,window):
        super().__init__();self.setObjectName('homeActivityFeed');layout=QVBoxLayout(self);layout.setContentsMargins(20,20,20,20);layout.setSpacing(16)
        layout.addWidget(text('Atividade recente','sectionTitle'))
        records=recent_memories(window.library)[:24]
        for session in execution_history(window.library,limit=12):
            if session['state']=='finished' and session['duration_seconds']>0:
                records.append({'kind':'session','game_id':session['game_id'],'title':session['game']['title'],
                                'created_at':session['started_at'],'duration':session['duration_seconds'],'id':session['id']})
        from .statistics_periods import instant
        from datetime import datetime,timezone
        def stamp(record):
            try:return instant(record['created_at'])
            except (TypeError,ValueError):return datetime.min.replace(tzinfo=timezone.utc)
        records.sort(key=stamp,reverse=True)
        for record in records[:12]:
            item=QWidget();inside=QVBoxLayout(item);inside.setContentsMargins(0,8,0,8);inside.setSpacing(10)
            row=QHBoxLayout();row.setSpacing(12)
            row.addWidget(Badge('clock' if record['kind']=='session' else 'memories',32))
            title=ElidedAction(record['title'],lambda checked=False,identity=record['game_id']:window.detail(identity));title.setObjectName('activityLink');row.addWidget(title,1)
            row.addWidget(text(relative_date(record['created_at']),'caption'));inside.addLayout(row)
            if record['kind']=='diary':inside.addWidget(TwoLineLabel(record['text']))
            elif record['kind']=='session':inside.addWidget(text('Sessão concluída · '+format_time(record['duration']),'secondary'))
            else:
                artwork=MemoryArtwork(record['path'],record.get('caption') or record['title'],lambda checked=False,r=record:window.show_media(r),memory_cache(window),160)
                artwork.setMaximumWidth(340);inside.addWidget(artwork)
                if record.get('caption'):inside.addWidget(TwoLineLabel(record['caption']))
            layout.addWidget(item)
        if not records:layout.addWidget(text('Nenhuma atividade registrada.','muted'))
