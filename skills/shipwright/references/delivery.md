# Revisão, validação e entrega

## Unidade de trabalho

Antes de criar uma branch, siga o [guia de branches e PRs](branches-and-prs.md). Para uma entrega local com várias slices, nomeie a branch pelo objetivo da feature inteira. Com publicação por unidade, nomeie cada branch pelo resultado daquela unidade.

- **Local** — use uma branch de tarefa seguindo a convenção do projeto, reaproveitando a atual se for a correta. Sem Git, omita branch e commit. Para feature nova, revise e valide o plano, registre-o em commit próprio e siga com um commit por slice aprovada na mesma branch. Não crie PRs locais fictícios.
- **Com publicação autorizada** — use uma branch e um PR por unidade. O plano da feature entra em PR próprio. Aguarde o merge, atualize a base e inicie a próxima slice. Se o merge for humano, indique a dependência e respeite o limite da etapa. Não empilhe PRs por iniciativa própria.
- **Somente review** — examine o alvo pedido sem alterar a árvore, o índice ou o histórico. Devolva os achados e encerre. Ao receber autorização para corrigir, siga a rota de implementação adequada.
- **Release isolada** — valide a revisão já integrada e os pré-requisitos do projeto. Não crie uma mudança de código artificial para justificar a publicação.

Antes de editar, combine com o dev a unidade, o critério que será demonstrado e como detectar regressão. Use testes focados no ciclo curto e execute os checks exigidos pela CI para a superfície alterada, incluindo geração, tipos, lint e build quando pertinentes. Confira o diff completo e arquivos novos. Investigue falhas, preservando a saída necessária para reproduzi-las.

Para `perf` ou alegação de ganho, aplique o [protocolo de medição](performance.md) antes da edição e na versão candidata.

## Revisão independente por risco

Em review explícito, respeite as lentes solicitadas. Na entrega, as três primeiras lentes abaixo são principais. Inclua correção funcional se mudou comportamento, UX em interfaces e confiabilidade para estratégias de teste novas ou fluxos críticos. Em documentação, confira consistência, contratos e exemplos perigosos.

- **Quick** — revise diretamente o diff e o risco. Se surgir risco maior, reclassifique antes de liberar.
- **Standard** — um revisor independente do autor cobre as três lentes principais e as adicionais aplicáveis. Peça cobertura e lacunas por lente. Separe a revisão quando faltar especialidade ou cobertura.
- **Advanced e Critical** — use revisores distintos por lente, em paralelo conforme disponibilidade. Preserve independência entre autor, especialistas de [segurança](security.md) pertinentes e validador. Reaproveite a revisão especializada nos controles cobertos e confira o restante, inclusive concorrência.

Envie a mesma revisão, diff completo incluindo arquivos novos, critérios, escopo e lentes pertinentes, sem vereditos de terceiros. Se não puder delegar, faça passagens separadas e declare a falta de independência. Reavalie a cobertura quando o diff mudar.

| Lente | Onde buscar falhas |
|---|---|
| Segurança e concorrência | Fronteiras de confiança, autorização por recurso, isolamento de dados, logs, atomicidade, repetição, cancelamento e ordenação de eventos. |
| Performance | Volume realista, consultas repetidas, trabalho no caminho crítico, bloqueios, memória, concorrência excessiva e custo de rede ou renderização. Diferencie risco estimado de regressão medida. |
| Arquitetura e padrões | Contratos públicos, limites de módulos, diretórios, nomenclatura, consistência de dados, migrações e complexidade desnecessária. |
| Correção funcional | Critérios sem implementação, transições de estado, erros, limites, arredondamento e compatibilidade. |
| UX e acessibilidade | Hierarquia, recuperação, teclado, leitor de tela, legibilidade, responsividade e consistência visual. |
| Testes e confiabilidade | Cenários ignorados, asserções frágeis, dependência de ordem, isolamento e falsos positivos. |

Consolide duplicatas e confirme cada condição no diff. Priorize por impacto e probabilidade. Classifique como crítico um dano grave imediato, como perda de dados. Alto cobre quebra importante em uso plausível. Médio cobre defeito reproduzível de impacto limitado. Baixo cobre melhoria de baixo risco sem falha de aceite. Preferência estética isolada não bloqueia entrega.

