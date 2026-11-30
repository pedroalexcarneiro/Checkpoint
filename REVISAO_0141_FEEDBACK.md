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
