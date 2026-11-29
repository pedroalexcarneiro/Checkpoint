"""Seletor de coleções com busca e ações fora da lista de filtros."""
from PySide6.QtCore import Qt,QPoint
from PySide6.QtWidgets import QComboBox,QFrame,QVBoxLayout,QHBoxLayout,QLineEdit,QListWidget,QListWidgetItem
from .ui_components import action,text


class CollectionSelector(QComboBox):
    def showPopup(self):
        popup=QFrame(self,Qt.Popup);popup.setObjectName('collectionPicker')
        popup.setAttribute(Qt.WA_StyledBackground)
        from .design_system import colors
        palette=colors()
        popup.setStyleSheet(f"QFrame#collectionPicker {{background: {palette['surface']}; border: 1px solid {palette['border']}; border-radius: 14px;}}")
        popup.setMinimumWidth(340)
        layout=QVBoxLayout(popup);layout.setContentsMargins(16,16,16,16);layout.setSpacing(12)
        layout.addWidget(text('Coleções','sectionTitle'))
        search=QLineEdit();search.setPlaceholderText('Buscar coleção');search.setClearButtonEnabled(True);layout.addWidget(search)
        choices=QListWidget();choices.setObjectName('collectionChoices');choices.setMinimumHeight(100)
        choices.setMaximumHeight(260);choices.setSpacing(4);choices.setStyleSheet('QListWidget {background: transparent; border: none;} QListWidget::item {padding: 8px; border-radius: 6px;}');layout.addWidget(choices)
        for index in range(self.count()):
            if self.itemData(index) in ('create','manage'):continue
            item=QListWidgetItem(self.itemText(index));item.setData(Qt.UserRole,index);choices.addItem(item)
            if index==self.currentIndex():choices.setCurrentItem(item)
        def choose(index):
            popup.close();self.setCurrentIndex(index);self.activated.emit(index)
        choices.itemClicked.connect(lambda item:choose(item.data(Qt.UserRole)))
        choices.itemActivated.connect(lambda item:choose(item.data(Qt.UserRole)))
        def filter_items(value):
            for index in range(choices.count()):
                item=choices.item(index);item.setHidden(value.casefold() not in item.text().casefold())
        search.textChanged.connect(filter_items)
        def choose_visible():
            item=choices.currentItem()
            if item is None or item.isHidden():item=next((choices.item(i) for i in range(choices.count()) if not choices.item(i).isHidden()),None)
            if item is not None:choose(item.data(Qt.UserRole))
        search.returnPressed.connect(choose_visible)
        buttons=QHBoxLayout();buttons.addWidget(action('Criar coleção',lambda:choose(self.findData('create')),True))
        buttons.addWidget(action('Gerenciar',lambda:choose(self.findData('manage'))));layout.addLayout(buttons)
        popup.adjustSize();position=self.mapToGlobal(QPoint(0,self.height()+6))
        screen=self.screen().availableGeometry()
        position.setX(max(screen.left(),min(position.x(),screen.right()-popup.width()+1)))
        position.setY(max(screen.top(),min(position.y(),screen.bottom()-popup.height()+1)))
        popup.move(position);popup.setAttribute(Qt.WA_DeleteOnClose);popup.show();search.setFocus()
        self._collection_popup=popup

    def hidePopup(self):
        popup=getattr(self,'_collection_popup',None)
        if popup is not None:
            try:popup.close()
            except RuntimeError:pass
        super().hidePopup()

    def wheelEvent(self,event):
        event.ignore()

    def keyPressEvent(self,event):
        if event.key() in (Qt.Key_Down,Qt.Key_Up,Qt.Key_Space,Qt.Key_Return,Qt.Key_Enter):
            self.showPopup();event.accept();return
        super().keyPressEvent(event)