| ID e gravidade | Lente e local | Condição e efeito | Evidência | Correção ou teste | Estado |
|---|---|---|---|---|---|

Atribua um identificador estável como REV-003. Use a tabela para achados reais em ordem de gravidade. O dev pode contestar com evidência reproduzível. A coordenação verifica o contrato, reproduz quando possível e registra a decisão e a prova antes de descartar um falso positivo. Um achado pendente não desaparece ao mudar de agente. Sem achados, informe cobertura e lacunas.

## Validação independente

O validador recebe critérios e versão, sem depender do parecer do dev. Escolha a superfície mais próxima do uso real que o ambiente permite.

| Superfície | Verificação útil |
|---|---|
| Biblioteca ou CLI | Use um consumidor mínimo ou invoque o binário construído. Confira saída, erros, código de retorno e compatibilidade. |
| API, banco ou worker | Use serviço descartável, dados sintéticos e o contrato real. Verifique permissões, repetição e efeitos persistidos quando relevantes. |
| Interface | Exercite o fluxo pelo cliente, incluindo falha, teclado e tamanhos relevantes. Diferencie inspeção de código de interação efetiva. |
| Plugin, serviço ou sistema distribuído | Suba o runtime compatível isolado e use cliente ou bot de teste quando disponível. Confira logs, eventos e encerramento. |
| Conteúdo ou plano | Confira exemplos, links internos, consistência de contratos e cobertura de critérios. Renderize quando o formato e o projeto permitirem. |

Para cada critério registre versão, ambiente, ação, esperado, observado e estado (passou, falhou, bloqueado ou não aplicável com motivo). Guarde evidências úteis sem segredos. Simulação não comprova execução em servidor. Limpe os recursos próprios inclusive após falha.

## Correções e parada

1. Encaminhe achados confirmados críticos, altos e médios e falhas de aceite ao dev em um lote por rodada. Documente baixos restantes. Se um baixo viola o aceite, trate como falha de aceite.
2. Após corrigir, repita testes e build afetados, revisão da nova versão e validação dos critérios. Amplie a verificação se a correção atravessar módulos. Cada nova correção invalida evidências que dependiam da versão anterior.
3. Limite a três rodadas de correção por unidade, contando revisão e validação juntas. Se restar bloqueio, interrompa a entrega dessa unidade, informe tentativas e decisão necessária. Não reinicie o contador ao trocar de agente.
4. Antes de migração destrutiva ou quebra de contrato público não autorizada, apresente impacto, alternativa compatível e reversão. Aguarde decisão para a ação de risco. Se faltar acesso, credencial ou ferramenta para verificação obrigatória, tente alternativas equivalentes permitidas e conclua checagens independentes. Informe o bloqueio e solicite apenas o que faltar por canal adequado.

## Commit e publicação

Confirme a [Definition of Done](quality.md) da etapa local. Prepare apenas arquivos ou trechos de autoria autorizada. Confira o índice e o diff exato contra a versão validada. Se houver mistura sem separação segura, pare antes do commit. Aplique o [guia de mensagens](commits.md) ao diff preparado. Verifique a mensagem gravada, o hash e o estado final. Se um hook mudar o conteúdo, revalide o que mudou.

Sem autorização de publicação, encerre aqui. Com autorização, siga o [procedimento de abertura de PR](branches-and-prs.md#abertura-do-pr) e acompanhe a CI da revisão atual. Atualize o mesmo PR ao corrigir falhas. Pare se a mesma causa falhar duas vezes ou também afetar a base. Não contorne proteções. Só faça squash merge se autorizado, permitido, com checks e aprovações exigidos satisfeitos e a revisão ainda correspondente.

Após o merge, confira se os caminhos alterados disparam release no projeto. Respeite a automação existente, sem duplicar publicação. Para release manual, confirme autorização, versão e destino. Se falhar, informe estágio, artefatos já publicados e o estado observado antes de nova tentativa. Não republique às cegas.
