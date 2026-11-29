"""Início integrado com execuções, semana, ofertas e memórias locais."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout,QLabel,QSizePolicy
from .design_system import AdaptiveColumns,CardSurface,empty_state,Badge
from .ui_components import text,action,ElidedAction
from .home_components import GameStrip,MemoryCarousel,HomeSectionHeader,HomeOfferRow,LastPlayedBanner
from .home_data import recent_games,week_summary,wish_offers,recent_memories
from .playtime import format_time,total_seconds
from .smooth_scroll import SmoothScrollArea

RECENT_GAME_LIMIT = 10


def in_progress(library):
    """Consulta de status mantida para consumidores; não é histórico de execução."""
    sessions={row['game_id']:dict(row) for row in library.sql.execute("SELECT game_id,MAX(started_at) AS last_played FROM play_sessions GROUP BY game_id")}
    games=[{**game,**sessions.get(game['id'],{}),'seconds':total_seconds(library,game['id'])} for game in library.owned_games() if game['status'] in ('Jogando','Pausado')]
    return sorted(games,key=lambda game:game.get('last_played') or game['created_at'],reverse=True)


def section(title,callback=None,button='Ver tudo'):
    frame=CardSurface();frame.setMinimumWidth(0)
    inside=QVBoxLayout(frame);inside.setContentsMargins(16,16,16,16);inside.setSpacing(14)
    inside.setAlignment(Qt.AlignTop)
    inside.addWidget(HomeSectionHeader(title,callback,button));return frame,inside


def build_home(window):
    outer=window.clear_page(0);scroll=SmoothScrollArea();scroll.setObjectName('homeScroll');scroll.setWidgetResizable(True)
    body=QWidget();layout=QVBoxLayout(body);layout.setContentsMargins(0,0,8,0);layout.setSpacing(20)
    games=window.library.owned_games()
    recent=recent_games(window.library,limit=RECENT_GAME_LIMIT + 1)  # Inclui o destaque.
    if recent:layout.addWidget(LastPlayedBanner(window,recent[0]))
    left,inside=section('Últimos jogos jogados');left.setObjectName('homeRecentSection')
    if len(recent)>1:inside.addWidget(GameStrip(window,recent[1:],header=inside.itemAt(0).widget(),page_scroll=scroll))
    elif recent:inside.addWidget(text('Nenhum outro jogo iniciado.','muted'))
    elif games:inside.addWidget(empty_state('library','Nenhuma execução registrada','Escolha um jogo para começar.',lambda:window.navigate(1),'Abrir biblioteca'))
    else:inside.addWidget(empty_state('library','Biblioteca vazia','Adicione um jogo à biblioteca.',window.add_library_game,'Adicionar jogo'))
    layout.addWidget(left)
    panels=QWidget();panels_row=QHBoxLayout(panels);panels_row.setContentsMargins(0,0,0,0);panels_row.setSpacing(16)
    frame,inside=section('Resumo da semana');frame.setObjectName('homeWeekSummary')
    inside.setSpacing(18)
    summary=week_summary(window.library)
    metrics=QHBoxLayout();metrics.setSpacing(24)
    for title,value in [('Tempo jogado',format_time(summary['seconds'])),('Sessões',str(summary['sessions']))]:
        metric=QVBoxLayout();value_label=text(value,'title');value_label.setObjectName('homeWeekValue');metric.addWidget(value_label);metric.addWidget(text(title,'caption'));metrics.addLayout(metric,1)
    inside.addLayout(metrics)
    from .activity_feed import WeekBars,ActivityFeed
    inside.addWidget(WeekBars(summary));inside.addWidget(text(str(summary['started_games'])+' jogos iniciados','caption'));inside.addStretch()
    frame.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Expanding);panels_row.addWidget(frame,1)
    frame,inside=section('Ofertas',lambda:window.navigate(2),'Explorar desejos');frame.setObjectName('homeWishOffers')
    offers=wish_offers(window.library)
    offer_list=QWidget();offer_list.setObjectName('homeOfferList')
    offer_rows=QVBoxLayout(offer_list);offer_rows.setContentsMargins(0,0,0,0);offer_rows.setSpacing(8)
    for game in offers:
        ambiguous=sum(other['title'].casefold()==game['title'].casefold() for other in offers)>1
        offer_rows.addWidget(HomeOfferRow(window,game,show_platform=ambiguous or game.get('platform') not in ('PC','')))
    if not offers:offer_rows.addWidget(text('Nenhuma oferta válida nos desejos.','muted'))
    inside.addWidget(offer_list)
    inside.addStretch();frame.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Expanding);panels_row.addWidget(frame,1)
    layout.addWidget(panels)
    layout.addWidget(ActivityFeed(window))
    from .session_tracking import pending_reviews
    interrupted=len(pending_reviews(window.library))
    if interrupted:
        from .locale import count_text
        layout.addWidget(action(count_text(interrupted,'sessão para revisar','sessões para revisar'),lambda:window.recover_sessions(automatic=True)))
    layout.addStretch();scroll.setWidget(body);outer.addWidget(scroll)
