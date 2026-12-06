"""Cria filho com token LUA/IL médio para verificar uma UI realmente não elevada."""
import ctypes as c
from ctypes import wintypes as w
import subprocess
from checkpoint.privileged_operations import ElevatedProcess


def libraries():
    kernel=c.WinDLL('kernel32',use_last_error=True);adv=c.WinDLL('advapi32',use_last_error=True)
    kernel.GetCurrentProcess.restype=w.HANDLE;kernel.CloseHandle.argtypes=[w.HANDLE]
    kernel.LocalFree.argtypes=[c.c_void_p]
    adv.OpenProcessToken.argtypes=[w.HANDLE,w.DWORD,c.POINTER(w.HANDLE)]
    adv.GetTokenInformation.argtypes=[w.HANDLE,c.c_int,c.c_void_p,w.DWORD,c.POINTER(w.DWORD)]
    adv.ConvertStringSidToSidW.argtypes=[w.LPCWSTR,c.POINTER(c.c_void_p)]
    return kernel,adv


class Child(ElevatedProcess):
    def communicate(self,timeout=None):
        self.wait(timeout)
        lease=getattr(self,'desktop_access',None)
        if lease is not None:lease.close();self.desktop_access=None
        return b'',b''
    def terminate(self):
        if self.poll() is None:
            self.kernel.TerminateProcess.argtypes=[w.HANDLE,w.UINT]
            self.kernel.TerminateProcess(self.handle,1)
    kill=terminate


def start_standard_user(command,*,cwd,env):
    kernel,adv=libraries();token=w.HANDLE();restricted=w.HANDLE();sid=c.c_void_p();admin_sid=c.c_void_p();lease=None
    if not adv.OpenProcessToken(kernel.GetCurrentProcess(),0xF01FF,c.byref(token)):raise c.WinError(c.get_last_error())
    class Label(c.Structure):_fields_=[('sid',c.c_void_p),('attributes',w.DWORD)]
    class Startup(c.Structure):
        _fields_=[('cb',w.DWORD),('reserved',w.LPWSTR),('desktop',w.LPWSTR),('title',w.LPWSTR),
                  ('x',w.DWORD),('y',w.DWORD),('width',w.DWORD),('height',w.DWORD),('chars_x',w.DWORD),('chars_y',w.DWORD),
                  ('fill',w.DWORD),('flags',w.DWORD),('show',w.WORD),('reserved_size',w.WORD),('reserved_bytes',c.c_void_p),
                  ('stdin',w.HANDLE),('stdout',w.HANDLE),('stderr',w.HANDLE)]
    class ProcessInfo(c.Structure):_fields_=[('process',w.HANDLE),('thread',w.HANDLE),('pid',w.DWORD),('tid',w.DWORD)]
    adv.CreateRestrictedToken.argtypes=[w.HANDLE,w.DWORD,w.DWORD,c.c_void_p,w.DWORD,c.c_void_p,w.DWORD,c.c_void_p,c.POINTER(w.HANDLE)]
    adv.SetTokenInformation.argtypes=[w.HANDLE,c.c_int,c.c_void_p,w.DWORD]
    adv.GetLengthSid.argtypes=[c.c_void_p];adv.GetLengthSid.restype=w.DWORD
    adv.CreateProcessAsUserW.argtypes=[w.HANDLE,w.LPCWSTR,w.LPWSTR,c.c_void_p,c.c_void_p,w.BOOL,w.DWORD,c.c_void_p,w.LPCWSTR,c.POINTER(Startup),c.POINTER(ProcessInfo)]
    adv.CreateProcessWithTokenW.argtypes=[w.HANDLE,w.DWORD,w.LPCWSTR,w.LPWSTR,w.DWORD,c.c_void_p,w.LPCWSTR,c.POINTER(Startup),c.POINTER(ProcessInfo)]
    try:
        size=w.DWORD()
        linked=adv.GetTokenInformation(token,19,c.byref(restricted),c.sizeof(restricted),c.byref(size))
        if not linked:
            # Não adicionar SIDs restritivos que impeçam user32 de acessar o
            # desktop do runner. Desabilitar Admin + privilégios e usar IL médio.
            if not adv.ConvertStringSidToSidW('S-1-5-32-544',c.byref(admin_sid)):raise c.WinError(c.get_last_error())
            disabled=Label(admin_sid,0)
            if not adv.CreateRestrictedToken(token,0x1,1,c.byref(disabled),0,None,0,None,c.byref(restricted)):raise c.WinError(c.get_last_error())
            if not adv.ConvertStringSidToSidW('S-1-16-8192',c.byref(sid)):raise c.WinError(c.get_last_error())
            label=Label(sid,0x20)
            if not adv.SetTokenInformation(restricted,25,c.byref(label),c.sizeof(label)+adv.GetLengthSid(sid)):raise c.WinError(c.get_last_error())
        from windows_test_desktop import DesktopAccess
        lease=DesktopAccess()
        startup=Startup();startup.cb=c.sizeof(startup);startup.desktop=lease.path;info=ProcessInfo()
        environment=c.create_unicode_buffer('\0'.join(k+'='+v for k,v in sorted(env.items(),key=lambda p:p[0].upper()))+'\0\0')
        line=c.create_unicode_buffer(subprocess.list2cmdline(command));flags=0x400|0x08000000
        ok=adv.CreateProcessAsUserW(restricted,command[0],line,None,None,False,flags,environment,str(cwd),c.byref(startup),c.byref(info))
        if not ok and c.get_last_error()==1314:
            line=c.create_unicode_buffer(subprocess.list2cmdline(command))
            ok=adv.CreateProcessWithTokenW(restricted,0,command[0],line,flags,environment,str(cwd),c.byref(startup),c.byref(info))
        if not ok:raise c.WinError(c.get_last_error())
        kernel.CloseHandle(info.thread)
        child=Child(info.process,kernel,c);child.desktop_access=lease;lease=None
        return child
    finally:
        if lease is not None:lease.close()
        if sid:kernel.LocalFree(sid)
        if admin_sid:kernel.LocalFree(admin_sid)
        if restricted:kernel.CloseHandle(restricted)
        kernel.CloseHandle(token)


