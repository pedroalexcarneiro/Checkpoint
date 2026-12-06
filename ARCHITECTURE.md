# Arquitetura

## Teste isolado 0.1.43

O startup permanece no usuário que abriu o app (manifesto asInvoker). Launcher
tenta Popen normal e só o erro Windows 740 pode elevar o executável solicitado.
close-window/capture-window usam auxiliar de ações fixas após acesso negado,
validando PID + criação; o auxiliar não abre SQL, cofre ou interface.

TEST-BUILD.json ativa snapshot por test_copy: backup SQLite de origem somente
leitura, arquivos associados copiados, caminhos remapeados e staging atômico.
Dados-teste e o serviço de cofre Checkpoint-Test-<hash> são independentes.
Não há migração das credenciais originais. Os executáveis externos dos jogos
continuam apontando suas instalações e podem usar seus próprios saves.


## Revisão 0.1.42

CurrentPageTabs mede o layout ativo com guarda de reentrada compartilhada por
sizeHint, minimumSizeHint e heightForWidth; a reentrada retorna QSize estável.
AddDialogGeometry limita somente a apresentação do cadastro à janela e à tela.
ActivityFeed compõe até oito memórias em cards e até cinco sessões na coluna
lateral, derivadas da biblioteca real. O resumo semanal mostra dois indicadores.
MemoryBrowser oferece completar nomes por trecho, sem inserir jogos no seletor.
RefreshPricesButton invalida a validade temporal e usa PriceQueue; state_changed
permite indicar trabalho sem depender de hover. Cotações anteriores são
preservadas até uma consulta confirmada. Schema 4 e serviços protegidos mantidos.


## Candidata 0.1.41

`ProfilePanel` é QDialog com flags Widget, filho da área cliente. Não cria outra
janela do sistema: posiciona-se na metade direita, acompanha o pai e usa máscara
circular animada a partir do avatar. Um screenshot irmão com efeito de desfoque
recebe cliques externos. Fechamento por X/Esc/fundo e fechamento do app respeitam
rascunho. Campos persistem atomicamente em settings sob profile.*, schema 4.
Fotos são cópias imutáveis no ImageCache; o recorte anterior permanece compatível.
Favoritos externos são registros exclusivos do perfil, sem posse na Biblioteca.

`SidebarLibrary` usa modelos Qt e miniaturas por demanda, mantendo filtros e IDs
do serviço LibraryLists. `CollectionSelector` separa busca/seleção das ações do
editor. `ActivityFeed` deriva dados locais de sessões válidas e memórias, limitado
a doze entradas recentes; nenhum indicador usa fixtures em produção.

`VideoThumbnails` mantém um QMediaPlayer/QVideoSink, áudio mudo, fila unitária,
seek de aproximadamente 30%, timeout e cache JPEG por caminho/tamanho/mtime.
A rasterização usa ArtworkCache. O player só é criado quando um vídeo é pedido
e para ao encerrar o app. O índice de mídias pode atualizar um caminho ausente
apenas por nome único do mesmo jogo/tipo em diretório explicitamente associado,
preservando ID, legenda e data. Associação ambígua não substitui dados.

Ao fechar, a leitura independente de Memórias não entra no aviso de trabalho
ativo. O app aguarda até 300 ms; se ainda estiver lendo, conclui o fechamento pelo
sinal finished, sem encerrar QThread à força. Um fechamento cancelado retoma o
índice. Downloads, gravação e operações de saves mantêm os guardas existentes.


## Rodada de estabilidade 0.1.39

Diálogos centralizam só na primeira apresentação. Resize limita tamanho pela
tela atual e preserva posição; o ajuste final inicial de QMessageBox é limitado
uma vez no primeiro Paint. Sem timer, mudança de flags ou repetição de move.

SessionTracker persiste prefixos e intervalos em play_sessions/settings a cada
10 s; recuperação valida identidade e soma, sem contar offline. Energia nativa
é isolada em SessionEvents. Estatísticas usam os intervalos comprovados, com
pré-leitura dos checkpoints para não criar consultas por sessão. Sem schema novo.

MemoryBrowser mantém página/abas e atualiza só registros alterados. Aba ativa
monta lotes de 24 cards; rolagem carrega mais. MemoryArtwork usa ArtworkCache
compartilhado de 24 MiB, QImageReader redimensionado em duas threads e QPixmap
na GUI; fechamento/navegação não redirecionam resultado a outra página. Filtros
de jogo são derivados exclusivamente dos registros de memórias não excluídos.

