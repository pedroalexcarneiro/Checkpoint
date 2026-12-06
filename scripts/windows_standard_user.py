"""Inicia uma conta temporária padrão para verificar a UI realmente não elevada."""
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
        account=getattr(self,'test_account',None)
        if account is not None:account.close();self.test_account=None
        return b'',b''
    def terminate(self):
        if self.poll() is None:
            self.kernel.TerminateProcess.argtypes=[w.HANDLE,w.UINT]
            self.kernel.TerminateProcess(self.handle,1)
    kill=terminate


def start_standard_user(command,*,cwd,env):
    from windows_test_account import TestAccount
    from windows_test_desktop import DesktopAccess
    from pathlib import Path
    account=TestAccount();lease=None
    kernel,adv=libraries()
    class Startup(c.Structure):
        _fields_=[('cb',w.DWORD),('reserved',w.LPWSTR),('desktop',w.LPWSTR),('title',w.LPWSTR),
                  ('x',w.DWORD),('y',w.DWORD),('width',w.DWORD),('height',w.DWORD),('chars_x',w.DWORD),('chars_y',w.DWORD),
                  ('fill',w.DWORD),('flags',w.DWORD),('show',w.WORD),('reserved_size',w.WORD),('reserved_bytes',c.c_void_p),
                  ('stdin',w.HANDLE),('stdout',w.HANDLE),('stderr',w.HANDLE)]
    class ProcessInfo(c.Structure):_fields_=[('process',w.HANDLE),('thread',w.HANDLE),('pid',w.DWORD),('tid',w.DWORD)]
    adv.CreateProcessWithLogonW.argtypes=[w.LPCWSTR,w.LPCWSTR,w.LPCWSTR,w.DWORD,w.LPCWSTR,w.LPWSTR,w.DWORD,c.c_void_p,w.LPCWSTR,c.POINTER(Startup),c.POINTER(ProcessInfo)]
    try:
        data=Path(command[command.index('--data-dir')+1]);root=data.parent
        environment=account.environment(env,root)
        account.grant(root,'M');account.grant(Path(cwd),'RX')
        if not Path(command[0]).is_relative_to(Path(cwd)):account.grant(Path(command[0]).parent,'RX')
        lease=DesktopAccess(account.sid_string)
        startup=Startup();startup.cb=c.sizeof(startup);startup.desktop=lease.path;info=ProcessInfo()
        block=c.create_unicode_buffer('\0'.join(k+'='+v for k,v in sorted(environment.items(),key=lambda p:p[0].upper()))+'\0\0')
        line=c.create_unicode_buffer(subprocess.list2cmdline(command))
        if not adv.CreateProcessWithLogonW(account.name,'.',account.password,1,command[0],line,0x400|0x08000000,block,str(cwd),c.byref(startup),c.byref(info)):
            raise c.WinError(c.get_last_error())
        kernel.CloseHandle(info.thread)
        child=Child(info.process,kernel,c);child.desktop_access=lease;child.test_account=account;lease=None;account=None
        return child
    finally:
        if lease is not None:lease.close()
        if account is not None:account.close()


def security_state(pid):
    kernel,adv=libraries();token=w.HANDLE();impersonation=w.HANDLE();admin_sid=c.c_void_p()
    kernel.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD];kernel.OpenProcess.restype=w.HANDLE
    handle=kernel.OpenProcess(0x1000,False,pid)
    if not handle:raise c.WinError(c.get_last_error())
    try:
        if not adv.OpenProcessToken(handle,0x8,c.byref(token)):raise c.WinError(c.get_last_error())
        elevated=w.DWORD();needed=w.DWORD()
        if not adv.GetTokenInformation(token,20,c.byref(elevated),c.sizeof(elevated),c.byref(needed)):raise c.WinError(c.get_last_error())
        adv.GetTokenInformation(token,25,None,0,c.byref(needed));buffer=c.create_string_buffer(needed.value)
        if not adv.GetTokenInformation(token,25,buffer,needed,c.byref(needed)):raise c.WinError(c.get_last_error())
        sid=c.cast(buffer,c.POINTER(c.c_void_p)).contents.value
        adv.GetSidSubAuthorityCount.argtypes=[c.c_void_p];adv.GetSidSubAuthorityCount.restype=c.POINTER(c.c_ubyte)
        adv.GetSidSubAuthority.argtypes=[c.c_void_p,w.DWORD];adv.GetSidSubAuthority.restype=c.POINTER(w.DWORD)
        count=adv.GetSidSubAuthorityCount(sid).contents.value;integrity=adv.GetSidSubAuthority(sid,count-1).contents.value
        # TOKEN_QUERY suffices; do not request duplication of another user's token.
        class SidAndAttributes(c.Structure):
            _fields_=[('sid',c.c_void_p),('attributes',w.DWORD)]
        class Groups(c.Structure):
            _fields_=[('count',w.DWORD),('first',SidAndAttributes)]
        adv.GetTokenInformation(token,2,None,0,c.byref(needed))
        groups=c.create_string_buffer(needed.value)
        if not adv.GetTokenInformation(token,2,groups,needed,c.byref(needed)):raise c.WinError(c.get_last_error())
        if not adv.ConvertStringSidToSidW('S-1-5-32-544',c.byref(admin_sid)):raise c.WinError(c.get_last_error())
        adv.EqualSid.argtypes=[c.c_void_p,c.c_void_p]
        count=c.cast(groups,c.POINTER(Groups)).contents.count
        entries=(SidAndAttributes*count).from_address(c.addressof(groups)+Groups.first.offset)
        member=w.BOOL(any(adv.EqualSid(entry.sid,admin_sid) and entry.attributes & 4 and not entry.attributes & 16 for entry in entries))
        return {'elevated':bool(elevated.value),'administrator_member':bool(member.value),'integrity_rid':int(integrity)}
    finally:
        if admin_sid:kernel.LocalFree(admin_sid)
        if impersonation:kernel.CloseHandle(impersonation)
        if token:kernel.CloseHandle(token)
        kernel.CloseHandle(handle)
