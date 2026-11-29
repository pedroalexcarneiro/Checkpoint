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
