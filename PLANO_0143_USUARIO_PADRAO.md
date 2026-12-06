# Build de teste 0.1.43 — usuário padrão e cópia isolada

Pedido: interface como usuário comum, elevação somente por operação e teste em
pasta separada com cópia dos dados. Base 120eda6 (0.1.42), branch própria
feat/0143-user-mode-test. Não publicar release/tag nem atualizar main.

## Comportamento

- Removido o handoff UAC de app.main. Manifesto do executável marcado asInvoker.
- Iniciar jogo tenta Popen normal. Somente erro Windows 740 aciona ShellExecuteEx
  com runas para aquele executável, mantendo a UI e o banco no usuário original.
- Fechar janela/capturar só podem pedir um auxiliar após erro real de acesso
  negado (5/HRESULT 80070005). Falhas genéricas, quadros vazios e arquivos sem
  acesso não promovem toda a interface. Escolher pasta gravável continua a
  solução para destinos protegidos; não foi criado um executor genérico elevado.
- Auxiliar aceita somente close-window/capture-window, valida PID + criação,
  recusa ações arbitrárias e escreve apenas respostas/PNG novos em pasta
  temporária. Não abre SQL, cofre ou MainWindow. Cancelar UAC preserva a UI e
  não cria sessão fictícia. O prompt de consentimento real não é automatizado.

## Teste separado

O build -IsolatedTestBuild inclui TEST-BUILD.json, Abrir-teste.cmd e
COMO-TESTAR.txt. Abrir o próprio Checkpoint.exe também entra no modo isolado.
Primeira abertura cria Dados-teste ao lado da pasta Checkpoint extraída.
Busca a origem em LOCALAPPDATA/Checkpoint, com compatibilidade legada centralizada
em data_migration; se necessário abre seletor da pasta original. --copy-data-from
permite escolher origem explícita. Destinos existentes desconhecidos e
sobreposição com a origem são recusados. Cópias existentes identificadas são
reutilizadas, sem sincronizar ou sobrescrever a origem.

Snapshot SQL pelo backup online com conexão somente leitura, integridade
conferida, publicação por staging. Arquivos associados externos também são
copiados. Referências a artes, perfil, mídias, ROMs e backups são remapeadas;
destinos de capturas/downloads/backups e fontes configuradas de saves ficam na
cópia. Transientes de downloads são limpos e sessões ativas tornam-se
interrompidas somente na cópia. Links/junções não são percorridos ao copiar
pastas; um banco de teste que seja link/hardlink é recusado. Credenciais JSON,
logs, locks e sidecars WAL/SHM não são copiados como arquivos comuns. Progresso e
cancelamento disponíveis; erro/cancelamento remove staging e preserva a origem.

O cofre usa serviço Checkpoint-Test-<hash do destino>, herdado pelos workers,
sem migrar ou modificar as credenciais normais. A cópia pode exigir configurar
novamente suas conexões. Não houve acesso a dados pessoais ou cofre real.
O PC vinculado apareceu offline; a preparação real será local, na primeira
abertura, e não foi executada remotamente no PC do dono.

Isto isola os dados do Checkpoint, não os efeitos dos jogos externos. Executáveis
fora da pasta original continuam apontando suas instalações. Se iniciados,
podem usar seus próprios saves/arquivos habituais. Para avaliar só a UI, não
iniciar jogos/emuladores. Arquivos já ausentes continuam ausentes; esta rodada
não adivinha a localização das mídias perdidas nem muda o design aprovado.

## Validação

Linux: 942 testes aprovados em 103,38 s, zero falhas/erros/skips. A primeira
rodada teve 940 aprovações/1 falha por Python da venv ser symlink enquanto um
teste exige caminho canônico. A venv local foi ajustada para binário copiado,
sem alterar a asserção ou a lógica do produto; rodada final integral aprovada.

Windows concluído em 47686793627, código cb22b4e077f298c7ca6fa0e0dcadd06d5cb3d6e0:
942 testes, zero falhas/erros/skips. Manifesto PE real asInvoker/uiAccess false.
Fonte e executável extraído aprovados com conta padrão temporária de QA:
TokenElevation false, grupo Administradores false, integridade 8192 (média).
HWND visível/responsivo, captura, fechamento com saída 0, SQLite íntegro e hash
da origem preservado. Conta e acesso ao desktop são exclusivos do executor CI,
com remoção da conta e restauração do desktop; não são distribuídos no app.

Smokes do fonte e pacote: seis páginas, cadastro completo/ficha/auxiliar e
atualizador. Ficha com backend windows: 24 etapas em 100% e 24 em 150%, sem
erros e SQLite íntegro. O CI também registra abertura herdando seu administrador;
essa execução é distinta e não foi usada como prova de usuário comum.
O texto automático do artefato chamou o teste padrão de token LUA; o ensaio
final usa uma conta comum real temporária. O rótulo foi corrigido para as
próximas execuções, sem alterar o código do aplicativo ou o ZIP já validado.

ZIP conferido após download: 95.219.095 bytes, 1.028 arquivos, CRC íntegro,
PE Windows x64, QtMultimedia e marcador TEST-BUILD.json presentes, sem banco
pessoal. SHA-256:
`0901d47c79786fe4c63ce365d58eabffa1ae9cead12c1b05ed65a1dcdc671fb6`.
Relatórios e resumo: [evidence/usuario-padrao-0143](evidence/usuario-padrao-0143/summary.json).

Nenhuma homologação pessoal, consentimento UAC real ou jogo real é presumida
pelos testes controlados. Resultados Windows, SHA-256 e link de teste devem ser
registrados após a execução, sem incluir dados ou logs privados no repositório.

## Primeira rodada Windows e reabertura da cópia

Execução 47683791634: asserções dos 942 casos passaram, mas a limpeza de um
teste novo falhou com WinError 32 porque seu próprio sqlite3.connect estava
apenas em contexto de transação, sem fechamento explícito. Corrigido com
contextlib.closing no teste; não foi relaxada a limpeza nem removido caso.

Reabertura da cópia agora recupera a origem do recibo existente se não houver
--copy-data-from explícito. Isso permite reutilizar snapshots de pastas
personalizadas e continuar mesmo se LOCALAPPDATA mudar. Um teste subprocesso
reabre a mesma cópia com outro LOCALAPPDATA e verifica dados e cofre isolados.
Diretórios já identificados como cópia também preservam o modo isolado quando
passados por --data-dir. Uma verificação nativa de token padrão foi antecipada
para antes da suíte Windows, permitindo falhar rápido se o ambiente de usuário
padrão não conseguir apresentar a interface. A build continua sem lançamento.

## Entrega temporária verificada

Upload solicitado por 24 horas, sem release. Em 06/12/2026 às 15:53 de Brasília,
um download novo sem sessão/cookies retornou HTTP 200 application/zip; tamanho
e SHA-256 iguais ao ZIP Windows validado. O endereço temporário não é registrado
no repositório para evitar reutilizar links expirados. Recibo sem URL no resumo
de evidências; arquivo local de entrega fora do repositório.