As duas faixas do Início compartilham um QScrollArea horizontal. As setas
animam a posição da barra em passos de um card e a roda vertical rola o
Início. Memórias recentes acrescenta lotes de 24 cards perto do fim da
faixa e conserva os widgets que já estavam montados. A pintura carrega
as miniaturas sob demanda quando entram no viewport, pelo cache existente.

As mensagens temporárias da janela principal usam uma notificação animada
sobre a área cliente. A barra inferior abriga os controles de tarefas ativas.

## Revisão local pós-0.1.39

Início agora projeta recent_games únicos por ID, sem alterar execution_history
ou recent_sessions. MemoryGrid/MemoryCarousel limitam larguras e ArtworkButton
permite fundo transparente só nessas prévias, mantendo proporção e mídia original.
Theme acrescenta modo claro/escuro independente; get_theme usa o modo ativo quando
não informado, permitindo que consumidores existentes acompanhem a aparência sem
alterar métodos protegidos. apply_theme mantém paleta/QSS/propriedades coerentes.
Superfícies e barra superior usam a cor escolhida, sem base azul-petróleo constante.

OfferDetailsProvider compõe API e coletor público existente só com consentimento
na opção de Conexões. O parser reconhece base-price e data-game-name, rejeitando
variantes ao confirmar mínimos. Cache bruto da API preservado; selected_quote
oculta grupos sem confirmação de edição e mantém distinção oficial/keyshop.
Configuração da consulta é capturada no início, para invalidação concorrente.

## Correções de apresentação 0.1.39

Complemento de captura: WindowsCapture verifica primeiro plano/PID e limites
antes/depois de uma cópia GDI nova da área cliente visível; windows_capture
encapsula coordenadas físicas/bitmap/DC e libera recursos por chamada. Sem
cache de HWND/PrintWindow e sem captura arbitrária de desktop como fallback.
Após persistir mídia, a tela visível (Memórias/Início/ficha) se atualiza na GUI;
filtro de Memórias preservado e empates por timestamp ordenados pelo ID.

home_data.recent_sessions projeta play_sessions existentes sem deduplicar jogo;
serviço legado recent_games preservado. Início libera largura com margens 24 px,
GameStrip usa a medida mínima do botão para escolher quantidade e limita artes
inteiras a 210 px; HomeOfferRow usa miniatura contida com quatro cantos arredondados.

EmulatorProfiles reutiliza SQL/IDs/argumentos na aba e em EmulatorDialog;
ExecutionProfileDialog salva apenas perfil compatível em rom_versions, sem
iniciar/baixar ROM ou alterar identidade. trash_view só lê/restaura registros,
com data real/fallback; não há exclusão definitiva nova.

dialog_style contém fábricas explícitas AppMessages/AppInputs e apresentação
opt-in por modal. Sem filtro global, interceptação de construtores, temporizador
ou alteração de seletores nativos. Limites/centro são recalculados em Show/Resize.
ImageDialog.__init__ é a única exceção protegida autorizada; demais bytes do
prefixo de dialogs.py preservados, sem normalização incidental de CRLF legado.

Métricas/saves/tempo/identidade mantêm serviços e schema 4. completed_at é última
marcação de conclusão, não histórico de todas as conclusões. Drive permanece
read-only, sem upload de saves; provedores de preços não foram ampliados por
inferência. Ver DIAGNOSTICO_INTEGRACOES_0139.md.

## Correção de criação da janela 0.1.38

O handler Windows usa MSG.hWnd do callback e não invoca QWidget.winId durante criação/destruição nativa. Esse getter pode recriar a janela quando o Qt ainda não associou o handle. native_startup_check.py valida externamente a abertura normal em Windows já elevado do fonte e do executável extraído, com plugin Qt windows; não acrescenta modo especial ao produto nem automatiza consentimento UAC.

## Serviços locais 0.1.37

home_data.py lê execuções com PID, resumo semanal e memórias existentes; home_components.py compõe carrosséis, ações separadas e metadados de uma linha. library_list.py substitui a tabela por delegate horizontal. playtime.collection_times agrega sessões e snapshots separadamente em consultas limitadas, sem duplicação por join.

artwork_cache.py usa LRU limitada em bytes/entradas e invalidação por arquivo. Biblioteca solicita modo assíncrono: QImageReader e escala em QThreadPool de dois workers; QPixmap/pintura somente na GUI. Até 24 pedidos por cache; artwork_prefetch.py antecipa região visível e linhas vizinhas. Outros consumidores podem usar modo síncrono. Nenhum asset original é regravado.

period_chart.py seleciona barras horárias/semanais, calendário mensal ou mapa compacto; statistics_periods.day_hours reparte instantes reais entre limites locais inclusive DST. avatar_crop.py preserva original e calcula recorte/zoom; profile_dialog.py grava preferências atomicamente.

