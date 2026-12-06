"""Captura da sessão seguida por gravação em segundo plano."""
import sys
from collections import deque
from pathlib import Path
from uuid import uuid4
from PySide6.QtCore import QObject,QSaveFile,QIODevice,Signal,Qt


class WindowsCapture:
    def __init__(self):
        if sys.platform != 'win32':
            raise ValueError('Captura global de janela de jogo disponível no Windows.')
        import ctypes
        from ctypes import wintypes
        self.ctypes = ctypes; self.types = wintypes
        self.user = ctypes.WinDLL('user32', use_last_error=True)
        self.user.GetForegroundWindow.restype = wintypes.HWND
        self.user.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        self.user.IsWindowVisible.argtypes = [wintypes.HWND]
        self.user.IsIconic.argtypes = [wintypes.HWND]
        self.user.IsWindow.argtypes = [wintypes.HWND]
        self.user.GetWindow.argtypes = [wintypes.HWND,wintypes.UINT]
        self.user.GetWindow.restype = wintypes.HWND
        self.user.GetWindowRect.argtypes = [wintypes.HWND,ctypes.POINTER(wintypes.RECT)]
        self.enumerator = ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
        self.user.EnumWindows.argtypes = [self.enumerator,wintypes.LPARAM]
        self.dwm = ctypes.WinDLL('dwmapi',use_last_error=True)
        self.dwm.DwmGetWindowAttribute.argtypes = [wintypes.HWND,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD]
        self.handle = None

    def visible_owner(self,hwnd):
        if not hwnd or not self.user.IsWindow(hwnd) or not self.user.IsWindowVisible(hwnd) or self.user.IsIconic(hwnd):
            return None
        cloaked=self.types.DWORD()
        if self.dwm.DwmGetWindowAttribute(hwnd,14,self.ctypes.byref(cloaked),self.ctypes.sizeof(cloaked))==0 and cloaked.value:
            return None
        rect=self.types.RECT()
        if not self.user.GetWindowRect(hwnd,self.ctypes.byref(rect)) or rect.right<=rect.left or rect.bottom<=rect.top:
            return None
        owner=self.types.DWORD()
        self.user.GetWindowThreadProcessId(hwnd,self.ctypes.byref(owner))
        return owner.value

    def capture_target(self,sessions):
        choices={}
        for process,_,game_id,*_ in sessions:
            if process.poll() is None:choices.setdefault(process.pid,[]).append((game_id,process))
        foreground=self.user.GetForegroundWindow()
        pid=self.visible_owner(foreground)
        if len(choices.get(pid,()))==1:
            game_id,process=choices[pid][0]
            return game_id,lambda:self.read_target(foreground,process)
        candidates=[]
        @self.enumerator
        def visit(hwnd,_data):
            owner=self.visible_owner(hwnd)
            if not self.user.GetWindow(hwnd,4) and owner in choices:
                candidates.extend((hwnd,game_id,process) for game_id,process in choices[owner])
            return True
        self.user.EnumWindows(visit,0)
        if len(candidates)>1:
            raise ValueError('Há mais de uma janela de jogo aberta. Selecione o jogo desejado antes de capturar.')
        if not candidates:
            raise ValueError('Não encontrei uma janela de jogo aberta. Restaure o jogo se ele estiver minimizado.')
        hwnd,game_id,process=candidates[0]
        return game_id,lambda:self.read_target(hwnd,process)

    def read_target(self,hwnd,process):
        from .background_capture import capture_window
        if process.poll() is not None or self.visible_owner(hwnd)!=process.pid:
            raise ValueError('A janela do jogo foi fechada ou minimizada.')
        try:frame=capture_window(hwnd)
        except ValueError as error:
            from .privileged_operations import access_denied,request_operation
            if not access_denied(error):raise
            from .process_liveness import process_token
            frame=request_operation('capture-window',process.pid,process_token(process.pid))
        if process.poll() is not None or self.visible_owner(hwnd)!=process.pid:
            raise ValueError('A janela do jogo foi fechada ou minimizada durante a captura.')
        return frame

    def foreground_pid(self):
        hwnd = self.user.GetForegroundWindow()
        if not hwnd or not self.user.IsWindow(hwnd) or not self.user.IsWindowVisible(hwnd) or self.user.IsIconic(hwnd):
            raise ValueError('Deixe a janela do jogo aberta e em primeiro plano para capturar.')
        owner = self.types.DWORD()
        self.user.GetWindowThreadProcessId(hwnd, self.ctypes.byref(owner))
        self.handle = hwnd
        return owner.value

    def client_rect(self):
        from .windows_capture import client_rect
        return client_rect(self.user, self.handle)

    def grab_client(self, rect):
        from .windows_capture import grab_client
        return grab_client(self.user, rect)

    def capture(self, pid):
        expected = self.handle
        if self.foreground_pid() != pid or self.handle != expected:
            raise ValueError('A janela em primeiro plano mudou. Tente capturar novamente.')
        rect = self.client_rect()
        pixmap = self.grab_client(rect)
        if self.foreground_pid() != pid or self.handle != expected or self.client_rect() != rect:
            raise ValueError('A janela em primeiro plano mudou durante a captura. Nenhum arquivo foi salvo.')
        return pixmap


