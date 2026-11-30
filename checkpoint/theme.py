"""Paletas discretas e completas para as superfícies e estados do aplicativo."""
from dataclasses import dataclass
from PySide6.QtGui import QColor,QPalette

@dataclass(frozen=True)
class Theme:
    key: str
    name: str
    colors: dict
    mode: str = 'dark'

def blend(base,tint,amount):
    values=[round(int(base[i:i+2],16)*(1-amount)+int(tint[i:i+2],16)*amount) for i in (1,3,5)]
    return '#'+''.join(f'{v:02x}' for v in values)

def dark_theme(key,name,accent):
    background='#0e141d';surface='#151e29';elevated='#202c3a';card='#192330'
    return Theme(key,name,{
        'background':background,'sidebar':'#101821','surface':surface,
        'elevated':elevated,'card':card,'panel':card,'input':'#101923',
        'button':elevated,'hover':blend(elevated,accent,.10),
        'border':'#344456','border_subtle':'#2a394a',
        'text':'#f0f4f8','secondary':'#becad7','muted':'#a4b4c6',
        'accent':accent,'on_accent':'#111b22','selected':blend(surface,accent,.18),
        'success':'#a1dfb5','alert':'#efd090','error':'#f0b0b8','disabled':'#899aad'})


THEMES={theme.key:theme for theme in [
    dark_theme('blue','Azul','#a3b8cf'),
    dark_theme('green','Verde','#a6df8d'),
    dark_theme('yellow','Amarelo','#c7ba91'),
    dark_theme('red','Vermelho','#cba3a0'),
    dark_theme('black','Preto','#b6b8bc'),
    dark_theme('purple','Roxo','#b7a9ca'),
    dark_theme('pink','Rosa','#e6abc9'),
    dark_theme('orange','Laranja','#cbb195'),
    dark_theme('cyan','Ciano','#9cbfc3'),
]}
DEFAULT_THEME='green'

# Só Preto usa superfícies neutras; as oito paletas anteriores são preservadas.
_black={**THEMES['black'].colors,
    'background':'#111111','sidebar':'#141414','surface':'#191919',
    'elevated':'#2b2b2b','card':'#202020','panel':'#202020','input':'#151515',
    'button':'#2b2b2b','border':'#474747','border_subtle':'#363636',
    'accent':'#b8b8b8','on_accent':'#171717','text':'#f2f2f2',
    'secondary':'#cccccc','muted':'#adadad','disabled':'#999999'}
_black['hover']=blend(_black['elevated'],_black['accent'],.10)
_black['selected']=blend(_black['surface'],_black['accent'],.18)
THEMES['black']=Theme('black','Preto',_black)

def _contrast(a,b):
    def luminance(value):
        channels=[int(value[n:n+2],16)/255 for n in (1,3,5)]
        return sum((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)*weight for v,weight in zip(channels,(.2126,.7152,.0722)))
    high,low=sorted((luminance(a),luminance(b)),reverse=True)
    return (high+.05)/(low+.05)


def _hsl(hue,saturation,lightness):
    from colorsys import hls_to_rgb
    return '#'+''.join(f'{round(value*255):02x}' for value in hls_to_rgb(hue/360,lightness,saturation))


def _palette(key,name,mode):
    hues={'blue':215,'green':102,'yellow':44,'red':4,'purple':268,'pink':330,'orange':28,'cyan':182}
    light=mode=='light'
    accent=('#363636' if light else '#b8b8b8') if key=='black' else _hsl(hues[key],.67,.34 if light else .69)
    if light:
        while _contrast(accent,'#ffffff')<4.5:accent=blend(accent,'#000000',.03)
        c={**dark_theme(key,name,accent).colors,'background':'#f5f6f8','sidebar':'#eff1f4','surface':'#ffffff',
            'elevated':'#e6e9ed','card':'#ffffff','panel':'#ffffff','input':'#ffffff','button':'#e6e9ed',
            'border':'#a4adb7','border_subtle':'#d0d6dd','text':'#17212d','secondary':'#374555','muted':'#536170',
            'on_accent':'#ffffff','success':'#14734c','alert':'#775800','error':'#b32638','disabled':'#687585'}
    else:c={**dark_theme(key,name,accent).colors,'background':'#111315','sidebar':'#16181b','surface':'#1a1c20',
        'elevated':'#292d33','card':'#1d2025','panel':'#1d2025','input':'#15171a','button':'#292d33'}
    amount=.045 if light else .09
    for role in ('background','sidebar','surface','elevated','card','panel','input','button'):
        c[role]=blend(c[role],accent,amount)
    if key=='black':
        for role in ('background','sidebar','surface','elevated','card','panel','input','button','border','border_subtle'):
            value=QColor(c[role]);gray=round((value.red()+value.green()+value.blue())/3);c[role]='#'+f'{gray:02x}'*3
    c['hover']=blend(c['button'],accent,.10)
    c['selected']=blend(c['surface'],accent,.14 if light else .18)
    while min(_contrast(c['muted'],c[role]) for role in ('background','surface','elevated','card','selected'))<4.5:
        c['muted']=blend(c['muted'],c['text'],.05)
    return Theme(key,name,c,mode)


