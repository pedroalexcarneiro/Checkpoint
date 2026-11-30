"""Apresentação do cadastro. Não executa buscas, validações ou salvamento."""
from PySide6.QtCore import Qt,QEvent,QObject
from PySide6.QtWidgets import QFrame,QHBoxLayout,QScrollArea,QSizePolicy,QVBoxLayout,QWidget
from .visual_tokens import SPACE,HEIGHT


class AddDialogGeometry(QObject):
    """Limita somente este cadastro, sem redimensionar durante a pintura."""
    def eventFilter(self,dialog,event):
        if event.type() not in (QEvent.Show,QEvent.Resize):return False
        if event.type()==QEvent.Resize and not dialog.isVisible():return False
        if getattr(self,'fitting',False):return False
        self.fitting=True
        try:
            area=dialog.screen().availableGeometry().adjusted(16,16,-16,-16)
            parent=dialog.parentWidget()
            if parent:
                host=parent.window();bounds=host.rect()
                bounds.moveTopLeft(host.mapToGlobal(bounds.topLeft()))
                area=area.intersected(bounds.adjusted(16,16,-16,-16))
            if area.isEmpty():return False
            dialog.setMaximumSize(area.size())
            dialog.resize(min(dialog.width(),area.width()),min(dialog.height(),area.height()))
            frame=dialog.frameGeometry()
            if event.type()==QEvent.Show:frame.moveCenter(area.center())
            x=max(area.left(),min(frame.left(),area.right()-frame.width()+1))
            y=max(area.top(),min(frame.top(),area.bottom()-frame.height()+1))
            dialog.move(x,y)
        finally:self.fitting=False
        return False


def style_add_dialog(dialog):
    quick=dialog.quick_add
    dialog.setMinimumSize(420,360)
    dialog.resize(680,580)
    dialog.layout().setContentsMargins(22,SPACE['lg'],22,SPACE['lg']);dialog.layout().setSpacing(SPACE['sm'])
    quick.query.setFixedHeight(48)
    quick.sources.setExpanding(True);quick.sources.setDrawBase(False)
    quick.preview.setFixedHeight(172);quick.preview.layout().setContentsMargins(*([SPACE['md']]*4))
    quick.art.setFixedSize(80,112)
    quick.results.setMinimumHeight(200);quick.results.setMaximumHeight(216)
    quick.state.setWordWrap(True)
    for button in (quick.save,quick.cancel):
        button.setMinimumHeight(HEIGHT['button']);button.setSizePolicy(QSizePolicy.Maximum,QSizePolicy.Fixed)
    quick.save.setProperty('variant','primary');quick.cancel.setProperty('variant','secondary')

    from .catalog_result_visuals import CatalogResultDelegate
    quick.results.setItemDelegate(CatalogResultDelegate(quick,quick.results))
    quick.results.setSpacing(SPACE['xxs']);quick.results.setMouseTracking(True)

    quick.drive_manage.setObjectName('secondary')
    arrange_results(dialog)
    if dialog.catalog_result is None:
        quick.facts.setText('Digite o nome de um jogo e escolha um resultado para continuar.')
    from .catalog_result_visuals import ResultEmptyOverlay
    quick.visual_empty=ResultEmptyOverlay(quick)
    dialog.add_geometry=AddDialogGeometry(dialog)
    dialog.installEventFilter(dialog.add_geometry)


def arrange_results(dialog):
    quick=dialog.quick_add
    outer=dialog.layout()
    action_index=outer.indexOf(quick.drive_manage)
    actions=QHBoxLayout()
    for button in (quick.drive_manage,quick.manual):
        outer.removeWidget(button)
        actions.addWidget(button)
    actions.addStretch()
    outer.insertLayout(action_index,actions)

    first=outer.indexOf(quick.results)
    count=outer.indexOf(quick.other)-first+1
    body=QWidget()
    content=QVBoxLayout(body)
    content.setContentsMargins(0,0,0,0)
    content.setSpacing(SPACE['sm'])
    for _ in range(count):
        item=outer.takeAt(first)
        widget=item.widget()
        visible=not widget.isHidden()
        content.addWidget(widget,0,item.alignment())
        widget.setVisible(visible)
    content.addStretch()
    scroll=QScrollArea()
    scroll.setObjectName('addResultsScroll')
    scroll.setFrameShape(QFrame.NoFrame)
    scroll.setWidgetResizable(True)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    scroll.setWidget(body)
    outer.insertWidget(first,scroll,1)
    quick.sources.currentChanged.connect(lambda index:scroll.setVisible(index!=2))
