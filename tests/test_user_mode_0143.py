from pathlib import Path
from contextlib import closing
import json
import os
import sqlite3
from threading import Event
from unittest.mock import Mock
import pytest
from checkpoint.database import Database
from checkpoint.library import Library
from checkpoint.test_copy import prepare_test_copy,activate_test_vault,MARKER


def test_copy_rewrites_assets_outputs_saves_and_preserves_original(folder):
    source=folder/'original';source.mkdir();db=Database(source/'checkpoint.sqlite');lib=Library(db)
    art=source/'avatar.png';art.write_bytes(b'avatar')
    external=folder/'external';external.mkdir();photo=external/'photo.png';photo.write_bytes(b'photo')
    saves=source/'saves';saves.mkdir();(saves/'game.sav').write_bytes(b'save')
    identity=lib.save_game({'title':'Zelda','cover':str(art)})
    lib.add_media(identity,photo,'Legenda preservada')
    lib.set_setting('profile.banner',str(art));lib.set_setting('profile.favorites',[{'title':'Zelda','cover':str(art)}])
    lib.set_setting('captures',str(external));lib.set_setting('downloads',str(external))
    lib.set_setting('downloads.pending.1',{'partial':str(external/'partial')})
    with lib.sql:lib.sql.execute('INSERT INTO save_configurations(game_id,directory,patterns_json) VALUES(?,?,?)',(identity,str(saves),'["*.sav"]'))
    db.close();before=(source/'checkpoint.sqlite').read_bytes()
    dest=folder/'test';prepare_test_copy(source,dest)
    assert (source/'checkpoint.sqlite').read_bytes()==before
    copied=Database(dest/'checkpoint.sqlite');other=Library(copied)
    assert Path(other.get(identity)['cover']).read_bytes()==b'avatar'
    assert Path(other.setting('profile.banner')).read_bytes()==b'avatar'
    assert Path(other.setting('profile.favorites')[0]['cover']).read_bytes()==b'avatar'
    row=other.sql.execute('SELECT * FROM media_files').fetchone()
    assert Path(row['path']).is_relative_to(dest.resolve()) and Path(row['path']).read_bytes()==b'photo'
    assert row['caption']=='Legenda preservada'
    assert Path(other.setting('captures')).is_relative_to(dest.resolve())
    save_dir=Path(other.sql.execute('SELECT directory FROM save_configurations').fetchone()[0])
    assert save_dir.is_relative_to(dest.resolve()) and (save_dir/'game.sav').read_bytes()==b'save'
    assert other.setting('downloads.pending.1') is None
    Path(row['path']).unlink();assert photo.read_bytes()==b'photo'
    copied.close()
    assert prepare_test_copy(source,dest)==dest.resolve()


def test_copy_preserves_live_wal_and_rejects_overlap_or_unknown_destination(folder):
    source=folder/'original';source.mkdir();db=Database(source/'checkpoint.sqlite');lib=Library(db)
    identity=lib.save_game({'title':'Dados no WAL'})
    dest=folder/'copy';prepare_test_copy(source,dest)
    with closing(sqlite3.connect(dest/'checkpoint.sqlite')) as copied:
        assert copied.execute('SELECT title FROM games WHERE id=?',(identity,)).fetchone()[0]=='Dados no WAL'
    for bad in (source,source/'nested',folder):
        with pytest.raises(ValueError):prepare_test_copy(source,bad)
    unknown=folder/'unknown';unknown.mkdir();(unknown/'keep.txt').write_text('keep')
    with pytest.raises(ValueError):prepare_test_copy(source,unknown)
    assert (unknown/'keep.txt').read_text()=='keep';db.close()


def test_copy_cancel_never_publishes_partial_directory(folder):
    source=folder/'original';source.mkdir();db=Database(source/'checkpoint.sqlite');Library(db).save_game({'title':'Preservar'});db.close()
    event=Event();event.set()
    with pytest.raises(ValueError,match='cancelada'):prepare_test_copy(source,folder/'test',cancel=event)
    assert not (folder/'test').exists() and (source/'checkpoint.sqlite').is_file()
    assert not list(folder.glob('.checkpoint-test-*'))


def test_isolated_credentials_never_read_or_overwrite_original_vault(folder,monkeypatch):
    from checkpoint.credentials import CredentialVault,SERVICE
    monkeypatch.delenv('CHECKPOINT_TEST_VAULT',raising=False)
    backend=Mock();normal=CredentialVault(backend);normal.get('steam');backend.get_password.assert_called_once_with(SERVICE,'steam')
    backend.reset_mock();activate_test_vault(folder)
    test=CredentialVault(backend);test.get('steam');test.set('steam','test-value');test.delete('steam')
    assert test.service!=SERVICE and test.migrate_legacy()==0
    assert all(call.args[0]!=SERVICE for call in backend.mock_calls if call.args)
    monkeypatch.delenv('CHECKPOINT_TEST_VAULT')


def test_launch_only_elevates_after_windows_reports_740(library,folder,monkeypatch):
    from checkpoint.launcher import Launcher
    identity=library.save_game({'title':'Jogo'});exe=folder/'game.exe';exe.write_bytes(b'fixture')
    error=OSError('requires elevation');error.winerror=740
    process=Mock(pid=42);process.poll.return_value=None
    broker=Mock(return_value=process)
    monkeypatch.setattr('checkpoint.privileged_operations.launch_elevated',broker)
    monkeypatch.setattr('checkpoint.launcher.subprocess.Popen',Mock(side_effect=error))
    monkeypatch.setattr('sys.platform','win32')
    launcher=Launcher(library);session=launcher.start_command(identity,[str(exe)],True)
    assert broker.call_count==1 and launcher.active_session(identity)==session
    assert library.sql.execute('SELECT pid FROM play_sessions WHERE id=?',(session,)).fetchone()[0]==42


