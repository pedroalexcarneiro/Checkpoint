"""Acesso temporário ao desktop do CI para o mesmo SID em token padrão."""
import ctypes as c
from ctypes import wintypes as w
from checkpoint.elevation import WindowsElevationApi


class DesktopAccess:
    def __init__(self,user_sid=None):
        self.user=c.WinDLL('user32',use_last_error=True);self.adv=c.WinDLL('advapi32',use_last_error=True)
        self.kernel=c.WinDLL('kernel32',use_last_error=True);self.saved=[]
        self.user.GetProcessWindowStation.restype=w.HANDLE
        self.user.GetThreadDesktop.argtypes=[w.DWORD];self.user.GetThreadDesktop.restype=w.HANDLE
        self.user.GetUserObjectInformationW.argtypes=[w.HANDLE,c.c_int,c.c_void_p,w.DWORD,c.POINTER(w.DWORD)]
        self.user.OpenWindowStationW.argtypes=[w.LPCWSTR,w.BOOL,w.DWORD];self.user.OpenWindowStationW.restype=w.HANDLE
        self.user.OpenDesktopW.argtypes=[w.LPCWSTR,w.DWORD,w.BOOL,w.DWORD];self.user.OpenDesktopW.restype=w.HANDLE
        self.user.CloseWindowStation.argtypes=[w.HANDLE];self.user.CloseDesktop.argtypes=[w.HANDLE]
        self.user.GetUserObjectSecurity.argtypes=[w.HANDLE,c.POINTER(w.DWORD),c.c_void_p,w.DWORD,c.POINTER(w.DWORD)]
        self.user.SetUserObjectSecurity.argtypes=[w.HANDLE,c.POINTER(w.DWORD),c.c_void_p]
        def name(handle):
            size=w.DWORD();self.user.GetUserObjectInformationW(handle,2,None,0,c.byref(size));buffer=c.create_unicode_buffer(max(1,size.value//2))
            if not self.user.GetUserObjectInformationW(handle,2,buffer,size,c.byref(size)):raise c.WinError(c.get_last_error())
            return buffer.value
        station=name(self.user.GetProcessWindowStation());desktop=name(self.user.GetThreadDesktop(self.kernel.GetCurrentThreadId()))
        self.path=station+chr(92)+desktop
        sid=c.c_void_p()
        self.adv.ConvertStringSidToSidW.argtypes=[w.LPCWSTR,c.POINTER(c.c_void_p)]
        self.kernel.LocalFree.argtypes=[c.c_void_p]
        if not self.adv.ConvertStringSidToSidW(user_sid or WindowsElevationApi().user_sid(),c.byref(sid)):raise c.WinError(c.get_last_error())
        try:
            for handle,kind,rights in ((self.user.OpenWindowStationW(station,False,0x60000),'station',0xF037F),
                                       (self.user.OpenDesktopW(desktop,0,False,0x60000),'desktop',0xF01FF)):
                if not handle:raise c.WinError(c.get_last_error())
                self._grant(handle,kind,rights,sid)
        except Exception:self.close();raise
        finally:self.kernel.LocalFree(sid)

    def _grant(self,handle,kind,rights,sid):
        info=w.DWORD(4);size=w.DWORD()
        self.user.GetUserObjectSecurity(handle,c.byref(info),None,0,c.byref(size))
        original=c.create_string_buffer(size.value)
        if not self.user.GetUserObjectSecurity(handle,c.byref(info),original,size,c.byref(size)):raise c.WinError(c.get_last_error())
        self.saved.append((handle,kind,original))
        present=w.BOOL();defaulted=w.BOOL();old=c.c_void_p();new=c.c_void_p()
        self.adv.GetSecurityDescriptorDacl.argtypes=[c.c_void_p,c.POINTER(w.BOOL),c.POINTER(c.c_void_p),c.POINTER(w.BOOL)]
        if not self.adv.GetSecurityDescriptorDacl(original,c.byref(present),c.byref(old),c.byref(defaulted)):raise c.WinError(c.get_last_error())
        class Trustee(c.Structure):_fields_=[('multiple',c.c_void_p),('operation',c.c_int),('form',c.c_int),('kind',c.c_int),('name',c.c_void_p)]
        class Access(c.Structure):_fields_=[('permissions',w.DWORD),('mode',w.DWORD),('inheritance',w.DWORD),('trustee',Trustee)]
        access=Access(rights,1,0,Trustee(None,0,0,1,sid))
        self.adv.SetEntriesInAclW.argtypes=[w.ULONG,c.POINTER(Access),c.c_void_p,c.POINTER(c.c_void_p)]
        error=self.adv.SetEntriesInAclW(1,c.byref(access),old,c.byref(new))
        if error:raise c.WinError(error)
        try:
            descriptor=c.create_string_buffer(64)
            self.adv.InitializeSecurityDescriptor.argtypes=[c.c_void_p,w.DWORD]
            self.adv.SetSecurityDescriptorDacl.argtypes=[c.c_void_p,w.BOOL,c.c_void_p,w.BOOL]
            if not self.adv.InitializeSecurityDescriptor(descriptor,1) or not self.adv.SetSecurityDescriptorDacl(descriptor,True,new,False):raise c.WinError(c.get_last_error())
            if not self.user.SetUserObjectSecurity(handle,c.byref(info),descriptor):raise c.WinError(c.get_last_error())
        finally:self.kernel.LocalFree(new)

    def close(self):
        while self.saved:
            handle,kind,original=self.saved.pop();info=w.DWORD(4)
            if not self.user.SetUserObjectSecurity(handle,c.byref(info),original):raise c.WinError(c.get_last_error())
            (self.user.CloseDesktop if kind=='desktop' else self.user.CloseWindowStation)(handle)
