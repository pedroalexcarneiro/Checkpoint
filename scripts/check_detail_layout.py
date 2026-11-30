"""Abre fichas e troca abas em loop Qt real, apenas com dados sintéticos isolados."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--platform',choices=('windows','offscreen'),default='offscreen')
    args=parser.parse_args()
    if args.platform=='windows' and sys.platform!='win32':parser.error('Backend Windows exige Windows real.')
    root=args.directory.resolve()
    if root.exists():parser.error('Use diretório novo; dados existentes são preservados.')
    root.mkdir(parents=True)
    os.environ['QT_QPA_PLATFORM']=args.platform
    from PySide6.QtCore import QTimer,Qt
    from PySide6.QtWidgets import QApplication
    from checkpoint.database import Database
    from checkpoint.library import Library
    from checkpoint.window import MainWindow
    app=QApplication([]);app.setStyle('Fusion');app.setQuitOnLastWindowClosed(False)
    from checkpoint.fonts import install_fonts
    install_fonts(app)
    db=Database(root/'review.sqlite');library=Library(db)
    for key in ('artwork.auto','prices.auto'):library.set_setting(key,False)
    identities=[]
    for name in ('The Legend of Zelda: Ocarina of Time','Outra ficha de revisão'):
        identity=library.save_game({'title':name,'platform':'Nintendo 64','description':'Descrição longa de teste. '*400})
        identities.append(identity)
        for index in range(12):library.add_diary(identity,f'Anotação de teste {index}. '+'Texto com quebra de linha. '*40)
    window=MainWindow(library);window.show()
    steps=[(size,identity,tab) for size in ((1000,700),(1280,800),(1700,950)) for identity in identities for tab in range(4)]
    report={'fixtures':True,'qt_platform':app.platformName(),'scale_factor':os.environ.get('QT_SCALE_FACTOR','1'),'steps':0,'maximum_hint':0}
    errors=[]
    def finish():
        try:
            assert library.sql.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
            report['sqlite']='ok';report['errors']=errors
            (root/'detail-layout.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            window.close();app.exit(1 if errors else 0)
        except Exception:traceback.print_exc();app.exit(2)
    def advance():
        try:
            if not steps:finish();return
            size,identity,tab=steps.pop(0)
            window.resize(*size)
            if tab==0:
                window.navigate(0)
                index=next(window.sidebar_library.model.index(row,0) for row in range(window.sidebar_library.model.rowCount())
                           if window.sidebar_library.model.index(row,0).data(Qt.UserRole)==identity)
                window.sidebar_library.games.clicked.emit(index)
                assert window.current_game==identity
            window.detail_tabs.setCurrentIndex(tab)
            for measure in (window.detail_tabs.sizeHint(),window.detail_tabs.minimumSizeHint()):
                assert measure.isValid() and 0<=measure.height()<16777215
                report['maximum_hint']=max(report['maximum_hint'],measure.height())
            report['steps']+=1
            if report['steps'] in (1,24):window.grab().save(str(root/f'detail-{report["steps"]}.png'))
            QTimer.singleShot(50,advance)
        except Exception:
            errors.append(traceback.format_exc());traceback.print_exc();finish()
    QTimer.singleShot(0,advance)
    QTimer.singleShot(30000,lambda:(errors.append('Timeout da revisão'),finish()))
    code=app.exec();db.close()
    print(json.dumps(report,ensure_ascii=False))
    return code


if __name__=='__main__':raise SystemExit(main())
