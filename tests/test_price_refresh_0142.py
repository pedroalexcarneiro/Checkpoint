"""Atualização explícita deve substituir cache recente sem desconto confirmado."""
from pathlib import Path
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QWidget,QLabel
from checkpoint.database import Database
from checkpoint.library import Library,now
from checkpoint.price_queue import PriceQueue
from checkpoint.price_view import RefreshPricesButton,price_summary
from checkpoint.prices import needs_update,refresh_prices,selected_quote


def test_refresh_requeries_recent_failed_details_and_renders_confirmed_discount(library,app,monkeypatch):
    identity=library.save_game({'title':'Persona 5 Royal','platform':'PC'})
    with library.sql:library.sql.execute("INSERT INTO external_identifiers VALUES(?,'steam','1687950')",(identity,))
    library.set_setting('prices.auto',False)
    library.set_setting(f'prices.ggdeals.{identity}',{
        'provider':'api','state':'ready','details_state':'unavailable','details_enabled':True,'details_revision':2,
        'currency':'BRL','retail':5990,'current':5990,'config_version':0,'attempted_at':now(),
        'offer_context':{'steam':'1687950','platform':'PC'}})
    assert not needs_update(library,identity)
    requests=[]
    def isolated(operation,database,game_id):
        from checkpoint.integrations.ggdeals import parse_prices
        db=Database(database)
        class Provider:
            def prices(self,identity,url=None):
                requests.append(identity)
                return parse_prices((Path(__file__).parent/'fixtures/ggdeals-persona-offer.html').read_text())
        try:return refresh_prices(Library(db),game_id,Provider())
        finally:db.close()
    monkeypatch.setattr('checkpoint.price_queue.run_isolated',isolated)
    window=QWidget();window.library=library;window.price_queue=PriceQueue(library,window)
    button=RefreshPricesButton(window,[identity]);button.show();button.click()
    assert not button.isEnabled()
    for _ in range(300):
        app.processEvents();QTest.qWait(10)
        if requests and window.price_queue.active is None:break
    assert requests==['1687950'] and button.isEnabled()
    assert not needs_update(library,identity)
    assert selected_quote(library,identity)['discount']==76
    frame=price_summary(library,library.get(identity));frame.resize(220,132);frame.show();app.processEvents()
    assert frame.findChild(QLabel,'priceDiscount').text()=='-76%'
    assert frame.findChild(QLabel,'priceOriginal').text()=='R$ 249,90'
    assert frame.findChild(QLabel,'priceValue').text()=='R$ 59,90'
    frame.close();window.close()


def test_unavailable_discount_has_visible_status_without_hover(library,app):
    identity=library.save_game({'title':'Jogo','platform':'PC'})
    library.set_setting(f'prices.ggdeals.{identity}',{'currency':'BRL','retail':5990,'details_enabled':True,'details_state':'unavailable'})
    frame=price_summary(library,library.get(identity));frame.show();app.processEvents()
    assert any(label.text()=='Desconto: consulta indisponível' for label in frame.findChildren(QLabel))
    frame.close()
