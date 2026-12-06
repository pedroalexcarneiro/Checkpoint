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

Linux: 942 testes aprovados em 102,14 s, zero falhas/erros/skips. A primeira
rodada teve 940 aprovações/1 falha por Python da venv ser symlink enquanto um
teste exige caminho canônico. A venv local foi ajustada para binário copiado,
sem alterar a asserção ou a lógica do produto; rodada final integral aprovada.

Windows pendente neste commit. O empacotamento valida o manifesto PE real,
smokes do pacote extraído e startup do fonte e do executável com token LUA
restrito/IL médio. Verifica token do processo, HWND, resposta, captura,
fechamento e preservação do hash da origem do snapshot. Não confundir host CI
administrador com UI validada como padrão. Scripts de token são apenas de QA,
não são usados para modificar o token do usuário ou o UAC em seu PC.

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
