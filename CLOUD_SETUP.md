# Ambiente de desenvolvimento

Use Python 3.12 e instale requirements-tested.txt e o projeto editável sem dependências adicionais. Confirme branch e versão antes de editar; esta revisão está em fix/0.1.29.

No Linux, use QT_QPA_PLATFORM=offscreen para testes e capturas. Nunca use a pasta real do usuário: selecione diretórios novos com --data-dir e CHECKPOINT_TEST_ROOT. O cofre real não deve ser consultado por testes. Consulte TESTING.md e SETUP.md.

Não copie arquivos de credenciais nem exponha variáveis de ambiente ou configurações de autenticação. Falhas de rede devem ser registradas por categoria, sem URLs privadas ou valores secretos.

Nesta conclusão, a documentação GG.deals foi consultada pela ferramenta web. O cliente HTTP do executor retornou URLError; os domínios GG.deals não constam na política aplicada. Não houve consulta autenticada real à API nem leitura de chave real. Testes usam respostas e cofre controlados em memória.


## Atualização de evidência — 29/11/2026, candidata 0.1.41

A restrição de GG.deals descrita acima é histórica. Nesta sessão, a consulta pública BR de Persona 5 Royal por Steam AppID retornou preços em reais e linhas de oferta. Foi confirmado o campo `label-base-price` (referência 249,90 / atual 59,90 / 76% na oferta Nuuvem), cuja leitura foi corrigida. Isso não comprova autenticação na API da conta do dono. Revalidar a política do ambiente em cada sessão, sem copiar credenciais para a nuvem.
