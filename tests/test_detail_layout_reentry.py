"""Regressão do stack overflow Windows no tamanho das abas da ficha."""
from PySide6.QtCore import QSize
from PySide6.QtWidgets import QWidget,QVBoxLayout,QLabel
from checkpoint.ui_components import CurrentPageTabs


def test_tab_measurement_survives_reentrant_height_requests(app):
    tabs=CurrentPageTabs();page=QWidget();layout=QVBoxLayout(page)
    layout.addWidget(QLabel('Ficha do jogo'))
    tabs.addTab(page,'Visão geral')
    calls=[];original=layout.heightForWidth
    layout.hasHeightForWidth=lambda:True
    def reentrant(width):
        calls.append(width)
        assert len(calls)==1,'Medição da ficha reentrou no mesmo layout'
        assert tabs.sizeHint().isValid()
        assert tabs.minimumSizeHint().isValid()
        assert tabs.heightForWidth(width)>=0
        return 180
    layout.heightForWidth=reentrant
    size=tabs.sizeHint()
    assert size.height()>=180 and len(calls)==1
    layout.heightForWidth=original
    tabs.deleteLater()


def test_tab_hint_uses_only_active_page_and_updates_after_wrapping(app):
    tabs=CurrentPageTabs();short=QWidget();first=QVBoxLayout(short)
    first.addWidget(QLabel('Visão geral'))
    long=QWidget();second=QVBoxLayout(long)
    for _ in range(40):second.addWidget(QLabel('Memória do jogo'))
    tabs.addTab(short,'Visão geral');tabs.addTab(long,'Memórias')
    tabs.resize(800,400);tabs.show();app.processEvents()
    short_height=tabs.sizeHint().height()
    tabs.setCurrentIndex(1);app.processEvents()
    assert tabs.sizeHint().height()>short_height*3
    tabs.setCurrentIndex(0);app.processEvents()
    assert tabs.sizeHint().height()==short_height
    tabs.close();tabs.deleteLater()
