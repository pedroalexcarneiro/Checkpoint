# Checkpoint — relatório de continuidade para uma nova conversa

A versão de teste 0.1.41 foi rejeitada pelo dono. A revisão 0.1.42 corrige
o cálculo das abas apontado no log, redimensiona o cadastro, adiciona busca
digitável em Memórias, retoma a composição do feed aprovada e permite renovar
preços e descontos sem depender do cache/tooltip. **Não houve lançamento.**
Histórico e validações: [revisão após feedback](REVISAO_0141_FEEDBACK.md).

## Validação da candidata 0.1.42 — 30/11/2026

Código do executável: `1c3246c7ad2c49566b111e8b35d85ec320b9dbe8`.
[Workflow de revisão 46345044048](https://github.com/pedroalexcarneiro/Checkpoint/actions/runs/46345044048)
concluído com sucesso, sem publicar release. **932 testes Linux em 137,29 s**;
JUnit Windows conferido: **932 testes, zero falhas, erros ou skips**.
Relatórios baixados e conferidos contra o digest dos artefatos do GitHub.

O fluxo com backend Windows nativo completou 24 etapas em escala 100% e outras
24 em 150%: duas fichas, quatro abas, três tamanhos de janela. Sem erros, SQLite
íntegro; maiores alturas calculadas de 3537 e 4070 px, respectivamente. São
massas sintéticas explícitas, não a biblioteca ou os arquivos pessoais do dono.
Fonte e executável extraído aprovaram seis páginas, cadastro com auxiliar,
abertura de ficha, atualizador, integridade SQLite e abertura/fechamento nativo.
A validação de múltiplos DPI do fluxo completo da ficha foi feita no fonte;
o executável extraído abriu ficha no smoke e teve inicialização nativa própria.

Esta é uma **versão para teste**, com revisão visual e confirmação na instalação
do dono ainda pendentes. Não publicar release/tag nem atualizar main. O pacote
não deve ser apresentado como aprovação final do produto ou dos dados pessoais.


**Atualizado em 29/11/2026.** Este documento reúne o histórico disponível no projeto e nesta conversa, as preferências do dono sobre o Checkpoint, as decisões que ainda valem, a arquitetura, os incidentes, as verificações e as pendências. Os planos, changelogs e relatórios referenciados preservam os pormenores e a evidência de cada rodada. Quando dois registros discordarem, conferir a decisão mais recente e o código da versão em questão.

## Rodada atual: 0.1.41 — decisões de 29/11/2026

A base publicada continua sendo **0.1.40**, tag `242c731`. A versão em desenvolvimento é **0.1.41**, branch `feat/0141-feed-perfil-memorias`, partindo do fechamento documental `fe1325d`. Não confundir mudanças locais, aprovação visual de uma prévia, teste Linux e pacote Windows publicado. A autorização antiga de publicação e de link temporário refere-se à entrega anterior. O dono pediu posteriormente a versão de teste e reforçou expressamente **não lançar ainda**. A candidata pode ser enviada a uma branch de revisão para gerar artefato Windows, sem publicar release nem criar tag. As tags e a release anteriores permanecem preservadas.

### Sequência de decisões visuais

O dono rejeitou a primeira proposta em imagem por parecer simples e pouco polida. Pediu misturar referências de uma interface musical roxa com vidro/transparência, a navegação e biblioteca do Hydra e duas composições compactas de launcher. Depois esclareceu que queria **uma prévia interativa na conversa**, não outra imagem de exemplo. Solicitou uma composição coesa, organizada, detalhada, bonita e profissional. Houve várias correções de espaçamento, botões, banner e perfil até aprovar a última prévia e pedir sua implementação no programa real.

A referência final de Início/perfil está preservada em [checkpoint-perfil-aprovado.html](docs/references/checkpoint-perfil-aprovado.html), originalmente `checkpoint-perfil-banner-amplo.html`. A referência posterior [checkpoint-prototipo-v8.html](docs/references/checkpoint-prototipo-v8.html), enviada como sugestão do Claude, orienta as **outras abas**. O dono explicitamente excluiu o Início já aprovado dessa substituição. Não copiar valores, jogos de exemplo ou estados de integração desses HTMLs para o banco real.

### Preferências que substituem o layout antigo

- **Início:** composição de ponta a ponta na largura útil. O destaque continua clicável para abrir a ficha e tem somente Continuar/Finalizar; remover Ver ficha, pois clicar no banner já faz isso. A faixa abaixo mostra os últimos jogos jogados, sem um segundo bloco Retomar jogo. Até dez jogos distintos além do destaque, histórico real preservado. Capas inteiras e navegação horizontal por ícones discretos e bem acabados.
- **Resumo e ofertas:** ficam **abaixo da faixa**, lado a lado e com **a mesma altura**. Isso substitui a posição à direita da versão 0.1.40. Evitar resumo com grande área vazia sem composição. Explorar desejos deve ter texto centralizado, sem seta textual. Ofertas usam capas verticais e informações reais.
- **Feed:** o dono quer mais vida no menu principal, com atividade pessoal real de sessões, diário e capturas. Remover o seletor Tudo/Diário/Capturas desse feed e o texto As últimas histórias da sua biblioteca. Essa remoção não elimina as abas e filtros da página própria Memórias, cujo desenho ele elogiou.
- **Lateral:** Configurações vem imediatamente depois de Estatísticas. Perfil é outra função e não substitui Configurações. A busca da biblioteca fica depois do divisor e antes de Jogos, sem o intervalo vazio exagerado. Jogos e coleções apresentam nomes e miniaturas. Evitar o menu nativo pobre misturando listas e comandos; usar busca e ações de criação/gerenciamento distintas dos itens de filtro.
- **Botões e textos:** o dono rejeita repetidamente setas textuais grosseiras e botões de uma mesma decisão empilhados. Ações relacionadas ficam lado a lado, com igual altura. Evitar slogans, frases de apoio e instruções desnecessárias. Usar Jogos favoritos, com f minúsculo; Bio substitui Uma frase sobre você. Remover Sua história, um jogo de cada vez.
- **Perfil:** botão no alto à direita. Painel com tamanho limitado, alto, perto de metade da largura da janela. Não abrir outra página e não fazer um simples painel deslizar da borda. A abertura deve crescer a partir do próprio avatar circular; o fechamento deve recolher para o mesmo círculo. Fundo desfocado, um pouco mais forte que na primeira prévia. O conteúdo rola dentro da altura fixa e possui limites de itens; não expandir indefinidamente a janela.
- **Banner e avatar:** cabeçalho Meu perfil compacto, sem faixa enorme. Banner retangular panorâmico, com mais altura que a primeira tentativa. Avatar e nome **dentro do banner**, como a referência mencionada de Genshin. O avatar foi aumentado de 76 para **92 px** após o pedido mais recente. Editor do banner é somente uma pequena caixa com lápis no canto inferior direito, sem o texto Alterar banner. Avatar pode ser trocado e recortado sem mudar o arquivo original.
- **Campos do perfil:** nome até 40 caracteres; Bio até **200 caracteres**, contador e caixa de altura fixa, sem redimensionar pelo conteúdo. Jogo favorito individual, com capa, nome e nota curta. Jogos favoritos é uma coleção de até **20 capas**, substituindo a ideia inicial de Top 3. Quero jogar tem no máximo **4 capas**, sem o texto Adicionar até 20 jogos. Capas mantêm proporção **2:3** e imagens proporcionais. O usuário mostrou o perfil do Discord como referência dessas seções.
- **Escolher jogos do perfil:** resultados precisam exibir capa, não só texto. Permitir escolher da biblioteca ou de fora dela. A implementação oferece biblioteca, catálogo e nome com capa local. Escolher um favorito externo não significa possuir o jogo, não o importa para a Biblioteca, não cadastra ROM e não inventa preços.
- **Alterações não salvas:** fechar pelo X, fora do painel, Esc ou fechar o aplicativo deve respeitar o rascunho. Perguntar em uma caixa coesa Sair sem salvar?, com Continuar editando, Descartar alterações e Salvar e sair **na mesma linha**. Não salvar silenciosamente um rascunho ao cancelar.

### Problemas funcionais relatados e tratamento

1. **Memórias movidas.** O dono moveu fotos antigas para as pastas dos jogos e passou a ver cartões sem imagem. O índice agora procura uma referência antiga ausente com o mesmo nome de arquivo, mesmo jogo e mesmo tipo, somente dentro da pasta explicitamente associada ao jogo. Correspondência única atualiza o caminho conservando ID, legenda e data. Casos ambíguos não substituem registros existentes. A varredura de arquivos ausentes ocorre fora da GUI. O banco pessoal e o diretório original de capturas do dono não foram abertos nesta nuvem; os anexos enviados na conversa foram inspecionados como evidência, sem usá-los como base de teste; arquivos renomeados ou pastas sem associação explícita continuam exigindo identificação.
2. **Miniaturas de vídeo.** Upload de vídeo antes ficava no ícone genérico. O novo serviço usa QMediaPlayer/QVideoSink para decodificar um quadro em aproximadamente 30% do vídeo, sem som, com fila, timeout e cache por caminho/tamanho/data. A imagem segue para o cache assíncrono de arte. É uma miniatura estável de um quadro real, não uma imagem inventada. Um teste gerou e decodificou um MP4 sintético, confirmou a cor e preservou os bytes do original. Codecs e empacotamento Windows ainda precisam de validação própria.
3. **Voltar da ficha.** Uma ficha aberta pelo Início voltava sempre à Biblioteca. Agora a navegação guarda a origem, mantém-na durante atualização da mesma ficha e retorna a Início/Biblioteca/Desejos/Memórias/Estatísticas conforme a abertura. O botão e a seleção da lateral acompanham a origem.
4. **Downloads.** O dono rejeitou excesso de informações e ter de chegar ao fim de centenas de transferências para configurar pastas. Pastas ficam acima do histórico. Cards principais mostram nome, estado e progresso ativo; fases técnicas, arquivo e mensagem completa ficam em Detalhes. Downloads concluídos não conservam uma barra cheia ocupando espaço. Causa de falha permanece visível. Ações de abrir pasta, cancelar e consultar novamente continuam funcionais.
5. **Configurações.** Removido o bloco Desejos removidos da apresentação, sem apagar jogos ou registros. Revisar sessões interrompidas aparece diretamente, sem um disclosure Avançado contendo uma única opção. Perfil e Configurações permanecem separados.
6. **Emuladores.** Pedido de lista organizada de perfis com editor ao lado e ação Novo perfil. O ícone deve ser o do executável, não uma letra arbitrária. A interface usa QFileIconProvider para o arquivo presente e ícone alternativo quando ausente. Persistência e validação de argumentos/extensões continuam nos serviços existentes; não muda ROMs, saves ou executáveis.
7. **Descontos.** O dono reiterou que quer percentual, original riscado e atual ao lado. O valor histórico não é o original. Foi identificado um caminho em que a API retornava o redirecionamento oficial por Steam AppID e o complemento parava antes de resolver a página. Esse endereço agora é tratado somente quando corresponde ao próprio ID. Continuam obrigatórios BRL e correspondência da oferta/edição. O complemento fica ligado por padrão quando não há preferência salva, preservando uma desativação explícita. Cache antigo da API sem detalhes pode ser consultado de novo; falha mantém o intervalo de novas tentativas. Não prometer desconto quando a fonte não informa o original ou não confirma a oferta.
   Na consulta pública real de 29/11, foi encontrada a causa adicional decisiva: o GG.deals usa **label-base-price**, que o parser antigo não reconhecia. Em Persona 5 Royal, a oferta Nuuvem foi confirmada como **R$ 249,90 de referência, R$ 59,90 atual, −76%**. A fonte identifica essa referência como preço recomendado Steam; isso é preservado em tooltip, sem chamá-la de preço histórico ou inventar um original de loja. Campo novo é lido da mesma linha da oferta, identidade/região/moeda continuam conferidas e o enriquecimento mantém a origem da referência. Revisão de parser 2 força uma consulta única das cotações antigas de sucesso para o dono não esperar uma hora com o resultado defeituoso em cache. A API autenticada da conta do dono não foi consultada na nuvem. Há fixture sanitizada do HTML público e regressões de extração, enriquecimento, valores lado a lado e atualização de cache.
8. **Plataformas de Desejos.** O seletor é um filtro dos desejos existentes, não um catálogo de ofertas dos consoles. Agora contém somente famílias presentes, fica oculto quando não há outra plataforma para filtrar e limpa escolha persistida que deixou de existir. A cobertura de preços continua **PC**. Foi informado explicitamente ao dono que escolher Switch/PlayStation/Xbox não consulta preços dessas versões.
9. **Listas/coleções.** O dono chamou o seletor antigo de feio e pobre. O popup novo tem título, busca, itens selecionáveis e ações Criar coleção/Gerenciar fora da lista. O editor tem busca de jogos e prévias de capa ou logo, mantém IDs, associação a várias coleções, filtros e persistência. Excluir uma coleção não exclui seus jogos nem arquivos.

### Verificação e preparação do pacote de teste

O painel foi implementado como widget filho da área cliente; não vira uma janela do sistema e acompanha a movimentação do aplicativo. A preparação usa somente `windows-ui-validation.yml`, sem job de publicação e com permissão contents: read. **Não executar o publicador `windows-release.yml` para esta revisão.** Antes da compilação, manter versão e código em branch própria; após a compilação, registrar SHA do código, execução Actions, hash/tamanho/CRC do ZIP e diferenças documentais posteriores.

A suíte integral Linux foi executada na forma original e apresentou uma falha nativa do Qt em uma sessão longa. O lote de trinta arquivos também não eliminou a interferência de ciclo de vida. O executor agora usa **um processo Qt por módulo**, mantém todos os testes e reúne o JUnit. Houve também correção real do fechamento durante leitura do índice: leitura de pastas não abre uma caixa de operação ativa, espera brevemente e conclui com finished quando necessário, sem destruir thread em andamento. Teste específico e testes de ROM local passam isoladamente. A validação final deve registrar os resultados efetivos, sem converter tentativas interrompidas em aprovação. O diagnóstico também corrigiu a limpeza dos testes: os widgets são destruídos enquanto QApplication permanece vivo, com leitores e rasters terminados antes do descarte. A lateral passou a usar um delegado estável e referência fraca ao dono, evitando ciclos adicionais de widgets. Depois dessas correções, a execução integral original aprovou **922 testes Linux em 129,95 s**, sem falhas, erros ou skips. O commit de código da candidata é `b0980522da96bcfb8c1f43a5ad5e2bd42b90ebb8`. A [primeira execução Windows 46316853214](https://github.com/pedroalexcarneiro/Checkpoint/actions/runs/46316853214) aprovou **922 testes, zero falhas/erros/skips**, compilação e validação das fontes/executável extraído. O job falhou depois, no coletor adicional de capturas 0.1.41: o argumento de configuração Qt usava caminho absoluto com letra de unidade do Windows. O coletor foi ajustado para carregar screen.json por nome relativo durante a criação do QApplication; teste local com dois-pontos no caminho aprovou. O artefato Windows verificado passa a ser preservado antes dessa coleta adicional, sem retirar o erro de processo. A repetição deve ser conferida antes de declarar o ZIP entregue.

### Continuidade e comunicação

O dono perguntou rapidamente sobre Steam Família e depois mandou ignorar; isso **não é uma tarefa atual**. A renomeação física das ROMs antigas continua fora desta rodada por decisão anterior. Ao receber continue, prosseguir no objetivo vigente. Ao receber %, responder brevemente com uma estimativa do trabalho total e continuar; não confundir porcentagem de testes com progresso do produto. Foram informados aproximadamente 25–30% no início e 75% após implementação das principais mudanças, com ressalva de validação/pacote pendentes. Esses números não são medições automáticas nem promessa de prazo.

A implementação local está nos módulos `profile_panel.py`, `sidebar_library.py`, `activity_feed.py`, `video_thumbnails.py`, `collection_selector.py` e ajustes dos módulos existentes. Os diálogos antigos de foto/recorte continuam compatíveis. Não houve mudança de schema, renomeação física de ROMs, acesso à conta Steam/Drive do dono nem teste com saves ou fotos pessoais. A evidência de layout usa dados sintéticos e deve ser identificada como tal.

As referências e preferências estão registradas agora para que um chat limpo possa continuar sem recomeçar o desenho. A validação final e os limites de publicação desta rodada devem ser conferidos em [PROJECT_STATUS.md](PROJECT_STATUS.md), [PLANO_0141.md](PLANO_0141.md) e no HEAD efetivamente entregue. Os registros de 0.1.40 abaixo são **históricos**, não comprovam o pacote 0.1.41.

## Como retomar

1. Leia este relatório, [AGENTS.md](AGENTS.md), [CONTINUITY.md](CONTINUITY.md), [PROJECT_STATUS.md](PROJECT_STATUS.md), [ARCHITECTURE.md](ARCHITECTURE.md) e [ROADMAP.md](ROADMAP.md).
2. Confirme a branch, HEAD, mudanças locais, versão em `checkpoint/__init__.py` e `pyproject.toml`, tags e última execução do GitHub Actions. A branch atual é `feat/0141-feed-perfil-memorias`; `fix/0139-estabilidade-organizacao` e a base `9ecbc95` pertencem à rodada histórica de 0.1.40. O remoto é [pedroalexcarneiro/Checkpoint](https://github.com/pedroalexcarneiro/Checkpoint).
3. A revisão anterior de teste distribuiu ZIPs Windows x64 a partir da nuvem, inclusive o pacote com cadastro vertical. O pedido daquela rodada autorizou o envio do código e do ZIP ao GitHub depois deste relatório. A versão dedicada para esse envio é **0.1.40**, em pré-release. A recuperação dos nomes antigos das ROMs ficou para outra rodada por escolha do dono.
4. Use um diretório de dados isolado para reproduzir problemas. Registre a versão e se a evidência vem do PC do dono, de um runner Windows, do Wine, de Qt offscreen, de uma fixture ou de uma consulta pública. Uma aprovação de release vale para a rodada autorizada.

## Produto e arquitetura

Checkpoint é uma biblioteca pessoal de jogos para Windows 10/11. Funciona localmente e integra opcionalmente Steam, Google Drive, catálogos, arte e preços. Reúne Início, Biblioteca, Desejos, Memórias, Estatísticas e Configurações. Tem ficha por jogo, organização de coleções, execução de jogos e ROMs, histórico, diário, mídia e saves tradicionais. A visão original inclui também Epic, outros launchers, conquistas, integrações e backups que ainda dependem de capacidade e validação. [PRODUCT_VISION.md](PRODUCT_VISION.md)

- **Plataforma.** Python 3.12, PySide6, SQLite schema 4, PyInstaller Windows x64. Entradas `run_checkpoint.py`, `checkpoint.app:main` e `run_updater.py`. O aplicativo padrão usa `%LOCALAPPDATA%\Checkpoint` e `checkpoint.sqlite`. `--data-dir` escolhe uma base alternativa. A renomeação técnica de GameVault para Checkpoint usa cópia consistente, trava, backup/integridade e migração de credenciais entre serviços do cofre. A origem permanece recuperável.
- **Persistência e serviços.** `database.py`, `library.py`, `data_migration.py`, `credentials.py`, `game_import.py`. `window.py` coordena telas e tarefas. `jobs.py`, `worker.py`, `completion_queue.py` e `enrichment.py` tratam trabalho externo e completar dados/artes. Preservar edição manual, IDs externos, identidade de plataforma/edição, dados legados e arquivos originais.
- **Interface.** `home_view.py`, `home_components.py`, `home_data.py`, `collection_views.py`, `memory_view.py`, `detail_view.py`, `settings_view.py`, `settings_previews.py`, `statistics_view.py`. Componentes e aparência em `design_system.py`, `theme.py`, `visual_tokens.py`, `smooth_scroll.py` e módulos de janela/diálogo. Usar cores da paleta ativa para pintar estado selecionado. A cor de um estado funcional, como sucesso, tem significado próprio.
- **Tempo, ROMs e arquivos.** `session_tracking.py`, `session_events.py`, `playtime.py`, `statistics_periods.py`, serviços de launcher e perfis, `rom_link.py`, `local_rom.py`, `transfers.py` e integrações do Drive. `game_files` e `rom_versions` preservam identidade, revisão e caminho. `saves.py` e perfis preservam manifesto, hash e cópia anterior durante restauração.
- **Mídia e controle.** Captura seleciona janela de sessão acompanhada. A implementação atual Windows Graphics Capture usa HWND e a extensão Windows x64. Codificação e gravação assíncronas, com atualização da tela após registrar a mídia. Indexação por pasta estável e cache de miniaturas por demanda. Atalho global padrão Ctrl+Shift+S, XInput e SDL3 para o Switch Pro. [ARCHITECTURE.md](ARCHITECTURE.md)
- **Contratos.** Nesta linha, `worker.py`, `enrichment.py`, `game_import.py`, `completion_queue.py`, `dialogs.py`, `quick_add.py`, `tests/test_save_lifecycle.py` e as asserções protegidas de `tests/test_visual_0132.py` requerem autorização pontual para alterações do contrato A4. A exceção histórica em `ImageDialog.__init__` tinha escopo específico. O layout do cadastro evolui pelo auxiliar `add_dialog_visuals.py`. Trabalhar fora dos contratos protegidos quando a mudança é de apresentação. [PLANO_ESTABILIDADE_0139.md](PLANO_ESTABILIDADE_0139.md)

## Preferências até 0.1.40 — histórico; atualizações 0.1.41 acima

### Visual geral e uso

- Português brasileiro, textos diretos e úteis, a grafia visual **checkpo//nt**, interface escura e coerente. O dashboard anexado serviu de referência para as **cores do tema**, sem adotar as cores dos gráficos. A versão clara foi cogitada, implementada na revisão intermediária e depois removida a pedido do dono. Preto permanece neutro. O tema afeta superfícies, realces, menus, controle selecionado, barra de rolagem e barra superior onde o Windows permite. Evitar o fundo azul-esverdeado fixo que aparece com qualquer cor.
- Atenção a espaçamentos, alinhamento, altura, tipografia, estados de foco e cortes. Botões de ações relacionadas ficam lado a lado, com a mesma altura e alinhados. A quebra de linha, a sobreposição ao expandir um controle e os cortes de margem na janela menor motivaram pedidos repetidos. Testar maximização, restauração, redimensionamento, teclado e rolagem em cada layout mudado. A aparência em 1000×700, 1280×800 e 1920×1080 importa.
- Arte inteira, sem deformação ou texto cortado. Fundos artificiais em miniaturas devem ser discretos ou transparentes. Bordas pretas gravadas no arquivo são parte da captura original. As setas e os botões devem parecer parte do mesmo app, inclusive na caixa do segundo controle. Nos avisos de rotina, preferir uma caixa animada breve no canto inferior esquerdo. Textos aprovados incluem **Confirme na tela do jogo**, **ROM baixada** e **Captura salva**. Preservar causas de erro úteis. A barra inferior fica reservada às tarefas ativas.

### Início, Biblioteca, Desejos e Estatísticas

- Início usa a referência anexada para composição. O banner destaca o último início comprovado. A arte ocupa uma faixa ampla, na ordem de 60% ou mais quando possível, e entra por um degradê contínuo, curvo e arredondado desde a esquerda. A borda reta vertical e a aparência de foto quadrada colada foram rejeitadas em várias iterações. Manter altura e folga entre logo e botão. **Continuar** ganha tamanho em janela larga. Mostrar **Finalizar** se o jogo estiver em execução acompanhada por este app.
- **Últimas sessões** exibe até dez jogos distintos além do destaque. O histórico de sessões permanece íntegro no banco. As setas ficam alinhadas com o título à direita. Últimas sessões e Memórias recentes deslizam de verdade: os cards permanecem na faixa, aparece parte do próximo quando houver espaço e a navegação avança lateralmente. O dono elogiou essa rolagem. Memórias recentes ocupa a largura do painel e os cards mantêm tamanho equilibrado mesmo com poucos itens.
- **Resumo da semana** e **Ofertas** ficam à direita de Últimas sessões também na menor janela. O botão **Ver estatísticas** foi retirado dali por quebrar o alinhamento. Ofertas do Início usam **capas verticais**. Banners neutros e banners como miniaturas de ofertas foram experimentados antes de o dono preferir capas. A arte correta do jogo continua importante.
- Biblioteca em grade e lista, busca, favoritos, jogando/concluídos e filtros que cabem em janela menor. Capas verticais inteiras. Nas listas, o nome exibido é o título do jogo e a logo vai proporcionalmente à esquerda, com alternativa por ícone. Plataforma pode aparecer no local próprio ou em tooltip. Rótulos **Criar lista** e **Gerenciar listas** foram solicitados sem reticências. Listas são agrupamentos lógicos, com IDs persistentes.
- Em **Desejos**, cards compactos, quadrados 1:1 com logo contida ou alternativas de capa/título. A página rola verticalmente e mostra três cards inteiros na janela de 1000×700. Filtros, menu e ação **Adicionar desejo** devem caber. Separar a última coluna da barra, inclusive quando o card é Hollow Knight. Preços BRL, lojas oficiais por padrão e keyshops opcionais. Exibir mínimo atual e histórico como valores diferentes. O percentual só aparece quando confirmado para a própria oferta. O usuário aprovou o complemento público opcional do GG.deals, com correspondência de edição, loja, moeda e preço. Preço de PC nunca aparece como oferta do console.
- **Estatísticas** preserva rolagem ao alternar períodos diários, semanais, mensais e demais disponíveis. Calendário local e intervalos comprovados fundamentam os números. Steam agregado fica separado das sessões reais. O histórico preserva a última marcação de conclusão conhecida. Na conversa, “porcentagem de progresso e tempo pra acabar” também foi usado para perguntar pelo trabalho em andamento. Em status do trabalho, responder com estimativa identificada e concreto já feito ou faltante.

### Memórias, ficha e cadastro

- O dono aprovou expressamente a página **Memórias**, suas abas, filtros, cards e composição de cinco colunas em tela grande. O ajuste final só recua a grade da barra vertical, com pequena redução do espaçamento horizontal. As opções do filtro de jogo incluem somente títulos com foto, vídeo ou diário cadastrado. O menu mantém **Tudo**, **Diário** e **Capturas e vídeos** e os filtros de período e ordem. As imagens preservam proporção e podem ser ampliadas.
- Em **Sobre o jogo**, plataforma e origem ficam acima e **Pesquisar manualmente** e **Editar ficha** ficam juntos embaixo à direita. As ações do **Diário de jogo** compartilham uma linha. **Vincular ROM** coloca as opções local/Drive e cancelar de forma horizontal. O progresso de vinculação/download aparece na aba **Arquivos** da ficha e na fila global, com bytes, percentual e estimativa quando o provedor informa o tamanho.
- **Adicionar jogo** abre em 680×840 px quando o monitor comporta e reduz a altura ao espaço disponível. O retrato é do diálogo inteiro. A prévia da seleção tem 172 px e fica em área rolável, com botões relacionados lado a lado e **Opções avançadas** abrindo para baixo, sem cobrir a seleção. O usuário aprovou a versão em formato vertical após rejeitar o diálogo quase quadrado. O fluxo tem busca, ROM do Drive e Steam, preserva confirmação de resultado e dados já escolhidos.
- O Switch Pro é usado por **Bluetooth**, com botão dedicado de captura. O usuário confirmou funcionamento via Bluetooth. O rodapé de configuração deixa **Desativar** e **Gravar comando** lado a lado, e **Cancelar/Salvar** na mesma linha. O usuário quer capturar a janela do jogo sem voltar o foco para ela, quando o sistema e o jogo permitem uma captura inequívoca.

## Linha do tempo do projeto

| Etapa | Entregas e decisões |
| --- | --- |
| 0.1.0–0.1.5 | Fundação da biblioteca, fichas, mídia, sessões, saves tradicionais, atualização assistida via GitHub e paletas com preferência persistente. |
| 0.1.6–0.1.8 | Separação de diagnóstico HTTPS e OAuth, mensagens saneadas de proxy/TLS/DNS/tempo limite e correção do pacote de certificados. Alcance de endpoint público foi medido separadamente da autenticação. |
| 0.1.9–0.1.13 | Reconhecimento de pastas e aliases, regras por ID/herança, índice e busca Drive, associação de versões e arte após identificação confirmada. Nome original físico e nome canônico da ficha passaram a ter papéis claros. Testes antigos e casos de catálogos reais estão registrados. |
| 0.1.14–0.1.20 | Importação Steam, ficha/arte no cadastro, trabalho auxiliar fora da GUI, decisões de restaurar/adicionar jogo excluído, navegação e composição revisadas por capturas do usuário. Provedores e importações mantêm a identidade, a escolha manual e o cache. |
| 0.1.21–0.1.28 | Busca única e prévia, ajustes de biblioteca e navegação, atualização por tela, perfil local, menus, capas, PT-BR e migração oficial GameVault → Checkpoint. 0.1.28 publicada após autorização. |
| 0.1.29–0.1.34 | Densidade de capas, rolagem suave, GG.deals, cadastro e pesquisa Drive com título normalizado, revisão visual e contrato protegido A4. Vínculo pela ficha isolado com confirmação e preservação do cadastro. Há relatórios por versão com reprodução e evidências. |
| 0.1.35–0.1.37 | Execução com ROM vinculada, sessão e Steam, filtros/estatísticas por períodos, opções de capa, ROM local, atalho global Windows, captura e controles nativos. Releases Windows, com validação por runner e restrições documentadas para uso físico. |
| 0.1.38 | Hotfix de abertura no Windows. Uso de `MSG.hWnd` evita recursão de `winId()` durante criação da janela. O fluxo de release existente publicou após validação, preservando tags. |
| 0.1.39 | Capas inteiras, desejos mais compactos, captura com quadro novo e atualização imediata, mapa de calor responsivo, temas/degradê, fichas e diálogos. Release original revisada em Windows, 764 testes em cada plataforma, tag `7703d80`. |
| Pós-0.1.39 | Revisão do Início com jogos distintos, proporções de memória, paletas e complemento GG.deals aprovado. O modo claro chegou a ser validado e foi removido na rodada seguinte. 808 testes Linux e Windows, execução GitHub `44749088810`. |
| Estabilidade e 0.1.40 | Sondear espera ao abrir Memórias, downloads antes bloqueantes, sessões interrompidas, botões, temas, WGC/SDL3, biblioteca e responsividade. Revisão por capturas do usuário, ZIPs de teste e ajuste final de tema/grade. O envio 0.1.40 fica separado da recuperação dos nomes antigos de ROMs. |

Histórico integral por versão e versões de desenvolvimento em [CHANGELOG.md](CHANGELOG.md). Para detalhes das etapas mais recentes, consulte [RELATORIO_LANCAMENTO_0139.md](RELATORIO_LANCAMENTO_0139.md), [RELATORIO_POS_0139.md](RELATORIO_POS_0139.md), [RELATORIO_WINDOWS_POS_0139.md](RELATORIO_WINDOWS_POS_0139.md) e [RELATORIO_ESTABILIDADE_0139.md](RELATORIO_ESTABILIDADE_0139.md).

## Incidentes, decisões técnicas e validação

- **Lentidão de Memórias.** Vídeo mostrou espera ao abrir e ao voltar de outra tela. Fixture isolada com 96 imagens, incluindo 4K, reproduziu ~5 s e consumo elevado de memória. O Qt decodificava os originais na GUI, remontava as três abas e recalculava layout a cada card. A correção mantém página, abas e cards, monta lotes de 24, decodifica miniaturas em duas threads e compartilha cache de 24 MiB. Em Linux isolado, ~0,08 s na primeira navegação e ~0,007 s nas seguintes. A demora relatada após inatividade tem hipótese relacionada à reindexação e continua dependente da base real. A leitura do índice ao reativar o app foi movida para thread de trabalho.
- **Capturas e mídia.** O fluxo mais antigo exigia primeiro plano e lia a área visível. WGC foi adotado para buscar o HWND da janela acompanhada e rejeita alvo ambíguo ou minimizado. O Wine recusou inicializar DispatcherQueue, embora carregue o binário. O PNG passa por gravação em segundo plano e entra nas telas quando persistido. Pastas por identidade, abertura pela ficha, indexação estável, remoção de registro preservando original e ausência física informada. Vídeos sintéticos MP4, MOV, MKV e AVI exercitaram o índice. Reprodução real depende de codecs.
- **Downloads.** Vídeo mostrou fluxo bloqueante e a janela se recentralizando. A duração maior foi relato do usuário. A fila opera em processo separado com cancelamento cooperativo, verificação, recuperação da etapa de publicação e progresso. Preserva nome oficial/extensão e evita sobrescrita por colisão. Tamanho, hash e revisão só podem ser verificados conforme metadados disponíveis. Um HTTP em andamento pode aguardar seu timeout antes do cancelamento. Arquivos parciais são preservados para diagnóstico. Retomada automática ainda está pendente.
- **Sessões.** Checkpoints a cada 10 s, lacuna longa não somada sem prova, pausa e retomada separadas, suspensão e desligamento tratados, recuperação idempotente. UI oferece dispensar revisão de uma sessão e permite recuperá-la manualmente. O botão **Finalizar** solicita fechamento normal de janela e o tempo fecha quando sai o processo. O emulador continuar aberto após fechar apenas a ROM exige integração específica. Tempo de jogo não equivale a salvar estado do jogo.
- **Moldura/restauração.** O dono enviou capturas do app com áreas duplicadas e botões sobrepostos ao restaurar. Ações de janela ficaram a cargo da moldura nativa do Windows. Fix de apresentação centra o diálogo só no primeiro show e limita o tamanho pela tela. Foram feitos testes de layout, foco e geometria, e smokes Windows/Wine em janelas próprias. Escala, monitores e compositor do PC real continuam pontos de homologação.
- **Controle.** XInput lê o que o Windows expõe nas posições 1–4, inclusive compatibilidade via Steam Input quando realmente exposta. SDL3 para Switch Pro reconhece **Captura**, com filtro de repetição, reconexão e configuração. Foi validado com dispositivos controlados e o Bluetooth foi confirmado pelo dono. O modo USB e combinações de emulador/Steam Input exigem comprovação própria.
- **Preços.** API GG.deals documentada por Steam AppID retorna atual/histórico. Complemento público opcional verifica a mesma identidade e oferta antes de mostrar original/desconto. Um exemplo observado de PC foi God of War Ragnarök, R$ 249,90 original e R$ 142,30 atual, 43%. Cache precisa carregar identidade/plataforma/edição, contexto e configuração de partida. Sem correspondência, renderizar ausência com motivo. Console e conta autenticada do dono seguem pendentes. [PROPOSTA_DESCONTOS_POS_0139.md](PROPOSTA_DESCONTOS_POS_0139.md) · [DIAGNOSTICO_INTEGRACOES_0139.md](DIAGNOSTICO_INTEGRACOES_0139.md)
- **Ajustes finais de 0.1.40.** `CoverChoice.paintEvent` usava explicitamente o destaque Verde para borda e texto selecionados. Agora ambos usam o destaque do tema ativo, inclusive após troca em Aparência. Memórias ganha 12 px até o viewport da barra e reduz o espaço horizontal de 24 para 21 px. A altura entre filas continua em 24 px. O teste cobre cinco colunas em 1920, três em 1280, duas em 1000 e retorno a 1280.
- **Evidência histórica.** 764 testes Linux/764 Windows na 0.1.39 publicada. Revisão pós-0.1.39 teve 808 em cada plataforma. Na rodada de estabilidade foram registradas suítes de 872, 878, 882, 889, 903 e 907 conforme o commit. A build de 907 testes antecede o último formato vertical, cujo delta passou em 60 testes e smoke no Wine. Algumas primeiras execuções tiveram falhas nativas Qt em diálogos/threads ou falta de espaço durante extração. Segundas execuções e áreas protegidas são documentadas nos relatórios. Os dois últimos ajustes da 0.1.40 passaram em 41 testes focados. A suíte integral e a publicação Windows da nova versão são verificadas na execução correspondente do GitHub Actions e no registro pós-publicação.
- **Entrega.** Links internos do chat para ZIP não funcionaram para o usuário. ZIP temporário externo foi usado antes com consentimento para aquele arquivo, validade de 72 h e conferência do hash de volta. Nesta etapa foi solicitado GitHub para o ZIP. O repositório é a referência durável do código, da documentação e da pré-release, e o pacote baixado deve ser conferido por tamanho, hash, CRC e versão. [TESTING.md](TESTING.md) · [SETUP.md](SETUP.md)

## Pendências que um chat novo deve preservar

| Área | Ponto de partida |
| --- | --- |
| Nomes de ROMs legadas | A imagem do Explorer mostra arquivos novos com nomes de jogo e arquivos antigos cujo nome parece ser o ID do Drive, incluindo um `.sav` com o mesmo nome-base de uma ROM. Possível recuperar via vínculo local + ID do Drive + `original_name` ou correspondência de hash/metadados confiáveis. Propor prévia de nomes, tratar arquivos ativos, colisões e saves pareados por emulador, atualizar caminhos de forma consistente com reversão e testar ROMs de teste. Ambíguos ficam para revisão. Escolha explícita do dono: publicar a revisão visual agora. Nenhuma ROM real foi renomeada nesta entrega. |
| A4 e plataforma | Fluxo protegido de cadastro/ROM do Drive. Fora do contrato protegido já existem plataforma explícita desconhecida e compatibilidade por extensão. Em métodos protegidos ainda pode haver PC presumido no cadastro manual ou catálogo ambíguo. Mudança exige proposta pontual, sem interferir no fluxo de vínculo. |
| ROM local e updates/DLC | Movimentar a ROM local exige preservar saves, associação, idempotência e fronteiras de volume. Fechar/trocar só ROM dentro do emulador depende de integração comprovada. Identificação ou instalação de update/DLC Switch depende de emulador, versão e API/comandos documentados. Extensão ou nome não comprova tipo, estado ou identidade. |
| Windows físico | Restaurar/maximizar em múltiplos monitores/DPIs, uso prolongado/inatividade, UAC com consentimento real, cofre/contas, captura WGC sem foco em jogos reais e DirectX/tela cheia, launchers/filhos, HSR, codec de vídeo e controle USB. Bluetooth foi confirmado pelo dono em build anterior. |
| Console e preços | Comprovar fonte autorizada por identidade de plataforma/edição/região e BRL para Switch/PlayStation/Xbox. Ofertas sem esse vínculo ficam ausentes com motivo. Desconto requer original explícito da mesma oferta. Usar credenciais pelo cofre, nunca pelo chat. |
| Saves e Drive | Backups e restauração são locais, com hash, manifesto e preservação da versão anterior. O OAuth Drive é somente leitura para ROMs. Upload/sincronização de saves e conflitos exigem outro escopo e autorização. Integrações planejadas, como conquistas adicionais, só devem ser anunciadas após comprovação. |

## Fluxo de trabalho para quem assumir

- Trabalhe no repositório e confira `git status` antes de editar. Para visual, reproduza com dados sintéticos e inspecione também o tamanho de janela que o dono mostrou. Preserve disposição aprovada quando o pedido for ajuste pontual. Não interrompa progresso por escolhas rotineiras. Se a tarefa muda o escopo ou afeta arquivos reais, explicite a decisão e avance nas partes independentes.
- Em validação local, use `QT_QPA_PLATFORM=offscreen` e `CHECKPOINT_TEST_ROOT` novo. Comando de suíte `python -X faulthandler -m pytest tests -q -p no:cacheprovider`. Smoke `python -m checkpoint.app --smoke-test --data-dir <pasta-nova>`. Nunca use o banco pessoal para testes ou migração. Evite desembrulhar vários ZIPs Windows ao mesmo tempo em um workspace com pouco disco.
- Para publicar, confirme autorização, identidade do remoto, versão e consistência dos dois arquivos de versão, commit e tag. O workflow existente **Windows release** roda a suíte, monta app e atualizador, verifica código e executável extraído, produz evidência visual e publica pré-release. **Windows UI validation** gera artefato de revisão sem release. Histórico de tags/releases, contas pessoais e originais devem ser preservados. As credenciais ficam no cofre ou nas permissões do ambiente, sem registrar valores no Git.
- Quando alguém pedir “continue” ou status, mantenha as decisões já tomadas, informe etapa e bloqueio reais e prossiga. Ao entregar, diga o que mudou, qual pacote corresponde ao código, o que foi testado e o que só poderá ser confirmado no PC do dono. Use links de download verificáveis.

**Referências de trabalho.** [DESIGN.md](DESIGN.md) · [INTEGRATIONS.md](INTEGRATIONS.md) · [CLOUD_SETUP.md](CLOUD_SETUP.md) · [PLANO_POS_0139.md](PLANO_POS_0139.md) · [PLANO_ESTABILIDADE_0139.md](PLANO_ESTABILIDADE_0139.md) · [CHANGELOG.md](CHANGELOG.md) · [Evidências da rodada de estabilidade](evidence/estabilidade-0139).

## Publicação 0.1.40 confirmada

A pré-release foi publicada em 21/11/2026 às 20h42 de Brasília e conferida novamente em 22/11/2026. Fonte e tag apontam para `242c731df14eab23904693b9f1e86cae8bb9ad57`. Build e publicação tiveram sucesso na [execução Windows 44962627890](https://github.com/pedroalexcarneiro/Checkpoint/actions/runs/44962627890). A documentação de fechamento foi adicionada posteriormente à branch e preserva a tag do pacote.

- Linux aprovou 909 testes em 606,64 s, além do smoke de seis páginas e integridade SQLite. Windows/Python 3.12.10 aprovou os mesmos 909 testes, zero falhas, erros ou skips. Fonte e executável extraído passaram por abertura normal nativa, seis páginas, cadastro completo, auxiliar, atualizador e SQLite.
- As tentativas iniciais da suíte Windows encerraram com código nativo 0xC0000409. O diagnóstico em branch própria registrou a mensagem Qt **Cannot create window: no screens available** depois dos testes de encerramento de janelas/processos. A suíte Windows agora usa processos independentes por lote, com o módulo de operações isoladas em seu próprio processo. A coleta foi comparada com a suíte integral e inclui exatamente os 909 casos. Os workflows de diagnóstico permanecem históricos e não são a branch do produto.
- O script de execução e reunião JUnit é `scripts/run_windows_tests.py`. O workflow publicador chama esse script e só prossegue quando todos os lotes aprovam. A suíte integral Linux continua disponível pelo comando original.
- Os dez arquivos públicos da release foram baixados e conferidos contra tamanho e SHA-256 informados pelo GitHub. Os dois ZIPs passaram na verificação CRC. O ZIP Windows mede 85.849.174 bytes e tem SHA-256 `be237aa616e0f3d2628fd2603bf3d5709d7f355fdb7e6d4b830a434c69375c8a`.
- O relatório público de validação confirma os 909 testes Windows. A tentativa adicional de baixar o artefato JUnit privado via CLI recebeu Forbidden no armazenamento de Actions. A verificação pública dos arquivos e do relatório da release concluiu com sucesso.
- O runner já elevado não homologa consentimento UAC, contas ou cofre pessoais. Captura real em jogos, outros monitores/DPIs e os demais itens da tabela de pendências continuam dependentes de comprovação. A recuperação dos nomes físicos de ROMs antigas permanece para a próxima rodada, conforme a escolha do dono.

[Download Windows x64](https://github.com/pedroalexcarneiro/Checkpoint/releases/download/v0.1.40/Checkpoint-0.1.40-windows-x64.zip) · [Release e arquivos](https://github.com/pedroalexcarneiro/Checkpoint/releases/tag/v0.1.40) · [Validação pública](https://github.com/pedroalexcarneiro/Checkpoint/releases/download/v0.1.40/Checkpoint-0.1.40-validation.txt)

## Preparação posterior do desconto real

A execução de revisão 46317983340, código dcb1a6f, concluiu com sucesso depois da correção do caminho do coletor Windows. Antes de enviar esse pacote, a consulta pública real identificou o campo de referência ainda ausente. A candidata foi atualizada para incluir **label-base-price**, tooltip da base Steam e revisão de cache. O pacote anterior não é a entrega final ao dono; conferir a execução e o commit mais recentes registrados em PROJECT_STATUS.md. Nenhuma dessas revisões criou release ou tag.

## Candidata final após a correção pública de preços

Código: `c1be3dc04c60d2b49e106b7d6b45a5e57afde423`. A suíte integral Linux aprovou **925 testes em 135,17 s**, zero falhas/erros/skips. A compilação Windows correspondente é [46319192948](https://github.com/pedroalexcarneiro/Checkpoint/actions/runs/46319192948). Ela deve substituir os artefatos anteriores de 0.1.41 no envio ao dono, pois contém a leitura real de label-base-price e a renovação das cotações antigas.

Continuam proibidos lançamento de release, criação de tag ou atualização da release 0.1.40 nesta etapa. Depois do teste do dono, ajustes no código devem usar outra versão se precisarem ser identificados como atualização distinta; não reaproveitar silenciosamente um ZIP já entregue com conteúdo diferente.


## Entrega final de teste conferida — 29/11/2026

A execução Windows **46319192948** concluiu com sucesso para o código
`c1be3dc04c60d2b49e106b7d6b45a5e57afde423`: **925 testes**, zero falhas,
erros ou skips, além dos smokes da fonte e do executável extraído, seis páginas,
SQLite, cadastro, auxiliar, atualizador e abertura/fechamento nativo.
A suíte integral Linux aprovou os mesmos 925 casos em 135,17 s.

Pacote entregue: `Checkpoint-0.1.41-teste-windows-x64.zip`, **95.186.284 bytes**.
SHA-256: `a8efef85d65ed855d8604e4b0f3340a09534f5814d86ce9a4c4fa785133c988a`.
CRC do ZIP aprovado; executável Windows x64 e QtMultimedia presentes.
O artefato de origem é 15332509165 da execução acima. Capturas Windows com
massa sintética estão em `evidence/ui-0.1.41/`; não são dados pessoais do dono.

Após duas respostas HTTP 500 do primeiro provedor temporário, somente o ZIP
foi enviado ao Filebin, com expiração em 06/12/2026. O arquivo foi baixado
novamente pelo fluxo normal de confirmação e seu tamanho e SHA-256 conferem.
O recipiente foi bloqueado para escrita. O endereço temporário é enviado no
chat, sem incorporá-lo ao repositório. A página pede **Proceed to download**.
Extrair em pasta nova e abrir `Checkpoint.exe`.

**Nenhuma release ou tag foi criada, e main não foi atualizada.** A versão
publicada continua 0.1.40. Esta entrega aguarda avaliação do dono antes de
qualquer lançamento. O commit documental posterior apenas registra a validação;
o binário corresponde ao código c1be3dc indicado acima.
Integrações autenticadas pessoais, jogos reais, monitores/DPIs e consentimento
UAC permanecem fora da comprovação automatizada. Não confundir esta entrega
concluída com aprovação de publicação.

### Pacote de teste conferido e enviado — 30/11/2026

Arquivo: `Checkpoint-0.1.42-teste-windows-x64.zip`, **95,193,239 bytes**.
SHA-256: `9911d42660127a33db4ef308bc65c2d36e64f12c77cd96af366ede62442e2d9f`.
ZIP CRC aprovado; executável Windows x64 e QtMultimedia confirmados. Artefato
GitHub 15343708324, código do binário `1c3246c7ad2c49566b111e8b35d85ec320b9dbe8`. O artefato
intermediário e2afc84 foi cancelado e não é a entrega ao dono.

Somente este ZIP foi enviado ao serviço temporário tmpfiles.org. O fluxo normal
da página de download foi executado de ponta a ponta, e o arquivo baixado tem
mesmo tamanho e SHA-256. O link dura aproximadamente uma hora e é enviado
somente no chat. A cópia local antiga do ZIP 0.1.41 foi removida para liberar
espaço de preparação; o artefato original continua no GitHub.

Extrair em pasta nova e abrir Checkpoint.exe. Em Desejos, Atualizar preços refaz
a consulta sem depender da idade do cache; se a fonte não confirmar o original,
o cartão informa o estado e não inventa percentual. A confirmação na rede/cache
pessoais e a aprovação visual do dono continuam pendentes. Nenhum banco pessoal
foi aberto neste trabalho. Sem release/tag/main. Documentação final é posterior
ao commit do executável e não altera os bytes deste pacote.

Evidências pequenas versionadas em evidence/ui-0.1.42; testes e smokes completos
no workflow de revisão 46345044048. JUnit Windows: 932, zero falhas/erros/skips.
Linux: 932 em 137,29 s. A suíte e os dois ensaios nativos não substituem a revisão
visual do dono nem a execução com seus arquivos reais.