def capture_frame(window, adapter=None):
    sessions = list(window.launcher.active.values())
    if not sessions:
        raise ValueError('Nenhum jogo aberto pelo Checkpoint está em sessão para capturar.')
    adapter = adapter or WindowsCapture()
    pid = adapter.foreground_pid()
    eligible = [item for item in sessions if item[0].pid == pid and item[0].poll() is None]
    if len(eligible) != 1:
        raise ValueError('A janela em primeiro plano não corresponde a uma única sessão iniciada pelo Checkpoint. Ative o jogo; processos-filhos de launchers ainda não são reconhecidos.')
    current = eligible[0][2]
    pixmap = adapter.capture(pid)
    if pixmap.isNull():
        raise ValueError('A janela do jogo não forneceu uma captura. Tente o jogo em modo janela.')
    return current,pixmap.toImage()


def save_frame(directory,image):
    path=directory/(uuid4().hex+'.png')
    try:
        directory.mkdir(parents=True,exist_ok=True)
        output=QSaveFile(str(path))
        if not output.open(QIODevice.WriteOnly):raise OSError(output.errorString())
        if not image.save(output,'PNG'):
            output.cancelWriting()
            raise OSError('Falha na codificação PNG')
        if not output.commit():raise OSError(output.errorString())
    except OSError as error:
        raise ValueError('Não foi possível salvar a captura. Confira espaço e permissões da pasta.') from error
    return path


def capture_directory(window,game_id):
    from .media_folders import managed_folder
    return managed_folder(window.library,game_id)


def register_frame(library,game_id,path):
    try:
        library.add_media(game_id,path,'Captura do jogo')
    except Exception:
        path.unlink(missing_ok=True)
        raise


def capture_game(window,adapter=None):
    """Fluxo direto preservado para a validação isolada do backend."""
    game_id,image=capture_frame(window,adapter)
    path=save_frame(capture_directory(window,game_id),image)
    register_frame(window.library,game_id,path)
    return path


class CaptureWriter(QObject):
    saved=Signal(int)
    failed=Signal(str)

    def __init__(self,window):
        super().__init__(window)
        self.window=window
        self.waiting=deque()
        self.job=None

    @property
    def busy(self):return self.job is not None or bool(self.waiting)

    def request(self):
        if len(self.waiting)+bool(self.job)>=4:
            raise ValueError('Aguarde as capturas pendentes antes de tentar de novo.')
        adapter=WindowsCapture()
        if hasattr(adapter,'capture_target'):
            sessions=list(self.window.launcher.active.values())
            if not sessions:raise ValueError('Nenhum jogo aberto pelo Checkpoint está em sessão para capturar.')
            game_id,read=adapter.capture_target(sessions)
        else:
            game_id,image=capture_frame(self.window,adapter)
            read=lambda:image
        self.waiting.append((game_id,capture_directory(self.window,game_id),read))
        self.start_next()

    def start_next(self):
        if self.job is not None or not self.waiting:return
        from .jobs import Job
        game_id,directory,read=self.waiting.popleft()
        self.job=Job(lambda:(game_id,save_frame(directory,read())),self)
        self.job.succeeded.connect(self.register,Qt.QueuedConnection)
        self.job.failed.connect(self.failed,Qt.QueuedConnection)
        self.job.finished.connect(self.finish,Qt.QueuedConnection)
        self.job.start()

    def register(self,result):
        game_id,path=result
        try:register_frame(self.window.library,game_id,path)
        except Exception:
            self.failed.emit('Não foi possível registrar a captura em Memórias. Verifique o banco de dados.')
        else:self.saved.emit(game_id)

    def finish(self):
        self.job.deleteLater()
        self.job=None
        self.start_next()
