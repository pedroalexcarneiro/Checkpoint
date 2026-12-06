"""Elevação por operação: nunca abre a interface, banco ou cofre como administrador."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from .elevation import ElevationCancelled,WindowsElevationApi


def access_denied(error):
    seen=set()
    while error is not None and id(error) not in seen:
        seen.add(id(error))
        for key in ('winerror','hresult'):
            value=getattr(error,key,None)
            if isinstance(value,int) and (value==5 or value&0xffffffff==0x80070005):return True
        error=error.__cause__ or error.__context__
    return False


class ElevatedProcess:
    """Handle real retornado pelo Windows; a interface continua no token original."""
    def __init__(self,handle,kernel,ctypes):
        self.handle=handle;self.kernel=kernel;self.c=ctypes;self.returncode=None
        from ctypes import wintypes as w
        kernel.GetProcessId.argtypes=[w.HANDLE];kernel.GetProcessId.restype=w.DWORD
        kernel.GetExitCodeProcess.argtypes=[w.HANDLE,ctypes.POINTER(w.DWORD)]
        kernel.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD];kernel.WaitForSingleObject.restype=w.DWORD
        kernel.CloseHandle.argtypes=[w.HANDLE]
        self.pid=int(kernel.GetProcessId(handle))
        if not self.pid:self.close();raise OSError('O Windows não forneceu a identidade da operação.')
    def poll(self):
        if self.returncode is not None:return self.returncode
        status=self.kernel.WaitForSingleObject(self.handle,0)
        if status==258:return None
        if status!=0:raise OSError('Não foi possível acompanhar a operação elevada.')
        from ctypes import wintypes as w
        result=w.DWORD()
        if not self.kernel.GetExitCodeProcess(self.handle,self.c.byref(result)):raise OSError('Saída da operação indisponível.')
        self.returncode=int(result.value);self.close();return self.returncode
    def wait(self,timeout=None):
        if self.returncode is not None:return self.returncode
        if self.kernel.WaitForSingleObject(self.handle,0xffffffff if timeout is None else max(0,round(timeout*1000)))==258:
            raise subprocess.TimeoutExpired('operação elevada',timeout)
        return self.poll()
    def close(self):
        if self.handle:self.kernel.CloseHandle(self.handle);self.handle=None
    def __del__(self):
        if getattr(self,'handle',None):self.close()


def launch_elevated(command,*,api=None):
    """Usado somente após ERROR_ELEVATION_REQUIRED (740), nunca no startup."""
    api=api or WindowsElevationApi()
    try:return api.start_operation(command,str(Path(command[0]).parent))
    except ElevationCancelled:raise ValueError('Permissão cancelada. O Checkpoint continua aberto.') from None


def request_operation(operation,pid,token,*,api=None):
    if operation not in ('close-window','capture-window'):raise ValueError('Operação privilegiada não permitida.')
    if type(pid) is not int or pid<=0 or not isinstance(token,str) or not token:raise ValueError('Sessão indisponível.')
    with TemporaryDirectory(prefix='checkpoint-operation-') as temporary:
        root=Path(temporary);request=root/'request.json'
        request.write_text(json.dumps({'operation':operation,'pid':pid,'token':token}),encoding='utf-8')
        command=([sys.executable,'--privileged-operation-request',str(request)] if getattr(sys,'frozen',False)
                 else [sys.executable,'-m','checkpoint.privileged_operations',str(request)])
        process=launch_elevated(command,api=api)
        try:code=process.wait(timeout=30)
        except subprocess.TimeoutExpired:raise ValueError('A operação elevada não respondeu. O Checkpoint continua aberto.') from None
        if code!=0 or not (root/'response.json').is_file():raise ValueError('A operação elevada não pôde ser concluída.')
        result=json.loads((root/'response.json').read_text(encoding='utf-8'))
        if not result.get('ok'):raise ValueError(result.get('message') or 'O Windows recusou a operação.')
        if operation=='close-window':return bool(result.get('closed'))
        from PySide6.QtGui import QImage,QImageReader
        reader=QImageReader(str(root/'capture.png'));size=reader.size()
        if not 0<size.width()*size.height()<=60_000_000:raise ValueError('Quadro elevado inválido.')
        image=reader.read()
        if image.isNull():raise ValueError('A captura elevada não forneceu uma imagem.')
        return image


def execute(request_path):
    """Auxiliar de duas ações fixas; sem SQL, credenciais ou comandos arbitrários."""
    request=Path(request_path).absolute();root=request.parent
    try:
        if request.name!='request.json' or request.stat().st_size>8192:raise ValueError('Solicitação inválida.')
        for parent in (request,*root.parents,root):
            if parent.is_symlink() or (hasattr(parent,'is_junction') and parent.is_junction()):raise ValueError('Solicitação com link não permitida.')
        data=json.loads(request.read_text(encoding='utf-8'))
        if set(data)!= {'operation','pid','token'}:raise ValueError('Solicitação inválida.')
        operation=data['operation'];pid=data['pid'];token=data['token']
        if operation not in ('close-window','capture-window') or type(pid) is not int or pid<=0 or not isinstance(token,str) or not token:
            raise ValueError('Operação privilegiada não permitida.')
        from .process_liveness import process_token,request_game_close
        if process_token(pid)!=token:raise ValueError('A sessão já encerrou ou o PID foi reutilizado.')
        class Target:
            def __init__(self):self.pid=pid
            def poll(self):return None if process_token(pid)==token else 0
        if operation=='close-window':result={'ok':True,'closed':request_game_close(Target(),allow_elevation=False)}
        else:
            from .game_capture import WindowsCapture
            from .background_capture import capture_window
            adapter=WindowsCapture();matches=[]
            @adapter.enumerator
            def visit(hwnd,_):
                if adapter.visible_owner(hwnd)==pid and not adapter.user.GetWindow(hwnd,4):matches.append(hwnd)
                return True
            adapter.user.EnumWindows(visit,0)
            if len(matches)!=1:raise ValueError('Não encontrei uma única janela do jogo para capturar.')
            image=capture_window(matches[0])
            if process_token(pid)!=token:raise ValueError('O jogo encerrou durante a captura.')
            from PySide6.QtCore import QBuffer,QIODevice
            buffer=QBuffer();buffer.open(QIODevice.WriteOnly)
            if not image.save(buffer,'PNG'):raise ValueError('Não foi possível codificar o quadro.')
            with (root/'capture.png').open('xb') as stream:stream.write(bytes(buffer.data()))
            result={'ok':True}
    except Exception as error:
        result={'ok':False,'message':str(error) if isinstance(error,ValueError) else 'Não foi possível concluir a operação elevada.'}
    try:
        with (root/'response.json').open('x',encoding='utf-8') as stream:json.dump(result,stream)
    except OSError:return 2
    return 0


if __name__=='__main__':raise SystemExit(execute(sys.argv[1]))