def test_unrelated_launch_failure_and_cancel_never_create_session(library,folder,monkeypatch):
    from checkpoint.launcher import Launcher
    identity=library.save_game({'title':'Jogo'});launcher=Launcher(library)
    broker=Mock(side_effect=ValueError('Permissão cancelada'))
    monkeypatch.setattr('checkpoint.privileged_operations.launch_elevated',broker)
    error=OSError('missing');error.winerror=2
    popen=Mock(side_effect=error);monkeypatch.setattr('checkpoint.launcher.subprocess.Popen',popen)
    monkeypatch.setattr('sys.platform','win32')
    with pytest.raises(OSError):launcher.start_command(identity,[str(folder/'missing.exe')],True)
    assert not broker.called
    error.winerror=740
    with pytest.raises(ValueError,match='cancelada'):launcher.start_command(identity,[str(folder/'game.exe')],True)
    assert library.sql.execute('SELECT count(*) FROM play_sessions').fetchone()[0]==0


def test_privileged_protocol_refuses_arbitrary_operations_and_reused_pid(folder,monkeypatch):
    from checkpoint.privileged_operations import execute
    for index,payload in enumerate([{'operation':'shell','pid':42,'token':'old'}, {'operation':'close-window','pid':42,'token':'old'}]):
        root=folder/str(index);root.mkdir();request=root/'request.json';request.write_text(json.dumps(payload))
        monkeypatch.setattr('checkpoint.process_liveness.process_token',lambda pid:'new')
        assert execute(request)==0
        assert json.loads((root/'response.json').read_text())['ok'] is False


def test_frozen_test_marker_defaults_to_copy_next_to_extracted_folder(folder):
    import subprocess,sys
    root=folder/'profile'/'Checkpoint';root.mkdir(parents=True)
    db=Database(root/'checkpoint.sqlite');Library(db).save_game({'title':'Biblioteca original'});db.close()
    executable=folder/'unpacked'/'Checkpoint'/'Checkpoint.exe';executable.parent.mkdir(parents=True);executable.write_bytes(b'fixture')
    (executable.parent/'TEST-BUILD.json').write_text('{"isolated_test":true}')
    original=(root/'checkpoint.sqlite').read_bytes()
    code=r'''
import os,sys
from pathlib import Path
import checkpoint.app as entry
from PySide6.QtWidgets import QApplication
exe=Path(sys.argv[1]);expected=exe.parent.parent/'Dados-teste'
class Window:
 def __init__(self,library):
  assert library.db.path.resolve()==(expected/'checkpoint.sqlite').resolve()
  assert library.games()[0]['title']=='Biblioteca original'
  assert os.environ['CHECKPOINT_TEST_VAULT'].startswith('Checkpoint-Test-')
 def setWindowTitle(self,title):assert title=='Checkpoint — Teste isolado'
 def show(self):pass
entry.MainWindow=Window
QApplication.exec=lambda self:0
sys.frozen=True;sys.executable=str(exe);sys.argv=[str(exe)]
assert entry.main()==0
assert (expected/'.checkpoint-test-copy.json').is_file()
'''
    result=subprocess.run([sys.executable,'-c',code,str(executable)],cwd=Path(__file__).resolve().parents[1],env={**os.environ,'LOCALAPPDATA':str(root.parent),'QT_QPA_PLATFORM':'offscreen'},capture_output=True,text=True,timeout=30)
    assert result.returncode==0,result.stdout+result.stderr
    assert (root/'checkpoint.sqlite').read_bytes()==original
    # Reabrir deve usar a cópia mesmo com LOCALAPPDATA apontando para outro perfil.
    result=subprocess.run([sys.executable,'-c',code,str(executable)],cwd=Path(__file__).resolve().parents[1],env={**os.environ,'LOCALAPPDATA':str(folder/'another-profile'),'QT_QPA_PLATFORM':'offscreen'},capture_output=True,text=True,timeout=30)
    assert result.returncode==0,result.stdout+result.stderr
    source_code=code.replace('sys.frozen=True;','sys.frozen=False;').replace('sys.argv=[str(exe)]',"sys.argv=[str(exe),'--data-dir',str(expected)]")
    result=subprocess.run([sys.executable,'-c',source_code,str(executable)],cwd=Path(__file__).resolve().parents[1],env={**os.environ,'LOCALAPPDATA':str(folder/'another-profile'),'QT_QPA_PLATFORM':'offscreen'},capture_output=True,text=True,timeout=30)
    assert result.returncode==0,result.stdout+result.stderr


def test_cancelling_mid_file_keeps_source_and_removes_partial_copy(folder):
    source=folder/'original';source.mkdir();db=Database(source/'checkpoint.sqlite');Library(db).save_game({'title':'Teste'});db.close()
    data=b'fixture'*400000;(source/'large.bin').write_bytes(data);event=Event()
    with pytest.raises(ValueError,match='cancelada'):
        prepare_test_copy(source,folder/'test',cancel=event,progress=lambda *_:event.set())
    assert (source/'large.bin').read_bytes()==data and not (folder/'test').exists()
    assert not list(folder.glob('.checkpoint-test-*'))


def test_existing_snapshot_cannot_alias_original_database(folder):
    source=folder/'original';source.mkdir();db=Database(source/'checkpoint.sqlite');Library(db).save_game({'title':'Preservar'});db.close()
    dest=folder/'copy';prepare_test_copy(source,dest)
    (dest/'checkpoint.sqlite').unlink()
    os.link(source/'checkpoint.sqlite',dest/'checkpoint.sqlite')
    with pytest.raises(ValueError,match='link'):prepare_test_copy(source,dest)