# Nove cores existentes; o modo claro/escuro é uma preferência independente.
THEMES={key:_palette(key,theme.name,'dark') for key,theme in THEMES.items()}


def get_theme(key,mode=None):
    if mode is None:
        from PySide6.QtWidgets import QApplication
        application=QApplication.instance()
        mode=application.property('checkpointAppearance') if application else 'dark'
    theme=THEMES.get(key,THEMES[DEFAULT_THEME]) if isinstance(key,str) else THEMES[DEFAULT_THEME]
    return _palette(theme.key,theme.name,'light') if mode=='light' else theme

def surface_gradients(key,mode=None):
    """Superfícies aprovadas no Início, com Preto neutro e destaque por tema."""
    theme=get_theme(key,mode);c=theme.colors
    amount=.05 if theme.mode=='light' else .09
    stops={name:(blend(c[role],c['accent'],amount),c[role]) for name,role in
        (('background','background'),('sidebar','sidebar'),('card','card'),('nested','panel'))}
    def gradient(name,values):
        positions=(0,.48,1) if len(values)==3 else (0,1)
        if name=='background':positions=(0,.45,1) if len(values)==3 else (0,.45)
        coordinates='x1:0,y1:0,x2:0.4,y2:1' if name=='sidebar' else 'x1:0,y1:0,x2:1,y2:1'
        return 'qlineargradient('+coordinates+','+','.join(f'stop:{position} {value}' for position,value in zip(positions,values))+')'
    return {name:gradient(name,values) for name,values in stops.items()}

