"""Comparação em reais e atribuição/link permanente para a página GG.deals."""
from urllib.parse import urlencode
from PySide6.QtCore import Qt,QUrl,Slot
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QWidget,QHBoxLayout,QVBoxLayout,QLabel,QSizePolicy,QPushButton
from PySide6.QtGui import QFont,QFontMetrics
from .ui_components import text,action,card
from .prices import snapshot,money,selected_quote
from .visual_tokens import SPACE,TYPE
from .locale import datetime_display,date_display


class RefreshPricesButton(QPushButton):
    def __init__(self,window,identities):
        super().__init__('Atualizar preços',window)
        self.window=window;self.identities=tuple(identities)
        self.setObjectName('secondary');self.setAccessibleName('Atualizar preços e descontos')
        self.clicked.connect(self.request_update)
        window.price_queue.state_changed.connect(self.refresh_state)
        self.refresh_state()

    @Slot()
    def request_update(self):
        from .prices import invalidate_prices
        invalidate_prices(self.window.library)
        self.window.price_queue.submit(self.identities)

    @Slot()
    def refresh_state(self):
        queue=self.window.price_queue
        busy=bool(queue.active or queue.pending or queue.timer.isActive())
        self.setEnabled(not busy)
        self.setText('Atualizando preços…' if busy else 'Atualizar preços')


def source_url(library,game):
    value=snapshot(library,game['id'])
    from .prices import platform_problem
    if platform_problem(game):return 'https://gg.deals/br/games/?'+urlencode({'title':game['title']+' '+game.get('platform','')})
    if value.get('url') and selected_quote(library,game['id']).get('state')!='identity_mismatch':return value['url']
    steam=library.sql.execute("SELECT external_id FROM external_identifiers WHERE game_id=? AND provider='steam'",(game['id'],)).fetchone()
    return f'https://gg.deals/br/steam/app/{steam[0]}/' if steam else 'https://gg.deals/br/games/?'+urlencode({'title':game['title']})


def source_link(library,game,label='Ver ofertas'):
    url=source_url(library,game);link=action(label,lambda:QDesktopServices.openUrl(QUrl(url)));link.setObjectName('quiet');link.setToolTip(url);return link


def attribution_link():
    label=QLabel('<a href="https://gg.deals/">Preços: GG.deals</a>');label.setObjectName('ggdealsAttribution');label.setTextFormat(Qt.RichText);label.setTextInteractionFlags(Qt.TextBrowserInteraction);label.setOpenExternalLinks(True);label.setAccessibleName('Preços: GG.deals');return label


def has_steam_id(library,game):
    return library.sql.execute("SELECT 1 FROM external_identifiers WHERE game_id=? AND provider='steam'",(game['id'],)).fetchone() is not None


def display_snapshot(library,game):
    return selected_quote(library,game['id'])


def original_price_hint(offer):
    return ('Preço de referência recomendado pela Steam, informado pelo GG.deals para esta oferta.'
            if offer.get('original_basis')=='steam_recommended'
            else 'Preço regular informado para esta oferta.')


class PriceAmount(QLabel):
    def __init__(self,value):
        super().__init__(value);self.setObjectName('priceValue');self.setFixedHeight(32)
        self.setMinimumWidth(0);self.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Fixed)
    def resizeEvent(self,event):
        super().resizeEvent(event);font=QFont(self.font());size=24
        font.setPixelSize(size)
        while size>16 and QFontMetrics(font).horizontalAdvance(self.text())>self.width():
            size-=1;font.setPixelSize(size)
        self.setStyleSheet('font-size: '+str(size)+'px; font-weight: 600;')


