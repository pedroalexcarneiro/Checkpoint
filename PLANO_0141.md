# Checkpoint 0.1.41 — feed, perfil e revisão de uso

Pedido aprovado em 29/11/2026. Base publicada 0.1.40, branch feat/0141-feed-perfil-memorias.
A referência visual é checkpoint-perfil-banner-amplo.html, aprovada na conversa.

## Entrega

- Início com banner clicável, últimos jogos em faixa de largura total, resumo e ofertas com alturas equivalentes abaixo e feed pessoal real, sem filtros ou textos promocionais.
- Lateral com Configurações após Estatísticas, busca antes dos jogos e perfil no topo direito.
- Perfil com expansão circular a partir do avatar, desfoque e altura limitada, banner panorâmico editável, foto/nome sobre a arte, Bio de 200 caracteres em campo fixo, jogo favorito individual, até vinte jogos favoritos, quatro jogos em Quero jogar, capas 2:3 e escolha de catálogo ou biblioteca. Aviso horizontal ao sair sem salvar.
- Memórias recupera caminhos de mídias movidas para a pasta explicitamente associada ao mesmo jogo, preservando IDs, legenda e data. Evitar associações ambíguas. Vídeos recebem miniatura de frame decodificado em segundo plano.
- Voltar da ficha usa a página de origem.
- Downloads compacto com detalhes expansíveis e pastas acima da fila. Remover Desejos removidos e expor Revisar sessões interrompidas fora de Avançado.
- Revisar apresentação de emuladores e perfis.
- Regressões específicas, suíte completa, capturas Qt, smoke isolado, documentação e commits.

Autorizações de publicação da 0.1.40 são históricas. Esta rodada prepara a nova versão e valida localmente. Credenciais, arquivos de mídia pessoais, ROMs e saves não são usados nos testes.

## Ajustes adicionais pedidos durante a implementação

- Referência `checkpoint-prototipo-v8.html` do Claude para polimento das demais abas; não substituir o Início já aprovado nem copiar métricas fictícias.
- Desejos: desconto percentual visível, original riscado e atual lado a lado. A API oficial não traz o preço original; complemento público deve verificar a oferta, edição e moeda. Corrigido o endereço oficial de redirecionamento por Steam ID, anteriormente rejeitado antes da consulta. Complemento ligado por padrão, preservando uma desativação explícita salva.
- O filtro de plataformas filtra somente os desejos existentes e não consulta preços de consoles. Listar apenas famílias presentes; ocultar o controle se houver somente uma plataforma; limpar uma escolha persistida que deixou de existir.
- Substituir popup nativo de coleções por painel com busca e ações Criar coleção/Gerenciar separadas dos itens de filtro. IDs, membros, filtros combinados e persistência anteriores permanecem.

## Estado da candidata de teste

As mudanças de Início, lateral, perfil, feed, preços, coleções e correções funcionais estão implementadas. O perfil é um widget filho do aplicativo, não uma janela independente; acompanha movimentação/redimensionamento e mantém expansão/recolhimento circular. O avatar no banner foi aumentado de 76 para **92 px** a pedido posterior do dono. Miniaturas do perfil usam o cache assíncrono existente.

A leitura de Memórias ao reativar o app não deve provocar confirmação de operação ativa ao fechar: encerra a leitura independente, aguarda brevemente e termina o fechamento quando necessário, sem destruir thread em execução. Há regressão específica.

Em 29/11 o dono reforçou: **não lançar ainda; enviar a versão de teste primeiro**. A preparação do ZIP Windows pode usar uma branch de revisão e o workflow `windows-ui-validation.yml`, que não tem publicação de release. Não executar `windows-release.yml`, não criar tag e não alterar 0.1.40. O relatório completo deve acompanhar o teste antes de qualquer lançamento.

Validação: testes direcionados e capturas Qt em 1000×700, 1280×800 e 1920×1080 já executados. A suíte integral de uma só sessão apresentou falha nativa do Qt; lote de 30 arquivos também não isolou completamente os ciclos de vida. A execução agora usa um processo Qt por módulo, com todos os casos preservados e JUnit reunido. Conferir resultado final, contagem e pacote em PROJECT_STATUS.md e RELATORIO_CONTINUIDADE_CHECKPOINT.md. Não inferir Windows a partir de Linux.

## Evidência da candidata b098052

Após corrigir a vida útil dos widgets de teste e a leitura do índice no fechamento, o comando integral original aprovou **922 testes Linux em 129,95 s**, zero falhas/erros/skips. A execução Windows de revisão é 46316853214, sem etapa de publicação. ZIP e verificação final ainda dependem de seu resultado. O executável de teste deve corresponder ao código b098052; alterações documentais posteriores não alteram a versão publicada.

A primeira execução Windows aprovou 922 casos e o ZIP extraído; o coletor adicional de capturas falhou por usar a letra de unidade no argumento da plataforma Qt. Corrigido o carregamento relativo de screen.json e antecipada a preservação do artefato já verificado. Nenhum módulo do aplicativo foi alterado nessa correção auxiliar.

## Campo público de referência — correção confirmada antes da entrega

A consulta real Persona 5 Royal BR retornava 5990 centavos, mas o parser ignorava `label-base-price`. Reconhecido o campo, foram confirmados 24990 centavos de referência e 76% na mesma oferta Nuuvem. O GG.deals identifica base Steam recomendada; o tooltip preserva essa informação. Revisão 2 das cotações invalida uma vez o cache antigo de sucesso. O pacote de dcb1a6f não será entregue sem esta correção. Nova rodada focada aprovada em 66 testes; suíte completa e build da candidata atualizada seguem antes do envio.

Candidata final de código `c1be3dc`: **925 testes Linux aprovados em 135,17 s**, sem falhas/erros/skips. Execução Windows 46319192948. Somente o artefato desta candidata deve ser entregue, com conferência de SHA-256 e CRC após o download.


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
