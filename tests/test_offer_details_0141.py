from checkpoint.price_enrichment import OfferDetailsProvider


def test_steam_redirect_resolves_details_without_title_search():
    class Api:
        def prices(self,identity,url=None):
            return {'currency':'BRL','url':'https://gg.deals/br/steam/app/1687950/', 'retail':5990,'current':5990}
    class Public:
        def prices(self,identity,url=None):
            assert identity=='1687950' and url is None
            return {'currency':'BRL','url':'https://gg.deals/br/game/persona-5-royal/', 'retail':5990,
                    'offers':[{'game_slug':'persona-5-royal','kind':'retail','cents':5990,'original':24990,
                               'shop':'Loja','url':'https://gg.deals/br/redirect/shop/'}]}
    result=OfferDetailsProvider(Api(),Public()).prices('1687950')
    assert result['details_state']=='verified'
    assert result['offers'][0]['original']==24990
    assert result['current']==5990


def test_unrelated_redirect_cannot_confirm_details():
    class Api:
        def prices(self,identity,url=None):
            return {'currency':'BRL','url':'https://gg.deals/br/steam/app/620/','retail':5990}
    class Public:
        def prices(self,*args,**kwargs):raise AssertionError('Outra edição')
    assert OfferDetailsProvider(Api(),Public()).prices('1687950')['details_state']=='identity_unconfirmed'


def test_platform_choices_only_include_existing_wishes():
    from checkpoint.wish_platforms import options,selected
    games=[{'platform':'PC'},{'platform':'Nintendo Switch'}]
    assert options(games)==[('Todas','all'),('PC','pc'),('Switch','switch')]
    assert selected(games,'switch')==[games[1]]


def test_collection_popup_separates_selection_and_management(app):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QLineEdit,QListWidget,QPushButton
    from checkpoint.collection_selector import CollectionSelector
    selector=CollectionSelector()
    for caption,key in [('Todos os jogos',None),('Pokémon','pokemon'),('Criar lista','create'),('Gerenciar listas','manage')]:
        selector.addItem(caption,key)
    received=[];selector.activated.connect(lambda index:received.append(selector.itemData(index)))
    selector.show();selector.showPopup();app.processEvents()
    popup=selector._collection_popup
    choices=popup.findChild(QListWidget)
    assert choices.count()==2
    popup.findChild(QLineEdit).setText('poké')
    assert choices.item(0).isHidden() and not choices.item(1).isHidden()
    choices.itemClicked.emit(choices.item(1))
    assert selector.currentData()=='pokemon' and received==['pokemon']
    selector.showPopup();app.processEvents()
    popup=selector._collection_popup
    next(button for button in popup.findChildren(QPushButton) if button.text()=='Criar coleção').click()
    assert received[-1]=='create'
    selector.close()


def test_old_api_discount_refresh_does_not_retry_failed_requests_forever(library):
    from checkpoint.prices import needs_update
    from checkpoint.library import now
    identity=library.save_game({'title':'Jogo'})
    quote={'provider':'api','state':'ready','attempted_at':now(),'currency':'BRL','retail':5990}
    library.set_setting(f'prices.ggdeals.{identity}',quote)
    assert needs_update(library,identity)
    library.set_setting(f'prices.ggdeals.{identity}',{**quote,'state':'unavailable'})
    assert not needs_update(library,identity)


def test_public_price_reference_uses_current_ggdeals_markup():
    from pathlib import Path
    from checkpoint.integrations.ggdeals import parse_prices
    value=parse_prices((Path(__file__).parent/'fixtures'/'ggdeals-persona-offer.html').read_text(encoding='utf-8'))
    offer=value['offers'][0]
    assert (offer['cents'],offer['original'],offer['discount'])==(5990,24990,76)
    assert offer['original_basis']=='steam_recommended'


def test_real_reference_survives_api_enrichment_and_renders_beside_current(library,app):
    from pathlib import Path
    from PySide6.QtWidgets import QLabel
    from checkpoint.integrations.ggdeals import GgDealsProvider
    from checkpoint.prices import refresh_prices,selected_quote
    from checkpoint.price_view import price_summary
    identity=library.save_game({'title':'Persona 5 Royal','platform':'PC'})
    with library.sql:library.sql.execute("INSERT INTO external_identifiers VALUES(?,'steam','1687950')",(identity,))
    class Api:
        def prices(self,*args,**kwargs):
            return {'provider':'api','currency':'BRL','current':5990,'retail':5990,'historical':3770,'url':'https://gg.deals/br/steam/app/1687950/'}
    html=(Path(__file__).parent/'fixtures'/'ggdeals-persona-offer.html').read_text(encoding='utf-8')
    provider=OfferDetailsProvider(Api(),GgDealsProvider(fetch=lambda url:html))
    refresh_prices(library,identity,provider)
    value=selected_quote(library,identity)
    assert (value['current'],value['original'],value['discount'],value['historical'])==(5990,24990,76,3770)
    frame=price_summary(library,library.get(identity));frame.resize(220,132);frame.show();app.processEvents()
    original=frame.findChild(QLabel,'priceOriginal');current=frame.findChild(QLabel,'priceValue')
    assert original.text()=='R$ 249,90' and original.font().strikeOut()
    assert current.text()=='R$ 59,90' and original.geometry().center().y()==current.geometry().center().y()
    assert frame.findChild(QLabel,'priceDiscount').text()=='-76%'
    assert 'Steam' in original.toolTip()
    assert any(label.text()=='Menor histórico: R$ 37,70' for label in frame.findChildren(QLabel))
    frame.close()


def test_parser_revision_rechecks_old_successful_api_cache_once(library):
    from checkpoint.prices import needs_update
    from checkpoint.library import now
    identity=library.save_game({'title':'Persona 5 Royal'})
    for provider in ('api',None):
        value={'provider':provider,'state':'ready','details_enabled':True,'attempted_at':now(),'currency':'BRL','retail':5990}
        library.set_setting(f'prices.ggdeals.{identity}',value);assert needs_update(library,identity)
        library.set_setting(f'prices.ggdeals.{identity}',{**value,'details_revision':2});assert not needs_update(library,identity)