def price_summary(library,game):
    value=display_snapshot(library,game);frame=QWidget();frame.setFixedHeight(132);row=QVBoxLayout(frame);row.setContentsMargins(0,0,0,0);row.setSpacing(SPACE['xxs'])
    current=value.get('lowest');usable=type(current) is int and current>0 and value.get('currency','BRL')=='BRL'
    stale=value.get('state') in ('unavailable','missing_steam_id') and usable
    label=text('Último preço salvo' if stale else 'Preço da API' if value.get('details_state') in ('price_mismatch','identity_mismatch','identity_unconfirmed') else 'Menor preço atual','caption');label.setWordWrap(False);row.addWidget(label)
    prices=QHBoxLayout();prices.setSpacing(8)
    discounted=usable and value.get('original') and value.get('discount')
    if discounted:
        original=text(money(value['original']),'caption');font=original.font();font.setStrikeOut(True);original.setFont(font)
        original.setObjectName('priceOriginal');original.setToolTip(original_price_hint(value.get('selected_offer',{})));prices.addWidget(original)
    amount=PriceAmount(money(current) if usable else '-');prices.addWidget(amount,1)
    row.addLayout(prices)
    if not usable:row.addWidget(text(value.get('message') or ('Preços ainda não consultados.' if has_steam_id(library,game) else 'Sem ID da Steam para consultar ofertas.'),'caption'))
    kind={'retail':'Loja oficial','keyshop':'Keyshop'}.get(value.get('current_kind'))
    if kind and usable:
        shop=value.get('selected_offer',{}).get('shop','')
        label=text(kind+(' · '+shop if shop else ''),'secondary');label.setToolTip(label.text());row.addWidget(label)
    if discounted:
        badge=text('-'+str(value['discount'])+'%','priceDiscount');badge.setAccessibleName(str(value['discount'])+'% de desconto')
        row.addWidget(badge,0,Qt.AlignLeft)
    if usable and not discounted and value.get('details_enabled') and library.setting('prices.offer_details',True):
        reason={'unavailable':'Página pública indisponível. Preço da API preservado.',
            'price_mismatch':'Os preços da API e da página divergem; desconto não confirmado.',
            'identity_mismatch':'A página pública não confirmou a mesma edição ou moeda.',
            'identity_unconfirmed':'A API não informou a página canônica desta edição.'}.get(value.get('details_state'),'Sem preço original confirmado para esta oferta.')
        status={'unavailable':'Consulta indisponível','price_mismatch':'Valores divergentes',
                'identity_mismatch':'Edição não confirmada','identity_unconfirmed':'Edição não confirmada'}.get(value.get('details_state'),'Não informado')
        label=text('Desconto: '+status.lower(),'caption');label.setToolTip(reason);label.setAccessibleDescription(reason);row.addWidget(label)
    historical=value.get('historical')
    if type(historical) is int and historical>0:row.addWidget(text(('Histórico da API: ' if value.get('state')=='offer_unconfirmed' else 'Menor histórico: ')+money(historical),'caption'))
    if not has_steam_id(library,game) and usable:row.addWidget(text('Sem ID da Steam para consulta','caption'))
    row.addStretch()
    if value.get('checked_at'):
        stamp='Última consulta: '+datetime_display(value['checked_at']);frame.setToolTip(stamp);frame.setAccessibleDescription(stamp)
    return frame


def comparison(window,game):
    value=display_snapshot(window.library,game);frame,inside=card();head=QHBoxLayout();head.addWidget(text('Últimos preços consultados' if value.get('state') in ('unavailable','missing_steam_id') else 'Preços atuais','sectionTitle'));head.addStretch();head.addWidget(source_link(window.library,game,'Abrir comparação'));inside.addLayout(head);inside.addWidget(attribution_link(),0,Qt.AlignLeft)
    inside.addWidget(price_summary(window.library,game))
    kinds=[('retail','Lojas oficiais')]
    if window.library.setting('prices.include_keyshops',False):kinds.append(('keyshop','Lojas de chaves'))
    for kind,title in kinds:
        amount=value.get(kind)
        if type(amount) is not int or amount<=0:continue
        row=QHBoxLayout();row.addWidget(text(title,'cardTitle'));row.addStretch();row.addWidget(text(money(amount),'cardTitle'));inside.addLayout(row)
        offers=[offer for offer in value.get('offers',[]) if offer.get('kind')==kind]
        for offer in offers[:8]:
            row=QHBoxLayout();row.addWidget(text(offer['shop']+(' · '+offer['drm'] if offer.get('drm') else ''),'muted'),1)
            link=action(money(offer['cents']),lambda checked=False,url=offer['url']:QDesktopServices.openUrl(QUrl(url)));link.setObjectName('quiet');row.addWidget(link);inside.addLayout(row)
    if value.get('checked_at'):inside.addWidget(text('Consultado em '+datetime_display(value['checked_at'])+' · BRL','caption'))
    if value.get('state')=='unavailable' and value.get('lowest'):inside.addWidget(text(value.get('message') or 'Falha na consulta. Último preço salvo preservado.','muted'))
    inside.addWidget(source_link(window.library,game,'Ver todas as ofertas'),0,Qt.AlignLeft)
    return frame