local_rom.py/local_rom_dialog.py validam arquivo, identidade/plataforma/perfil e confirmação, reutilizando game_files/rom_versions/EmulatorCommand/Launcher. Nenhuma cópia/upload/download para a origem local. rom_link.py endurece somente o vínculo pela ficha; A4 permanece protegido.

window_controls.py/windows_frame.py integram controles e adaptação nativa Windows; elevation.py prepara runas antes dos dados e exige SID original. Esses dois caminhos permanecem parciais sem homologação do pacote Windows. Schema 4, serviços protegidos e cofre preservados.

## Serviços acrescentados na rodada local 0.1.36

`global_hotkey.py` concentra RegisterHotKey/WM_HOTKEY Windows e ciclo de vida; sem dependência adicional. `game_capture.py` valida janela em primeiro plano/PID de sessão vivo e associação única antes/depois da imagem; não altera sessões por foco. Sem associação comprovada de processos-filhos: recusa com motivo.

`statistics_periods.py` calcula limites locais de calendário e recorta durações em instantes UTC, repartindo por meia-noite local/DST. Snapshots Steam não são distribuídos em períodos. SQLite schema 4 inalterado. Contexto de preços e preferências usam settings; dados existentes preservados. Coexistência de posse/Desejos pode ser explícita por collection.unowned=false, preservando semântica legada quando ausente.

Python 3.12, PySide6, SQLite schema 4. Pacote `checkpoint`, entrada `checkpoint.app:main`, launcher `run_checkpoint.py`.

- `app.py`: inicialização, diretório de dados, encerramento e smokes isolados.
- `data_migration.py`: sessão de dados com travas, cópia em staging, snapshots SQLite com backup/integridade, compatibilidade de caminhos e preferências. A constante LEGACY_PRODUCT concentra a identificação anterior documentada no CHANGELOG.
- `credentials.py`: cofre Windows, serviço Checkpoint, migração entre serviços sem persistência ou log de valores.
- `database.py`, `library.py`, `game_import.py`: persistência, regras de posse e identidade; schema mantido em 4.
- `window.py`: navegação e coordenação; `home_view.py`, `detail_view.py`, `collection_views.py`, `settings_view.py`, `statistics_view.py`: telas.
- `cover_grid.py`, `ui_components.py`, `design_system.py`, `theme.py`: pintura, componentes, proporções e nove paletas.
- `dialogs.py`, `quick_add.py`, `game_editor.py`: formulário/validação, cadastro rápido e editor. Sobreposição mantida; proposta de simplificação no relatório.
- `jobs.py`, `worker.py`, `completion_queue.py`: enriquecimento e tarefas em segundo plano; falhas preservam o cadastro.
- `integrations/`: provedores e cache de imagens. `saves.py`: backups com restauração compatível com manifestos anteriores.

Tokens nunca pertencem ao SQLite, fixtures em disco ou relatórios. Tests usam pastas próprias e provedores controlados; capturas não equivalem a validação autenticada.

0.1.34 local: rom_link.py concentra candidatos, vínculo único das entradas da interface e conclusão; rom_link_dialog.py mantém os Jobs vivos até finished e oferece nova tentativa; rom_link_worker.py executa o novo protocolo auxiliar, inclusive via --rom-link-request no executável congelado. O worker/enrichment/cadastro protegidos não foram alterados. icons.py renderiza SVGs Lucide locais, empacotados como dados, com licença em THIRD_PARTY_NOTICES.md. Nenhuma mudança de schema.

## Ajustes locais 0.1.35

playtime.py agrega sessões locais uma vez e maior snapshot Steam por jogo para apresentação, sem criar sessões remotas. prices.selected_quote separa cache bruto de preço exibido e aplica filtro de lojas oficiais/keyshops. library.stats mantém UTC como contrato padrão; a tela solicita calendário local. Nenhuma migração de schema.

game_capture.py localiza janela Windows por PID de sessão iniciada pelo app e grava mídia pelo serviço da biblioteca; testes Linux usam adaptador controlado. A captura real Windows permanece sem validação. steam_installations.py lê bibliotecas VDF e manifests a partir de raízes Steam descobertas no sistema; o editor adiciona detecção sem alterar dialogs.py. settings_previews.py usa as paletas reais e mantém a prévia de tamanho à direita do slider.

ClickTabBar decide seleção no fim de clique, preservando teclado. Fechar processo do emulador encerra sessão; fechar somente a ROM dentro do processo permanece bloqueado, sem inferência por perda de foco. Consultar RELATORIO_0135.md e relatório de testes integral para limites e evidências.
