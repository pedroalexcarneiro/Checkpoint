import json
from pathlib import Path
from PySide6.QtWidgets import (QDialog,QWidget,QVBoxLayout,QHBoxLayout,QFormLayout,QLineEdit,QPushButton,QListWidget,QListWidgetItem,QFileIconProvider,QFileDialog,QMessageBox)
from .ui_components import text,action
from PySide6.QtCore import QFileInfo,QSize,Qt
from .design_system import CardSurface,AdaptiveColumns

class EmulatorProfiles(QWidget):
    def __init__(self,library,parent=None):
        super().__init__(parent); self.library=library; self.rows=[]; self.selected_id=None
        self.setObjectName('emulatorProfiles')
        layout=QVBoxLayout(self);layout.setContentsMargins(0,0,0,0);layout.setSpacing(12)
        profiles=CardSurface();profiles_layout=QVBoxLayout(profiles);profiles_layout.setContentsMargins(18,18,18,18);profiles_layout.setSpacing(12)
        toolbar=QHBoxLayout();toolbar.addWidget(text('Perfis','sectionTitle'));toolbar.addStretch();toolbar.addWidget(action('Novo perfil',self.reset));profiles_layout.addLayout(toolbar)
        self.list=QListWidget();self.list.setAccessibleName('Perfis de emuladores');self.list.setMinimumHeight(280);self.list.setMaximumHeight(420)
        self.list.setIconSize(QSize(36,36));self.list.setSpacing(5)
        profiles_layout.addWidget(self.list,1); self.list.currentRowChanged.connect(self.select)
        self.state=text('','muted');profiles_layout.addWidget(self.state)
        editor=CardSurface();editor_layout=QVBoxLayout(editor);editor_layout.setContentsMargins(20,20,20,20)
        editor_layout.addWidget(text('Configuração do perfil','cardTitle'))
        form=QFormLayout();form.setHorizontalSpacing(18);form.setVerticalSpacing(12)
        self.name=QLineEdit(); self.platform=QLineEdit(); self.executable=QLineEdit(); self.arguments=QLineEdit('["{rom}"]'); self.extensions=QLineEdit()
        executable_row=QHBoxLayout();executable_row.setSpacing(10);executable_row.addWidget(self.executable,1);executable_row.addWidget(action('Escolher executável',self.choose))
        for title,widget in [('Nome',self.name),('Plataforma',self.platform),('Executável',executable_row),('Argumentos (lista JSON)',self.arguments),('Extensões separadas por vírgula',self.extensions)]: form.addRow(title,widget)
        editor_layout.addLayout(form)
        self.name.setPlaceholderText('Nome do emulador');self.platform.setPlaceholderText('Plataforma')
        self.extensions.setPlaceholderText('.nds, .gba…')
        actions=QHBoxLayout();actions.setSpacing(12);actions.addStretch()
        self.remove_button=action('Remover perfil',self.remove);self.remove_button.setEnabled(False);actions.addWidget(self.remove_button)
        actions.addWidget(action('Salvar perfil',self.save,True))
        editor_layout.addLayout(actions)
        layout.addWidget(AdaptiveColumns(profiles,editor,(2,3),breakpoint=780)); self.refresh()

    def refresh(self):
        self.rows=[dict(r) for r in self.library.sql.execute('SELECT p.*,e.name,e.executable FROM emulator_profiles p JOIN emulators e ON e.id=p.emulator_id')]
        self.list.clear()
        for row in self.rows:
            missing=not Path(row['executable']).is_file()
            item=QListWidgetItem(row['name']+'\n'+row['platform']+(' · Executável ausente' if missing else ''))
            item.setSizeHint(QSize(0,66))
            from .icons import lucide_icon
            from .design_system import colors
            icon=QFileIconProvider().icon(QFileInfo(row['executable'])) if not missing else lucide_icon('library',colors()['muted'],36)
            item.setIcon(icon);item.setToolTip(row['executable'])
            self.list.addItem(item)
        self.state.setText('' if self.rows else 'Nenhum perfil. Escolha Novo perfil para configurar um emulador.')
    def select(self,index):
        if index<0: return
        row=self.rows[index]; self.selected_id=row['id']
        self.remove_button.setEnabled(True)
        for key,widget in [('name',self.name),('platform',self.platform),('executable',self.executable),('arguments_json',self.arguments),('extensions',self.extensions)]: widget.setText(row[key])
    def choose(self):
        path,_=QFileDialog.getOpenFileName(self,'Emulador','','Executável (*.exe);;Todos (*)')
        if path: self.executable.setText(path)
    def reset(self):
        self.selected_id=None; self.list.setCurrentRow(-1);self.list.clearSelection();self.remove_button.setEnabled(False)
        for widget in [self.name,self.platform,self.executable,self.extensions]: widget.clear()
        self.arguments.setText('["{rom}"]')
    def save(self):
        try:
            from .local_rom import canonical_platform,extension_set
            args=json.loads(self.arguments.text())
            platform=canonical_platform(self.platform.text())
            extensions=', '.join(sorted(extension_set(self.extensions.text(),strict=True)))
            if not self.name.text().strip() or not platform: raise ValueError('Nome e plataforma são obrigatórios.')
            if not extensions:raise ValueError('Informe as extensões aceitas por este perfil.')
            if not Path(self.executable.text()).is_file(): raise ValueError('Executável não encontrado.')
            if not isinstance(args,list) or not all(isinstance(a,str) for a in args) or not any('{rom}' in a for a in args): raise ValueError('Informe uma lista JSON de argumentos contendo {rom}.')
            with self.library.sql:
                if self.selected_id:
                    row=next(r for r in self.rows if r['id']==self.selected_id)
                    self.library.sql.execute('UPDATE emulators SET name=?,executable=? WHERE id=?',(self.name.text().strip(),self.executable.text(),row['emulator_id']))
                    self.library.sql.execute('UPDATE emulator_profiles SET platform=?,arguments_json=?,extensions=? WHERE id=?',(platform,json.dumps(args),extensions,self.selected_id))
                else:
                    emulator=self.library.sql.execute('INSERT INTO emulators(name,executable) VALUES(?,?)',(self.name.text().strip(),self.executable.text())).lastrowid
                    self.library.sql.execute('INSERT INTO emulator_profiles(emulator_id,platform,arguments_json,extensions) VALUES(?,?,?,?)',(emulator,platform,json.dumps(args),extensions))
            self.refresh(); self.reset()
        except (ValueError,TypeError) as error: QMessageBox.warning(self,'Perfil inválido',str(error))

    def remove(self):
        if self.selected_id is None:return
        linked=self.library.sql.execute('SELECT count(*) FROM rom_versions WHERE profile_id=?',(self.selected_id,)).fetchone()[0]
        if linked:
            self.state.setText('Perfil usado por '+str(linked)+' vínculo(s). Selecione outro perfil na execução dessas ROMs antes de remover.')
            return
        if QMessageBox.question(self,'Remover perfil','Remover somente esta configuração? Emulador, ROMs e saves serão preservados.')!=QMessageBox.Yes:return
        with self.library.sql:self.library.sql.execute('DELETE FROM emulator_profiles WHERE id=?',(self.selected_id,))
        self.refresh();self.reset()


class EmulatorDialog(QDialog):
    def __init__(self,library,parent=None):
        super().__init__(parent);self.setWindowTitle('Perfis de emuladores');self.resize(720,620)
        from .dialog_style import prepare_dialog
        prepare_dialog(self)
        layout=QVBoxLayout(self)
        from .design_system import dialog_heading
        dialog_heading(layout,'Perfis de emuladores',name='settings')
        self.editor=EmulatorProfiles(library,self);layout.addWidget(self.editor)
        layout.addWidget(action('Fechar',self.reject))

from .dialog_style import AppMessages as QMessageBox
