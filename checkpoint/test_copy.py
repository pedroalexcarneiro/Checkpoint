"""Snapshot local para teste: SQLite online, arquivos copiados e caminhos isolados."""
from contextlib import closing
from hashlib import sha256
import fnmatch
import json
import os
from pathlib import Path
import shutil
import sqlite3
from uuid import uuid4

MARKER='.checkpoint-test-copy.json'
EXCLUDE=('credentials*.json','token*.json','client_secret*.json','.env','.env.*','*.lock','*.log','*-wal','*-shm')
PATH_COLUMNS={'games':('cover','banner','logo'), 'media_files':('path',), 'artwork_assets':('local_path',),
              'game_files':('local_path',), 'save_backups':('path',)}


def _linked(path):
    return path.is_symlink() or (hasattr(path,'is_junction') and path.is_junction())


def prepare_test_copy(source,destination,*,cancel=None,progress=None):
    """Nunca abre Database na origem nem altera sua configuração ou seu cofre."""
    from .data_migration import DATABASE_NAME,LEGACY_DATABASE,verify_database
    source=Path(source).expanduser().resolve();destination=Path(destination).expanduser().resolve()
    if source==destination or source in destination.parents or destination in source.parents:
        raise ValueError('A cópia de teste precisa ficar fora da pasta original.')
    if destination.exists():
        marker=destination/MARKER
        if not marker.is_file():raise ValueError('O destino já existe sem identificação de teste. Use uma pasta nova.')
        receipt=json.loads(marker.read_text(encoding='utf-8'))
        copied_database=destination/DATABASE_NAME
        if not isinstance(receipt,dict) or receipt.get('source')!=str(source) or not copied_database.is_file():
            raise ValueError('Esta cópia não corresponde à origem escolhida. Use outra pasta.')
        if _linked(copied_database) or copied_database.stat().st_nlink!=1:
            raise ValueError('O banco de teste é um link. Use uma cópia independente em pasta nova.')
        return destination
    database=source/DATABASE_NAME
    if not database.is_file():database=source/LEGACY_DATABASE
    if not database.is_file():raise ValueError('Não encontrei o banco original. Escolha a pasta de dados do Checkpoint.')
    def check():
        if cancel is not None and cancel.is_set():raise ValueError('Preparação da cópia cancelada. Os dados originais foram preservados.')
    source_paths={};mapped={};missing=[]
    def schedule(path,relative):
        path=Path(path).expanduser().absolute()
        relative=Path(relative)
        if relative.is_absolute() or '..' in relative.parts:raise ValueError('Caminho de cópia inválido.')
        if _linked(path):raise ValueError('A cópia encontrou um link ou junção. Use arquivos locais na origem.')
        if path.is_file():source_paths[relative]=path
        else:missing.append(str(path))
        mapped.setdefault(str(path.resolve()),relative)
        return str(destination/relative)
    def tree(folder,relative):
        if not folder.is_dir():return
        for parent,dirs,files in os.walk(folder,followlinks=False):
            check();parent=Path(parent)
            dirs[:]=[name for name in dirs if not _linked(parent/name) and name not in ('jobs','updates')]
            for name in files:
                path=parent/name
                if path==database or any(fnmatch.fnmatch(name.lower(),p) for p in EXCLUDE):continue
                if _linked(path):continue
                schedule(path,Path(relative)/path.relative_to(folder))
    tree(source,Path())
    destination.parent.mkdir(parents=True,exist_ok=True)
    staging=destination.parent/('.checkpoint-test-'+uuid4().hex);staging.mkdir(mode=0o700)
    try:
        target=staging/DATABASE_NAME
        with closing(sqlite3.connect(database.as_uri()+'?mode=ro',uri=True)) as original, closing(sqlite3.connect(target)) as copy:
            original.backup(copy,pages=256,progress=lambda *_:check())
            verify_database(copy)
            tables={r[0] for r in copy.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not {'games','settings'}.issubset(tables):raise ValueError('A origem não contém uma biblioteca Checkpoint válida.')
            settings={}
            if 'settings' in tables:
                for key,value in copy.execute('SELECT key,value FROM settings'):
                    try:settings[key]=json.loads(value)
                    except (TypeError,ValueError):pass
            def file_path(value,category):
                if not isinstance(value,str) or not value:return value
                path=Path(value).expanduser().resolve()
                if str(path) in mapped:return str(destination/mapped[str(path)])
                try:relative=path.relative_to(source)
                except ValueError:relative=Path(category)/sha256(str(path.parent).encode()).hexdigest()[:20]/path.name
                return schedule(path,relative)
            # Destinos de escrita passam a pertencer à cópia, inclusive os que
            # antes estavam em Downloads ou em outra pasta fora do diretório raiz.
            folders={}
            for key,name in (('captures','captures'),('downloads','downloads'),('save_backups','save-backups')):
                value=settings.get(key)
                if isinstance(value,str) and value:folders[Path(value).expanduser().resolve()]=Path(name)
                settings[key]=str(destination/name)
            capture_source=next((p for p,r in folders.items() if r==Path('captures')),source/'captures')
            known=settings.get('memories.managed_folders',{})
            if isinstance(known,dict):
                for identity,name in known.items():
                    if isinstance(name,str) and name.startswith(f'Jogo {identity} - ') and '/' not in name and '\\' not in name:
                        tree(capture_source/name,Path('captures')/name)
            def asset(value,category):
                if isinstance(value,list):return [asset(v,category) for v in value]
                if isinstance(value,dict):return {k:file_path(v,category) if k in ('cover','banner','avatar','avatar_original') else asset(v,category) for k,v in value.items()}
                return value
            def internal_paths(value):
                if isinstance(value,list):return [internal_paths(v) for v in value]
                if isinstance(value,dict):return {k:internal_paths(v) for k,v in value.items()}
                if isinstance(value,str) and Path(value).is_absolute():
                    try:return str(destination/Path(value).resolve().relative_to(source))
                    except ValueError:pass
                return value
            settings={key:value for key,value in settings.items() if not key.startswith('downloads.pending.')}
            copy.execute("DELETE FROM settings WHERE key LIKE 'downloads.pending.%'")
            settings['downloads.transfers']=[]
            for key in list(settings):
                if key.startswith('profile.'):
                    settings[key]=(file_path(settings[key],'profile') if key in ('profile.avatar','profile.avatar_original','profile.banner') else asset(settings[key],'profile'))
            for table,fields in PATH_COLUMNS.items():
                if table not in tables:continue
                for field in fields:
                    for identity,value in copy.execute(f'SELECT rowid,{field} FROM {table}').fetchall():
                        replacement=file_path(value,table)
                        if replacement!=value:copy.execute(f'UPDATE {table} SET {field}=? WHERE rowid=?',(replacement,identity))
            for table in ('games','emulators'):
                if table in tables:
                    for identity,value in copy.execute(f'SELECT rowid,executable FROM {table}').fetchall():
                        replacement=internal_paths(value)
                        if replacement!=value:copy.execute(f'UPDATE {table} SET executable=? WHERE rowid=?',(replacement,identity))
            # Fontes de saves também são cópias; restaurar na versão de teste
            # não pode gravar sobre os saves da instalação normal.
            if 'save_configurations' in tables:
                for identity,directory,patterns in copy.execute('SELECT id,directory,patterns_json FROM save_configurations').fetchall():
                    relative=Path('test-saves')/str(identity);folder=Path(directory).expanduser().resolve()
                    if folder.is_dir():
                        for pattern in json.loads(patterns):
                            if not isinstance(pattern,str) or Path(pattern).is_absolute() or '..' in Path(pattern).parts:continue
                            for path in folder.glob(pattern):
                                check()
                                if path.is_file() and not _linked(path):schedule(path,relative/path.relative_to(folder))
                    (staging/relative).mkdir(parents=True,exist_ok=True)
                    copy.execute('UPDATE save_configurations SET directory=? WHERE id=?',(str(destination/relative),identity))
            if 'play_sessions' in tables:copy.execute("UPDATE play_sessions SET state='interrupted' WHERE state='active'")
            settings={key:internal_paths(value) for key,value in settings.items()}
            for key,value in settings.items():
                copy.execute('INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value',(key,json.dumps(value,ensure_ascii=False)))
            copy.commit();verify_database(copy)
        total=sum(path.stat().st_size for path in source_paths.values())
        if shutil.disk_usage(destination.parent).free<total+16*1024*1024:
            raise ValueError('Espaço insuficiente para copiar os arquivos associados. Escolha uma pasta com mais espaço.')
        completed=0
        for relative,path in source_paths.items():
            check();out=staging/relative;out.parent.mkdir(parents=True,exist_ok=True)
            before=path.stat()
            with path.open('rb') as inp,out.open('xb') as stream:
                while chunk:=inp.read(1024*1024):
                    check();stream.write(chunk);completed+=len(chunk)
                    if progress:progress(completed,total)
            after=path.stat()
            if before.st_size!=after.st_size or before.st_mtime_ns!=after.st_mtime_ns:
                raise ValueError('Um arquivo da origem mudou durante a cópia. Feche a instalação atual e tente novamente.')
        for name in ('captures','downloads','save-backups'):(staging/name).mkdir(exist_ok=True)
        receipt={'source':str(source),'database':DATABASE_NAME,'files':len(source_paths),'bytes':completed,'missing_files':len(missing),'isolated':True}
        (staging/MARKER).write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
        check()
        if destination.exists():raise ValueError('O destino apareceu durante a preparação. Nada foi substituído.')
        staging.rename(destination)
        return destination
    finally:
        if staging.exists():shutil.rmtree(staging)


def activate_test_vault(directory):
    os.environ['CHECKPOINT_TEST_VAULT']='Checkpoint-Test-'+sha256(str(Path(directory).resolve()).encode()).hexdigest()[:20]


def copy_with_progress(source,destination,parent=None):
    from threading import Event
    from PySide6.QtCore import Signal
    from PySide6.QtWidgets import QDialog,QVBoxLayout,QLabel,QProgressBar,QPushButton
    from .jobs import Job
    class Progress(QDialog):
        progressed=Signal(object,object)
        def reject(self):
            cancel.set();self.label.setText('Cancelando a preparação…');self.button.setEnabled(False)
    cancel=Event();result=[];errors=[];dialog=Progress(parent);dialog.setWindowTitle('Preparar teste isolado')
    layout=QVBoxLayout(dialog);dialog.label=QLabel('Preparando uma cópia dos dados. A origem será preservada.');layout.addWidget(dialog.label)
    bar=QProgressBar();bar.setRange(0,0);layout.addWidget(bar)
    dialog.button=QPushButton('Cancelar');dialog.button.clicked.connect(dialog.reject);layout.addWidget(dialog.button)
    def update(done,total):
        bar.setRange(0,1000);bar.setValue(round(done*1000/max(1,total)))
        dialog.label.setText('Copiando os arquivos para a pasta de teste…')
    dialog.progressed.connect(update)
    job=Job(lambda:prepare_test_copy(source,destination,cancel=cancel,progress=lambda a,b:dialog.progressed.emit(a,b)),dialog)
    def success(value):result.append(value);dialog.done(QDialog.Accepted)
    def failure(message):errors.append(message);dialog.done(QDialog.Rejected)
    job.succeeded.connect(success);job.failed.connect(failure);job.start();dialog.exec();job.wait()
    if errors:raise ValueError(errors[0])
    return result[0]
