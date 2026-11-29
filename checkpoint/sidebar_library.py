"""Navegação local compacta; capas carregadas apenas nas linhas visíveis."""
from weakref import proxy
from PySide6.QtCore import Qt,QSize
from PySide6.QtGui import QStandardItemModel,QStandardItem,QIcon
from PySide6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout,QListView,QPushButton,QStyledItemDelegate,QStyleOptionViewItem
from .artwork_cache import ArtworkCache
from .library_lists import LibraryLists,manage_lists
from .ui_components import text
from .design_system import IconButton


class SidebarCoverDelegate(QStyledItemDelegate):
    def __init__(self,cache,parent):
        super().__init__(parent);self.cache=cache

    def initStyleOption(self,option,index):
        super().initStyleOption(option,index)
        pixmap=self.cache.load(index.data(Qt.UserRole+1),22,28)
        if not pixmap.isNull():option.icon=QIcon(pixmap);option.features|=QStyleOptionViewItem.HasDecoration
        option.decorationSize=QSize(22,28)


class SidebarLibrary(QWidget):
    def __init__(self,window):
        super().__init__();self.window=proxy(window);self.signature=None
        layout=QVBoxLayout(self);layout.setContentsMargins(0,2,0,0);layout.setSpacing(6)
        self.head=QPushButton('Jogos');self.head.setObjectName('quiet');self.head.setCheckable(True);self.head.setChecked(True)
        self.head.setStyleSheet('text-align: left; font-size: 14px; font-weight: 600; padding: 3px 8px;');self.head.setAccessibleName('Expandir ou recolher jogos');layout.addWidget(self.head)
        self.games=QListView();self.games.setObjectName('sidebarGames');self.games.setStyleSheet('QListView {background: transparent; border: none;}');self.games.setUniformItemSizes(True);self.games.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.games.setIconSize(QSize(22,28));self.games.setMinimumHeight(80);layout.addWidget(self.games,1)
        self.model=QStandardItemModel(self);self.games.setModel(self.model)
        self.cache=ArtworkCache(4*1024*1024,asynchronous=True,parent=self);self.cache.ready.connect(self.games.viewport().update)
        self.games.setItemDelegate(SidebarCoverDelegate(self.cache,self.games))
        self.head.toggled.connect(self.games.setVisible);self.games.clicked.connect(self.open_game)
        row=QHBoxLayout();row.addWidget(text('Coleções','caption'));row.addStretch();row.addWidget(IconButton('plus','Criar coleção',self.create));layout.addLayout(row)
        self.collections=QListView();self.collections.setObjectName('sidebarCollections');self.collections.setStyleSheet('QListView {background: transparent; border: none;}');self.collections.setMinimumHeight(36);self.collections.setMaximumHeight(150)
        self.collection_model=QStandardItemModel(self);self.collections.setModel(self.collection_model);layout.addWidget(self.collections)
        self.collections.clicked.connect(self.select_collection)
        self.refresh()

    def open_game(self,index):
        self.window.detail(index.data(Qt.UserRole))

    def refresh(self):
        records=LibraryLists(self.window.library).all();games=self.window.library.owned_games()
        query=self.window.search.text().strip().casefold();selected=self.window.library_list_id
        collection=records.get(selected)
        if collection:games=[game for game in games if game['id'] in collection.get('games',[])]
        if query:games=[game for game in games if query in game['title'].casefold()]
        self.head.setText(collection['name'] if collection else 'Jogos')
        signature=([(g['id'],g['title'],g.get('cover')) for g in games],repr(records),selected,query)
        if signature==self.signature:return
        self.signature=signature;self.model.clear();self.collection_model.clear()
        for game in sorted(games,key=lambda row:row['title'].casefold()):
            item=QStandardItem(game['title']);item.setEditable(False);item.setData(game['id'],Qt.UserRole);item.setData(game.get('cover') or '',Qt.UserRole+1);item.setSizeHint(QSize(0,36));item.setToolTip(game['title']);self.model.appendRow(item)
        for identity,row in sorted(records.items(),key=lambda entry:entry[1]['name'].casefold()):
            item=QStandardItem(row['name']);item.setEditable(False);item.setData(identity,Qt.UserRole);item.setToolTip(str(len(row.get('games',[])))+' jogos');item.setSizeHint(QSize(0,32));self.collection_model.appendRow(item)
        self.collections.setVisible(bool(records))

    def create(self):
        identity=manage_lists(self.window,self.window.library_list_id,create=True)
        self.window.library_list_id=identity;self.window.update_custom_lists();self.window.select_custom_list(max(0,self.window.custom_lists.findData(identity)));self.refresh()

    def select_collection(self,index):
        self.window.select_custom_list(self.window.custom_lists.findData(index.data(Qt.UserRole)));self.window.navigate(1)
