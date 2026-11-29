"""Revisão Qt 0.1.41 com dados sintéticos locais; não consulta contas ou serviços."""
import argparse
import json
import os
import sys
from datetime import datetime,timedelta,timezone
from pathlib import Path
from uuid import uuid4
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from checkpoint.database import Database
from checkpoint.library import Library
from checkpoint.window import MainWindow
from checkpoint.fonts import install_fonts
from checkpoint.transfers import Transfer
from render_ui_review import artwork


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('output',type=Path);args=parser.parse_args()
    root=args.output.resolve();root.mkdir(parents=True,exist_ok=True)
    if (root/'review.sqlite').exists():raise SystemExit('Use uma pasta nova para preservar a evidência anterior.')
    config=root/'screen.json';config.write_text(json.dumps({'screens':[{'name':'review','width':1920,'height':1080,'logicalDpi':96,'logicalBaseDpi':96,'dpr':1}]}))
    # O ':' da letra de unidade do Windows é separador de parâmetros Qt.
    # Carregue a configuração por nome relativo durante a criação do aplicativo.
    previous=Path.cwd()
    try:
        os.chdir(root)
        app=QApplication(['review','-platform','offscreen:configfile=screen.json'])
    finally:os.chdir(previous)
    app.setStyle('Fusion');install_fonts(app)
    db=Database(root/'review.sqlite');lib=Library(db)
    for key in ('artwork.auto','prices.auto'):lib.set_setting(key,False)
    lib.set_setting('appearance.theme','purple');lib.set_setting('profile.name','Perfil de revisão')
    now=datetime.now(timezone.utc);games=[]
    for index in range(8):
        title=f'Jogo de revisão {index+1}'
        paths={kind:artwork(root,index,title,('#366077','#875560','#536d7a','#5c7b68')[index%4],kind,width,height)
               for kind,width,height in [('cover',600,900),('banner',1600,450),('logo',620,150)]}
        identity=lib.save_game({'title':title,'platform':'PC','favorite':index==0,**paths})
        games.append({'id':identity,'title':title,'cover':paths['cover']})
        if index<6:
            start=now-timedelta(hours=index+2)
            with lib.sql:lib.sql.execute("INSERT INTO play_sessions(game_id,started_at,ended_at,duration_seconds,state,pid) VALUES(?,?,?,?, 'finished',?)",(identity,start.isoformat(),(start+timedelta(minutes=30)).isoformat(),1800,100+index))
            lib.add_diary(identity,'Anotação sintética de revisão para conferir composição, leitura e alinhamento.')
            lib.add_media(identity,paths['banner'],'Captura sintética de revisão')
        else:
            with lib.sql:
                lib.sql.execute('INSERT INTO wishlist(game_id) VALUES(?)',(identity,))
                lib.sql.execute("INSERT INTO external_identifiers VALUES(?,'steam',?)",(identity,str(identity)))
            lib.set_setting(f'prices.ggdeals.{identity}',{'currency':'BRL','state':'ready','retail':2990,'historical':1990,'checked_at':now.isoformat(),
                'offer_context':{'platform':'PC','steam':str(identity)},'offers':[{'kind':'retail','shop':'Loja de fixture','cents':2990,'original':5990,'url':'https://gg.deals/br/redirect/fixture/'}]})
    lib.set_setting('profile.banner',lib.get(games[0]['id'])['banner']);lib.set_setting('profile.bio','Bio de revisão visual, com até 200 caracteres.')
    lib.set_setting('profile.favorite',{**games[0],'note':'Nota de revisão do jogo favorito.'})
    lib.set_setting('profile.favorites',games[:4]);lib.set_setting('profile.planned',games[4:8])
    with lib.sql:
        emulator=lib.sql.execute('INSERT INTO emulators(name,executable) VALUES(?,?)',('Executável de revisão',sys.executable)).lastrowid
        lib.sql.execute('INSERT INTO emulator_profiles(emulator_id,platform,arguments_json,extensions) VALUES(?,?,?,?)',(emulator,'Nintendo DS','["{rom}"]','.nds'))
    window=MainWindow(lib);window.show();manifest=[]
    def settle():
        for _ in range(12):app.processEvents()
        elapsed=0
        while any(cache.pending for cache in (window.gallery.art_cache,window.game_list.art_cache,window.sidebar_library.cache)) and elapsed<3000:
            QTest.qWait(10);elapsed+=10
        QTest.qWait(100)
    def capture(name):
        settle();path=root/(name+'.png');assert window.grab().save(str(path))
        manifest.append({'file':path.name,'fixtures':True,'qt_platform':app.platformName(),'size':list(window.size().toTuple()),'data_personal':False})
    for width,height in ((1000,700),(1280,800),(1920,1080)):
        window.resize(width,height)
        for page,name in ((0,'inicio'),(1,'biblioteca'),(2,'desejos'),(3,'memorias'),(4,'estatisticas')):
            window.navigate(page);capture(f'{name}-{width}x{height}')
        window.navigate(0);window.open_profile();QTest.qWait(450);capture(f'perfil-{width}x{height}')
        panel=window.profile_panel;panel.animation.stop();panel.finish_close();QTest.qWait(450)
    window.resize(1280,800)
    for index in range(3):
        identity=uuid4().hex
        window.download_manager.tasks[identity]=Transfer(identity,index+1,games[0]['id'],f'fixture-{index}.nds','Download de revisão '+str(index+1),status='completed',outcome={'download_state':'downloaded','local_path':str(root/f'fixture-{index}.nds'),'message':'Mensagem de detalhe da fixture.'})
    window.navigate(5)
    for index,name in ((2,'downloads'),(3,'dados-backup'),(4,'emuladores'),(5,'lixeira')):
        window.settings_tabs.setCurrentIndex(index);capture(name)
    window.download_manager.tasks.clear();window.close();app.processEvents()
    assert lib.sql.execute('PRAGMA integrity_check').fetchone()[0]=='ok';db.close()
    (root/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':main()