def security_state(pid):
    kernel,adv=libraries();token=w.HANDLE();impersonation=w.HANDLE();admin_sid=c.c_void_p()
    kernel.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD];kernel.OpenProcess.restype=w.HANDLE
    handle=kernel.OpenProcess(0x1000,False,pid)
    if not handle:raise c.WinError(c.get_last_error())
    try:
        if not adv.OpenProcessToken(handle,0x8|0x2,c.byref(token)):raise c.WinError(c.get_last_error())
        elevated=w.DWORD();needed=w.DWORD()
        if not adv.GetTokenInformation(token,20,c.byref(elevated),c.sizeof(elevated),c.byref(needed)):raise c.WinError(c.get_last_error())
        adv.GetTokenInformation(token,25,None,0,c.byref(needed));buffer=c.create_string_buffer(needed.value)
        if not adv.GetTokenInformation(token,25,buffer,needed,c.byref(needed)):raise c.WinError(c.get_last_error())
        sid=c.cast(buffer,c.POINTER(c.c_void_p)).contents.value
        adv.GetSidSubAuthorityCount.argtypes=[c.c_void_p];adv.GetSidSubAuthorityCount.restype=c.POINTER(c.c_ubyte)
        adv.GetSidSubAuthority.argtypes=[c.c_void_p,w.DWORD];adv.GetSidSubAuthority.restype=c.POINTER(w.DWORD)
        count=adv.GetSidSubAuthorityCount(sid).contents.value;integrity=adv.GetSidSubAuthority(sid,count-1).contents.value
        adv.DuplicateToken.argtypes=[w.HANDLE,c.c_int,c.POINTER(w.HANDLE)]
        adv.CheckTokenMembership.argtypes=[w.HANDLE,c.c_void_p,c.POINTER(w.BOOL)]
        if not adv.DuplicateToken(token,2,c.byref(impersonation)):raise c.WinError(c.get_last_error())
        if not adv.ConvertStringSidToSidW('S-1-5-32-544',c.byref(admin_sid)):raise c.WinError(c.get_last_error())
        member=w.BOOL()
        if not adv.CheckTokenMembership(impersonation,admin_sid,c.byref(member)):raise c.WinError(c.get_last_error())
        return {'elevated':bool(elevated.value),'administrator_member':bool(member.value),'integrity_rid':int(integrity)}
    finally:
        if admin_sid:kernel.LocalFree(admin_sid)
        if impersonation:kernel.CloseHandle(impersonation)
        if token:kernel.CloseHandle(token)
        kernel.CloseHandle(handle)
