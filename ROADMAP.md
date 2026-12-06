# Próximos passos

## Teste separado 0.1.43 — 06/12/2026

Build isolada com UI asInvoker e elevação pontual entregue para avaliação,
sem release/tag/main. Snapshot, cofre separado e abertura nativa como conta
padrão validados com fixtures; 942 testes Linux e Windows aprovados. Permanecem
homologação pessoal, consentimento UAC e jogos/integrações reais. Esta rodada
não conclui a revisão global de design nem recupera mídias já ausentes.
Detalhes em PLANO_0143_USUARIO_PADRAO.md.


## 0.1.42 — avaliação do pacote de teste

Cálculo das abas corrigido após log; revisão de composição/cadastro, pesquisa
em Memórias e atualização explícita de preços incluídos. 932 testes Linux e
Windows, smokes do ZIP e fluxo de ficha em backend windows com DPI 100/150%
aprovados. ZIP de teste conferido para envio por link temporário. Aguardar
feedback visual e execução pessoal; não publicar release/tag nem atualizar main.


## 0.1.41 — revisão antes de lançamento

Implementação da nova composição, perfil e correções locais concluída; fechar
validação integral em processos Qt isolados, build e smoke Windows do ZIP,
conferir integridade e enviar pacote de teste com relatório completo ao dono.
**Não publicar release/tag.** Aguardar avaliação da versão de teste; o dono vai
indicando ajustes das demais abas durante essa revisão. Nomes físicos de ROMs,
Steam Família e preços de console não foram adicionados a esta entrega.


## Revisão local pós-0.1.39

Código d808f76 aprovado em 808 testes Linux e smoke isolado; relatório/capturas
em RELATORIO_POS_0139.md e RELATORIO_POS_0139_TESTES.md. Próximos gates:
revisão visual pelo dono e integrações autenticadas. Windows/pacote aprovados
na execução 44749088810, com 808 testes e abertura nativa do ZIP extraído.
Artifact gerado sem nova release e sem mover tags. Consulta console segue pendente.

## Após as correções 0.1.39

0.1.39 publicada em 7703d80 após 764 testes em cada plataforma, pacote extraído
validado e hashes/CRC conferidos. Próxima homologação: quadros sucessivos no
HSR real e atualização imediata na biblioteca do dono; os testes Windows nativos
usaram duas janelas próprias. Demais pendências de integrações permanecem.

Gates Linux/Windows/pacote e publicação concluídos conforme autorização posterior
expressa do dono. Não declarar o projeto inteiro
concluído: console depende de cobertura/identidade/plano comprovados; saves/Drive
precisam de escopo e autorização separados para upload. A4 e fechar somente ROM
com emulador vivo seguem separados, sem troca automática de ROM.

Homologação no PC do dono: UAC/conta/cofre, captura real, emuladores/launchers,
DPI/monitores nativos e uso do pacote atual. Capturas de fixture e runner não
substituem essa homologação. Diagnóstico/propostas em DIAGNOSTICO_INTEGRACOES_0139.md.

Complemento da captura: confirmar quadros sucessivos no HSR real após o novo
backend de área cliente visível. Janelas controladas vermelho/azul verificam
quadros novos, sem prometer cobertura de DirectX/tela cheia/proteções do jogo.

## Após a correção 0.1.38

Hotfix de abertura publicado em c4a7e1d após 700 testes Windows, abertura nativa do executável extraído e conferência dos dez arquivos. Próximo retorno esperado: confirmar abertura no PC do dono. Homologação de UAC interativo/moldura/captura/contas/emuladores e capacidade de preços console continuam separados. A4 e fechar só ROM mantêm seus limites. Autorizações anteriores não substituem decisão sobre novas versões.

## Após a pré-release 0.1.37

Publicado v0.1.37 no commit c526cb4 após 695 testes Windows e validação do pacote extraído. Prioridades: uso real no PC do dono, UAC/moldura/captura/launchers/emuladores/contas/DPI/monitores; capacidade autenticada de preços console e original individual. A4 e fechar só ROM continuam separados; troca automática descartada. Não presumir autorização de uma próxima versão a partir deste lançamento.

Preparação e versões anteriores abaixo são históricas.

## Rodada atual 0.1.37 — lançamento autorizado após verificações

Concluir suíte integral e smokes/capturas e reunir relatórios. Revisão visual com o dono não é presumida por gerar capturas. Durante a validação final, o dono autorizou lançar a versão depois das verificações; próximos passos são envio da branch e workflow Windows existente, sem alterar workflows ou tags anteriores.

Pendências importantes: homologar pacote Windows com moldura integrada/Snap/DPI/monitores/área útil/fechamento; UAC com dados/cofre/launchers/Steam/emuladores/captura/atualizador; demonstrar fonte autenticada console com identidade/plataforma/edição/região e original individual. Filtro de plataforma não é consulta console pronta. Se nova fonte for necessária, apresentar capacidade/manutenção/dependências antes de adotá-la. Não pedir tokens no chat.

A4 permanece protegido e separado; troca automática de ROM descartada. Fechar somente ROM mantendo processo aberto continua limitação conhecida. Autorização da 0.1.37 não resolve esses limites nem valida o PC do dono.

## Após a pré-release 0.1.36

Publicado v0.1.36 em 15/11/2026 após 613 testes Windows e validação do pacote extraído. Próximas validações: uso real no PC do dono, captura de jogos/emuladores e DPI; cobertura autenticada de preços por plataforma/edição e original individual da fonte oficial. A4 e encerrar somente a ROM seguem pendências separadas. O lançamento autorizado foi concluído; planos anteriores abaixo descrevem o estado histórico.

## Prioridades atuais — alvo 0.1.36, sem lançamento

Concluir validação local e revisão visual da rodada em fix/0.1.36-ajustes. Pendências concretas: Windows real/pacote correspondente para captura global e redimensionamento/DPI; associação de filhos/launchers mediante prova; cobertura autenticada GG.deals para plataforma/edição console; contrato de original individual da fonte oficial antes de ampliar descontos.

A4 permanece bloqueado pelo contrato protegido. Fechar somente a ROM requer sinais confiáveis por emulador/versão; não foi substituído por foco, timeout ou botão manual. Publicação continua dependendo de autorização posterior, não desta rodada. Planos anteriores abaixo são históricos.

A revisão 0.1.29 prioriza uso cotidiano, fichas completas, estabilidade de diálogos e fidelidade às decisões visuais. Consulte PROJECT_STATUS.md para o estado atual.

Dependem do dono: revisão das capturas, validação em Windows real e DPIs diferentes, contas reais das integrações, configuração da chave GG.deals no cofre e decisão sobre fonte de preço original para eventual percentual, remoção da pré-release anterior publicada por engano. Fusão dos três componentes de cadastro permanece uma decisão futura; não foi executada. Evoluções devem preservar identidades confirmadas, dados e edições manuais.