def stylesheet(key,mode='dark'):
    c=get_theme(key,mode).colors
    surfaces=surface_gradients(key,mode)
    from .visual_tokens import TYPE,SPACE,RADIUS
    return f"""
* {{ font-family: 'Segoe UI'; font-size: {TYPE['body']}px; }}
QMainWindow, QDialog {{ background: {c['background']}; color: {c['text']}; }}
QWidget {{ color: {c['text']}; }}
QWidget#root {{ background: {surfaces['background']}; }}
QWidget#windowControls {{ background: {c['background']}; }}
QWidget#sidebar {{ background: {surfaces['sidebar']}; border-right: 1px solid {blend(c['border'],c['background'],.42)}; }}
QFrame#sidebarDivider {{ background: {c['border']}; border: none; max-height: 1px; }}
QLabel#title, QLabel#pageTitle, QLabel#homeWeekValue {{ font-size: {TYPE['title']}px; font-weight: 600; }}
QLabel#sectionTitle {{ font-size: {TYPE['section']}px; font-weight: 600; }}
QLabel#cardTitle {{ font-size: {TYPE['card']}px; font-weight: 600; }}
QLabel#priceDiscount {{ color: {c['accent']}; font-size: {TYPE['card']}px; font-weight: 600; }}
QLabel#bodyText {{ font-size: 14px; }}
QLabel#muted {{ color: {c['muted']}; font-size: 13px; }}
QLabel#caption, QLabel#eyebrow {{ color: {c['muted']}; font-size: 12px; }}
QLabel#error {{ color: {c['error']}; }}
QLabel#metricValue {{ font-size: 30px; font-weight: 600; }}
QLabel#activityKind {{ color: {c['text']}; font-size: 12px; font-weight: 600; }}
QPushButton, QToolButton {{ background: {c['button']}; border: 1px solid {blend(c['border'],c['button'],.3)}; border-radius: {RADIUS['button']}px; padding: 8px 14px; }}
QPushButton:hover, QToolButton:hover {{ background: {c['hover']}; border-color: {blend(c['accent'],c['background'],.45)}; }}
QPushButton:focus, QToolButton:focus, QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {{ border: 1px solid {c['accent']}; }}
QPushButton#primary {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 {blend(c['accent'],c['on_accent'],.025)},stop:1 {c['accent']}); color: {c['on_accent']}; font-weight: 600; border: 1px solid {c['accent']}; }}
QPushButton#primary:hover {{ background: {blend(c['accent'],c['text'],.12)}; }}
QPushButton:disabled, QPushButton#primary:disabled, QToolButton:disabled {{ background: {c['button']}; color: {c['disabled']}; border-color: {c['border']}; }}
QPushButton#quiet, QPushButton#activityLink {{ background: transparent; border: none; color: {c['muted']}; padding: 3px 0; text-align: left; }}
QPushButton#quiet:hover {{ color: {c['text']}; }}
QPushButton#activityLink {{ color: {c['text']}; font-weight: 600; }}
QPushButton#activityLink:hover {{ color: {c['accent']}; }}
QPushButton#nav {{ background: transparent; border: none; padding: 8px 12px; color: {c['secondary']}; text-align: left; border-radius: {RADIUS['button']}px; }}
QPushButton#nav:hover {{ background: {blend(c['sidebar'],c['accent'],.065)}; color: {c['text']}; }}
QPushButton#nav:checked {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 {blend(c['sidebar'],c['accent'],.25)},stop:1 {blend(c['sidebar'],c['accent'],.14)}); color: {c['text']}; }}
QPushButton#profileButton {{ background: transparent; border: none; padding: 12px 10px; text-align: left; }}
QPushButton#profileButton:hover {{ background: {c['selected']}; }}
QPushButton#iconButton {{ background: transparent; border: 1px solid transparent; padding: 0; }}
QPushButton#iconButton:checked {{ background: {c['selected']}; border-color: {c['border']}; }}
QPushButton#iconButton:hover {{ background: {c['selected']}; border-color: {c['border']}; }}
QPushButton#heroBack {{ background: rgba(15,18,22,160); color: #ffffff; border: none; border-radius: 16px; padding: 0; }}
QLineEdit, QTextEdit, QComboBox, QSpinBox, QListWidget, QTableWidget {{ background: {c['input']}; border: 1px solid {c['border']}; border-radius: {RADIUS['button']}px; padding: 7px 10px; selection-background-color: {c['selected']}; selection-color: {c['text']}; }}
QLineEdit#headerSearch {{ background: {blend(c['input'],c['panel'],.4)}; border-radius: 8px; padding: 7px 14px; font-size: 13px; }}
QLineEdit#gameSearch {{ font-size: 16px; padding: 10px 16px; border-radius: 9px; }}
QComboBox {{ padding-right: 22px; }}
QComboBox#libraryPlatform, QComboBox#librarySort {{ font-size: 12px; padding: 6px 22px 6px 9px; }}
QComboBox::drop-down {{ border: none; width: 25px; }}
QComboBox QAbstractItemView {{ background: {c['panel']}; color: {c['text']}; selection-background-color: {c['selected']}; padding: 5px; }}
QAbstractItemView {{ outline: none; }}
QTableWidget {{ gridline-color: {blend(c['border'],c['input'],.4)}; alternate-background-color: {c['panel']}; }}
QTableWidget::item {{ padding: 8px; border-bottom: 1px solid {blend(c['border'],c['input'],.5)}; }}
QTableWidget::item:selected {{ background: {c['selected']}; }}
QHeaderView::section {{ background: {c['panel']}; color: {c['muted']}; border: none; padding: 10px 12px; font-size: 12px; }}
QListWidget::item {{ padding: 6px; border-radius: 6px; }}
QListWidget::item:selected {{ background: {c['selected']}; color: {c['text']}; }}
QListWidget::item:hover {{ background: {c['hover']}; }}
QListWidget#coverGrid {{ background: transparent; border: none; padding: 0; }}
QListWidget#coverGrid::item {{ padding: 0; margin: 0; border: none; background: transparent; }}
QListWidget#gameSearchResults {{ background: transparent; border: none; padding: 0; }}
QListWidget#gameSearchResults::item {{ background: {c['panel']}; border: 1px solid transparent; border-radius: 8px; padding: 9px 12px; }}
QListWidget#gameSearchResults::item:selected {{ background: {c['selected']}; border-color: {c['accent']}; }}
QFrame#panel, QFrame#ggdealsConnection, QFrame#activityCard, QFrame#addPreview, QFrame#emptyState {{ background: {surfaces['card']}; border: 1px solid {blend(c['border'],c['panel'],.36)}; border-radius: {RADIUS['card']}px; }}
QFrame#emptyState {{ border: 1px dashed {c['border']}; }}
QToolButton#disclosure {{ background: transparent; border: none; border-top: 1px solid {c['border']}; border-bottom: 1px solid {c['border']}; border-radius: 0; padding: 10px 12px; text-align: left; }}
QLabel#iconBadge, QLabel#activityBadge, QLabel#serviceBadge {{ background: {c['selected']}; border-radius: 12px; }}
QLabel#connectionDot {{ color: {c['accent']}; }}
QWidget#detailGallery {{ border-left: 1px solid {c['border']}; }}
QWidget#gameActions {{ background: {c['panel']}; border: 1px solid {blend(c['border'],c['panel'],.5)}; border-radius: 9px; }}
QLabel#addPreviewArt {{ background: transparent; color: {c['muted']}; }}
QPushButton#wishOpen {{ background: transparent; border: none; padding: 0; font-size: 12px; color: {c['muted']}; text-align: center; }}
QPushButton#wishOpen:hover {{ color: {c['accent']}; }}
QPushButton#wishLogo, QPushButton#gameTile, QPushButton#artworkButton {{ background: transparent; border: none; padding: 0; }}
QTabWidget::pane {{ background: transparent; border: none; }}
QTabBar::tab {{ background: transparent; color: {c['muted']}; padding: 12px 15px; border-bottom: 2px solid transparent; }}
QTabBar::tab:selected {{ color: {c['text']}; border-bottom-color: {c['accent']}; }}
QTabBar::tab:hover {{ color: {c['text']}; background: {blend(c['panel'],c['accent'],.035)}; }}
QTabBar#libraryTabs {{ background: {c['panel']}; border: 1px solid {blend(c['border'],c['panel'],.4)}; border-radius: 8px; }}
QTabBar#libraryTabs::tab {{ padding: 6px 12px; margin: 0; border: none; border-radius: 6px; }}
QTabBar#libraryTabs::tab:selected {{ background: {c['accent']}; color: {c['on_accent']}; }}
QTabWidget#settingsTabs QTabBar::tab {{ padding: {SPACE['xs']}px {SPACE['md']}px; font-size: {TYPE['body']}px; }}
QTabWidget#settingsTabs QTabBar::tab:selected {{ color: {c['accent']}; font-weight: 600; }}
QDialog#quickAddDialog {{ background: {c['surface']}; border: 1px solid {c['border']}; }}
QWidget#dialogTitleBar QLabel#pageTitle {{ font-size: 24px; }}
QFrame#addPreview {{ background: {c['elevated']}; border-color: {c['border']}; }}
QTabBar#sourceTabs {{ border: 1px solid {c['border']}; border-radius: 8px; }}
QTabBar#sourceTabs::tab {{ padding: 9px 14px; border: none; border-right: 1px solid {c['border']}; color: {c['text']}; }}
QTabBar#sourceTabs::tab:selected {{ background: {c['selected']}; border: 1px solid {c['accent']}; border-radius: {RADIUS['button']}px; }}
QPushButton#resultLink {{ background: transparent; border: none; color: {c['accent']}; text-decoration: underline; padding: 0; }}
QLabel#selectedCheck {{ background: {c['accent']}; color: {c['on_accent']}; border-radius: 14px; font-size: 20px; }}
QLabel#discountBadge {{ background: {c['selected']}; color: {c['accent']}; border-radius: 4px; font-size: 12px; font-weight: 600; padding: 2px 6px; }}
QSlider::groove:horizontal {{ height: 4px; border: none; border-radius: 2px; background: {c['input']}; }}
QSlider::sub-page:horizontal {{ background: {c['accent']}; border-radius: 2px; }}
QSlider::handle:horizontal {{ width: 14px; margin: -5px 0; border-radius: {RADIUS['button']}px; background: {c['accent']}; }}
QScrollBar::handle:disabled {{ background: transparent; }}
QToolButton#addDisclosure {{ background: transparent; border: none; border-top: 1px solid {c['border']}; border-bottom: 1px solid {c['border']}; border-radius: 0; padding: 12px 0; text-align: left; }}
QScrollArea, QScrollArea > QWidget > QWidget {{ background: transparent; border: none; }}
QScrollBar:vertical {{ background: transparent; width: 6px; margin: 2px 0; }}
QScrollBar:horizontal {{ background: transparent; height: 6px; margin: 0 2px; }}
QScrollBar::handle {{ background: {c['accent']}; border-radius: 3px; min-height: 24px; min-width: 24px; }}
QScrollBar::handle:hover {{ background: {c['muted']}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
QToolButton::menu-indicator {{ image: none; width: 0; height: 0; }}
QMenu {{ background: {c['panel']}; color: {c['text']}; border: 1px solid {c['border']}; padding: 6px; }}
QMenu::item {{ padding: 9px 20px; border-radius: 5px; }}
QMenu::item:selected {{ background: {c['selected']}; }}
QCheckBox {{ spacing: 8px; padding: 4px 0; }}
QCheckBox::indicator {{ width: 15px; height: 15px; background: {c['input']}; border: 1px solid {c['muted']}; border-radius: 4px; }}
QCheckBox::indicator:checked {{ background: {c['accent']}; border: 2px solid {c['on_accent']}; }}
QCheckBox:disabled {{ color: {c['disabled']}; }}
QGroupBox {{ border: 1px solid {c['border']}; border-radius: 8px; margin-top: 16px; padding: 12px; }}
QGroupBox::title {{ color: {c['muted']}; subcontrol-origin: margin; padding: 0 5px; }}
QProgressBar {{ background: {c['button']}; border: none; border-radius: 3px; max-height: 6px; text-align: center; }}
QProgressBar::chunk {{ background: {c['accent']}; border-radius: 3px; }}
QToolTip {{ background: {c['panel']}; color: {c['text']}; border: 1px solid {c['border']}; padding: 6px; }}
QStatusBar {{ background: {c['background']}; color: {c['muted']}; font-size: 12px; }}
QStatusBar::item {{ border: none; }}
QFrame[component="card"] {{ background: {surfaces['card']}; border: 1px solid {c['border_subtle']}; border-radius: {RADIUS['card']}px; }}
QFrame#recentGameCard, QFrame#homeMemoryCard {{ background: {surfaces['nested']}; border: 1px solid {c['border']}; }}
QFrame[component="card"]:hover {{ border-color: {c['border']}; }}
QLabel#secondary {{ color: {c['secondary']}; }}
QLabel#priceValue {{ font-size: 24px; font-weight: 600; color: {c['text']}; }}
QLabel#statusChip {{ color: {c['secondary']}; background: {c['selected']}; border: 1px solid {c['border_subtle']}; border-radius: {RADIUS['button']}px; padding: 4px 8px; font-size: 12px; }}
QLabel#statusChip[active="true"] {{ color: {c['accent']}; }}
QPushButton[variant="ghost"] {{ background: transparent; border-color: transparent; color: {c['secondary']}; }}
QPushButton[variant="ghost"]:hover {{ background: {c['elevated']}; color: {c['text']}; }}
QLabel#emptyDescription {{ color: {c['secondary']}; font-size: 14px; }}
QFrame#emptyState {{ background: {surfaces['card']}; border: 1px solid {c['border_subtle']}; border-radius: {RADIUS['card']}px; }}
QFrame#activityCard {{ background: {surfaces['card']}; border: 1px solid {c['border_subtle']}; border-radius: {RADIUS['card']}px; }}
QLabel#eyebrow {{ color: {c['accent']}; font-size: 12px; font-weight: 600; }}
QWidget#gameActions {{ background: {c['elevated']}; border-color: {c['border_subtle']}; border-radius: {RADIUS['card']}px; }}
QWidget#taskStatus QToolButton {{ padding: 0; border: none; background: transparent; }}
"""


def apply_theme(application,key,mode=None):
    theme=get_theme(key,mode); c=theme.colors; palette=QPalette()
    roles={'Window':'background','WindowText':'text','Base':'input','AlternateBase':'selected',
           'Text':'text','Button':'button','ButtonText':'text','Highlight':'accent','HighlightedText':'on_accent',
           'ToolTipBase':'panel','ToolTipText':'text','PlaceholderText':'muted','Link':'accent'}
    for role,color in roles.items(): palette.setColor(getattr(QPalette.ColorRole,role),QColor(c[color]))
    for role in [QPalette.ColorRole.Text,QPalette.ColorRole.ButtonText,QPalette.ColorRole.WindowText]:
        palette.setColor(QPalette.ColorGroup.Disabled,role,QColor(c['disabled']))
    style=stylesheet(theme.key,theme.mode)
    if application.property('checkpointTheme')==theme.key and application.styleSheet()==style and application.palette()==palette:
        return theme
    application.setProperty('checkpointAppearance',theme.mode)
    application.setProperty('checkpointTheme',theme.key)
    application.setPalette(palette); application.setStyleSheet(style)
    return theme

# Compatibilidade com ferramentas e testes que importavam o tema padrão.
DARK=stylesheet(DEFAULT_THEME)
