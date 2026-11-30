# Revisão da versão de teste 0.1.41

## Revisão reaberta após teste do dono — 29/11/2026

A entrega 0.1.41 **não foi aprovada**. O dono relatou crash ao clicar no jogo
Zelda para abrir a ficha, perfil com sobreposições, cadastro maior que a janela,
descontos ainda ausentes e rejeitou o feed e o resumo semanal entregues.
Os testes anteriores não comprovavam fidelidade visual nem ausência desse crash.
Não publicar release, tag ou atualizar main. Não declarar esta revisão concluída.

O primeiro vídeo recortado foi acessível (55,19 s; 30.727.748 bytes); o segundo
recorte e os dois vídeos anteriores ultrapassaram 32 MiB. Frames do vídeo foram
vistos: lista de atividades excessivamente larga, miniaturas pequenas e muito
espaço vazio; troca de coleções no perfil deixa conteúdo antigo visível.
Capturas e vídeo do dono são privados e não devem entrar no repositório.

Trabalho local nesta revisão: cadastro limitado à geometria da janela com ações
acessíveis; busca digitável por parte do nome em Memórias; restauração do estilo
dos valores semanais e remoção do gráfico que não pertence à referência aprovada;
publicações de memórias com avatar e coluna compacta de sessões conforme o HTML
aprovado `docs/references/checkpoint-perfil-aprovado.html`. Widgets antigos do
perfil são ocultos antes da exclusão adiada. Conferência visual Linux com dados
sintéticos é intermediária, não homologação Windows nem aprovação do dono.

**Pendentes:** diagnosticar crash da ficha a partir de `native-crash.log`;
identificar por que a lista pessoal não recebe desconto; revisar perfil, composição
com dados reais e homologar o novo pacote no Windows antes de enviar.
Consulta pública Persona 5 Royal por Steam ID 1687950 confirmou 24990/5990/76%
na oferta Nuuvem, mas isso não comprova a atualização do cache pessoal. OMORI
retornou oferta sem original confirmado; não inventar preço anterior ou percentual.


### Validação desta revisão local

Com `CHECKPOINT_TEST_ROOT=/tmp/checkpoint-feedback-tests`, o comando
`python -m pytest tests -q -p no:cacheprovider` aprovou **928 testes em 135,97 s**,
zero falhas/erros/skips. Os casos de geometria do cadastro, busca parcial por nome
e preservação dos métodos protegidos estão incluídos. Antes disso, 48 testes
direcionados aprovaram o cadastro, o fluxo de salvar/abrir ficha e a proteção do
registro. O limite geométrico fica no módulo de apresentação do cadastro; não
foi reaproveitado o filtro genérico de pintura do diálogo, que causou um
encerramento no ensaio do Drive durante o desenvolvimento. Esse ensaio não
comprova que a causa seja a mesma do crash Windows relatado pelo dono.

Uma primeira execução sem raiz absoluta de testes teve 18 falhas, incluindo
comparações de caminhos relativos/absolutos, o encerramento acima e timeout de
processo. A rodada seguinte, com raiz absoluta, teve 927 aprovações e uma falha
da proteção de métodos; a implementação de geometria foi movida para a camada
de apresentação, preservando a proteção sem afrouxar a asserção. A rodada final
integral teve 928 aprovações. Não usar só a contagem anterior como prova de
correção do crash pessoal.

Não houve validação Windows deste novo código, novo ZIP, lançamento ou tag.
O crash do Zelda e a ausência de desconto na lista pessoal continuam abertos.
Próxima evidência necessária: `native-crash.log` e `checkpoint.log` da execução
com problema, normalmente em `%LOCALAPPDATA%\Checkpoint`. Não enviar esses
logs privados ao repositório. O próximo ZIP entregue deve ter identificação
distinta do 0.1.41 anterior; só gerar a entrega após fechar os bloqueios.

## Diagnóstico do native-crash.log e candidata 0.1.42

O log privado enviado em 30/11/2026 UTC contém vários registros acumulados.
Os dois últimos registram `Windows fatal exception: stack overflow` em
`CurrentPageTabs.sizeHint`, ui_components.py linha 220 da versão entregue.
Registros anteriores citam moldura nativa e atalho global; não atribuir todos
à mesma execução nem tratar esses registros antigos como regressões novas.
O log bruto e seus dados privados não foram incluídos no repositório.

O cálculo das abas agora usa o layout da aba ativa com proteção explícita contra
reentrada entre sizeHint/minimumSizeHint/heightForWidth. A reentrada retorna a
última medida estável, sem consultar outro virtual do Qt. A medição volta a ficar
liberada em finally. Abas extensas continuam sem esticar a Visão geral.

16 testes direcionados passaram. O ensaio isolado Linux em loop Qt real abriu
duas fichas, incluindo Zelda, alternou as quatro abas em três tamanhos de janela
(24 etapas), sem erro e com SQLite íntegro. Usa descrições e memórias sintéticas,
não o banco ou os arquivos do dono. A suíte integral Linux e a validação Windows
estão pendentes neste commit. O workflow de revisão agora também executa o
mesmo fluxo com backend **windows** real, em escala 100% e 150%, antes do build.
Não substituir essa validação por offscreen nem afirmar homologação pessoal.

Versão da próxima candidata: **0.1.42**, para distinguir o próximo ZIP de teste
da entrega anterior. Somente branch de revisão e workflow sem publicação.
Sem release, tag, main ou atualização automática. Descontos na lista pessoal
permanecem pendentes; a consulta pública positiva não diagnostica o cache do dono.

### Atualização explícita dos preços — candidata 0.1.42

O dono informou que nenhum tooltip aparece sobre o traço do desconto. A página
agora oferece Atualizar preços, ao lado de Adicionar desejo, para invalidar a
validade temporal das cotações e executar a fila mesmo com consulta automática
desligada. A cotação anterior permanece visível até a resposta; o botão indica
trabalho e volta a ficar disponível ao esvaziar a fila. A ausência de original
passa a mostrar estado visível, como consulta indisponível ou valores divergentes,
sem depender de hover e sem inventar percentual.

Dois testes novos cobrem cache recente de complemento indisponível seguido de
atualização explícita e renderização de 249,90 / 59,90 / 76% com HTML de fixture;
o auxiliar de teste abre outra conexão SQLite na thread e a fila/UI são reais.
São testes controlados, não autenticação na conta do dono. Total direcionado de
preços: 37 aprovações. Ensaio adicional com base controlada de 5990 centavos e
consulta pública real confirmou details_state=verified na oferta Nuuvem de
Persona 5 Royal. Isso não comprova o estado/rede/cache da instalação pessoal.

O código anterior da proteção de abas aprovou 930 testes Linux em 135,26 s.
A suíte integral desta candidata com atualização explícita de preços será
registrada após conclusão. O build de teste deve incluir ambos os ajustes;
não entregar o artefato intermediário apenas com a correção da ficha.
