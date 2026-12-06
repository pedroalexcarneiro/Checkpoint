"""Conta Windows temporária de QA; nunca distribuída nem executada no PC do dono."""
import ctypes as c
from ctypes import wintypes as w
import os
from pathlib import Path
import subprocess
from uuid import uuid4


class TestAccount:
    def __init__(self):
        self.name='cpqa'+uuid4().hex[:12];self.password='Qa!7'+uuid4().hex+'xZ9-';self.deleted=False
        self.net=c.WinDLL('netapi32');self.adv=c.WinDLL('advapi32',use_last_error=True);self.kernel=c.WinDLL('kernel32',use_last_error=True)
        class User(c.Structure):
            _fields_=[('name',w.LPWSTR),('password',w.LPWSTR),('age',w.DWORD),('privilege',w.DWORD),('home',w.LPWSTR),('comment',w.LPWSTR),('flags',w.DWORD),('script',w.LPWSTR)]
        data=User(self.name,self.password,0,1,None,'Checkpoint CI test account',0x200|0x10000,None);error=w.DWORD()
        self.net.NetUserAdd.argtypes=[w.LPCWSTR,w.DWORD,c.c_void_p,c.POINTER(w.DWORD)]
        code=self.net.NetUserAdd(None,1,c.byref(data),c.byref(error))
        if code:raise c.WinError(code)
        try:
            class Member(c.Structure):_fields_=[('name',w.LPWSTR)]
            member=Member(self.name);self.net.NetLocalGroupAddMembers.argtypes=[w.LPCWSTR,w.LPCWSTR,w.DWORD,c.c_void_p,w.DWORD]
            code=self.net.NetLocalGroupAddMembers(None,'Users',3,c.byref(member),1)
            if code not in (0,1378):raise c.WinError(code)
            size=w.DWORD(256);domain_size=w.DWORD(256);kind=w.DWORD();self.sid=c.create_string_buffer(256);domain=c.create_unicode_buffer(256)
            self.adv.LookupAccountNameW.argtypes=[w.LPCWSTR,w.LPCWSTR,c.c_void_p,c.POINTER(w.DWORD),w.LPWSTR,c.POINTER(w.DWORD),c.POINTER(w.DWORD)]
            if not self.adv.LookupAccountNameW(None,self.name,self.sid,c.byref(size),domain,c.byref(domain_size),c.byref(kind)):raise c.WinError(c.get_last_error())
            value=w.LPWSTR();self.adv.ConvertSidToStringSidW.argtypes=[c.c_void_p,c.POINTER(w.LPWSTR)]
            if not self.adv.ConvertSidToStringSidW(self.sid,c.byref(value)):raise c.WinError(c.get_last_error())
            try:self.sid_string=value.value
            finally:
                self.kernel.LocalFree.argtypes=[c.c_void_p];self.kernel.LocalFree(c.cast(value,c.c_void_p))
        except Exception:self.close();raise

    def grant(self,path,permissions):
        subprocess.run(['icacls',str(path),'/grant:r',f'*{self.sid_string}:(OI)(CI){permissions}','/T','/Q'],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)

    def environment(self,base,root):
        env=dict(base);root=Path(root);(root/'temp').mkdir(exist_ok=True)
        userenv=c.WinDLL('userenv',use_last_error=True);size=w.DWORD(1024);buffer=c.create_unicode_buffer(1024)
        userenv.GetProfilesDirectoryW.argtypes=[w.LPWSTR,c.POINTER(w.DWORD)]
        if not userenv.GetProfilesDirectoryW(buffer,c.byref(size)):raise c.WinError(c.get_last_error())
        profile=Path(buffer.value)/self.name
        env.update(USERNAME=self.name,USERDOMAIN=os.environ.get('COMPUTERNAME','.'),USERPROFILE=str(profile),
                   LOCALAPPDATA=str(profile/'AppData'/'Local'),APPDATA=str(profile/'AppData'/'Roaming'),
                   TEMP=str(root/'temp'),TMP=str(root/'temp'))
        return env

    def close(self):
        if self.deleted:return
        self.net.NetUserDel.argtypes=[w.LPCWSTR,w.LPCWSTR]
        code=self.net.NetUserDel(None,self.name)
        if code not in (0,2221):raise c.WinError(code)
        self.deleted=True;self.password=''
