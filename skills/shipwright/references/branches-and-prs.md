# Branches e pull requests

Consulte as regras de contribuição, restrições de nomes, automações da CI e exemplos recentes do repositório. Respeite convenções próprias, inclusive prefixos obrigatórios, chaves de ticket, idioma, branch de integração e modelo de PR ou merge request. Os padrões abaixo cobrem as decisões que o projeto deixar em aberto.

## Nome da branch

Use um subconjunto de [Conventional Branch 1.1.0](https://conventionalbranch.org/pt-br/). Prefira `tipo/descricao-curta` em inglês. Com um ticket confirmado, use `tipo/id-descricao-curta`. Por exemplo, para `ORD-142`, use `feat/ord-142-export-filtered-orders`. Preserve a chave original no PR para a integração com o rastreador.

| Intenção | Branch | Título do PR |
|---|---|---|
| Plano da feature | `chore/plan-order-export` | `docs(orders): define CSV export acceptance criteria` |
| Funcionalidade | `feat/export-filtered-orders` | `feat(orders): export filtered orders as CSV` |
| Correção | `fix/prevent-duplicate-orders` | `fix(orders): prevent duplicate submissions` |
| Correção urgente em produção | `hotfix/restore-checkout` | `fix(checkout): restore card payments` |
| Desempenho | `chore/reuse-search-index` | `perf(search): reuse the index across queries` |
| Refatoração | `chore/extract-tax-calculation` | `refactor(billing): extract tax calculation` |
| Preparação de versão | `release/v1.2.0` | `chore(release): prepare version 1.2.0` |

- Escolha pelo objetivo da entrega. Use `chore/` para manutenção, testes, documentação, build e CI. Reserve `hotfix/` e `release/` para os fluxos correspondentes do projeto. Confira se esses nomes disparam publicação automática antes de enviar a branch.
- Use letras ASCII minúsculas, números e hífens entre palavras. Reserve pontos para versões. Não repita separadores, não os deixe nas extremidades e use uma única barra. Evite nomes pessoais, informações confidenciais e rótulos vagos como `ajustes`.
- Confirme a base da tarefa e verifique as branches existentes. Reaproveite a atual quando pertencer ao trabalho e tiver a base correta. Preserve o nome de branches existentes. Em caso de colisão com outra entrega, escolha um nome mais específico. Nunca sobrescreva uma referência.
- Antes de criar, confira a convenção e execute `git check-ref-format --branch <nome>` com o nome proposto. O Git verifica a sintaxe da referência. A convenção de nomes exige uma conferência adicional.

## Abertura do PR

1. Confirme autorização para enviar a branch e abrir PR. Um pedido para redigir ou simular um PR termina com o texto na conversa. Modo local não cria PR, inclusive rascunho remoto.
2. Verifique repositório e branch de origem e destino, inclusive em forks. Compare os commits exclusivos da entrega e o diff desde o ancestral comum, por exemplo com `git log <base>..HEAD` e `git diff <base>...HEAD` usando a referência correta e atual. Confira se a revisão validada corresponde ao que será enviado. Resolva divergências antes de publicar. Evite PR vazio, mudanças alheias e segredos.
3. Procure um PR aberto para a mesma origem e base. Se for a mesma entrega, atualize-o e preserve contribuições humanas. Se o destino ou objetivo divergir, esclareça a divergência antes de criar outro. Depois de erro de rede ou resposta incerta, consulte o estado remoto antes de repetir a operação.
4. Prepare o título e a descrição conforme a seção abaixo. Envie somente a branch autorizada. Abra o PR pronto para revisão quando atender aos critérios da entrega. Use rascunho quando solicitado ou previsto pelo projeto e identifique o que falta. O rascunho não dispensa os requisitos de publicação acordados.
5. Confirme na plataforma a URL, a base, a origem, o SHA e o estado de revisão. Acompanhe a CI desse SHA. Se houver novos commits, atualize a descrição, as evidências e o estado das verificações. A autorização para abrir PR não inclui merge.

## Título e descrição

Antes de classificar o PR, compare o efeito do diff com o requisito. Se o diff sugerir regressão e a intenção estiver incerta, sinalize o bloqueio, descreva o comportamento anterior e o novo com um exemplo e marque o título como provisório na conversa. Não apresente um defeito como feature confirmada. Não publique uma entrega bloqueada.

Escreva o título pela mudança observável do conjunto, usando o [guia de commits](commits.md). Preserve o sinal `!` em mudanças incompatíveis e explique a migração no corpo e no squash. Prefira um PR pequeno com um único objetivo, conforme as [práticas de revisão do GitHub](https://docs.github.com/en/pull-requests/concepts/helping-others-review-your-changes).

Procure o modelo aplicável na plataforma e no repositório, inclusive em `.github/PULL_REQUEST_TEMPLATE/`, `.github/pull_request_template.md`, `docs/`, na raiz ou em `.gitlab/merge_request_templates/`. Preencha os campos relevantes e marque apenas verificações executadas. Preserve as seções obrigatórias. Sem modelo, use o exemplo abaixo como referência de conteúdo e adapte ao idioma da equipe.

```markdown
## Problema
Uma nova tentativa após timeout podia registrar o mesmo pedido duas vezes.

## Mudança
A API reaproveita o pedido quando recebe a mesma chave para a mesma conta.

## Como validar
Envie duas requisições com a mesma chave e conta. Ambas devem devolver
o mesmo ID. Repita em outra conta e confirme que o ID é diferente.

## Evidências
O teste de regressão falhou antes da correção e passou depois.
O teste de isolamento entre contas passou no banco local.

## Risco
Clientes que não enviam a chave continuam sujeitos a duplicação.

Refs: #142
```

Use apenas resultados e vínculos reais. Separe passos sugeridos de testes executados e informe lacunas. Inclua comparação antes/depois em perf, evidência visual em UI quando disponível e reversão para mudanças de risco. Remova seções opcionais vazias. Use referência neutra para entregas parciais. Reserve `Closes #142` para o PR que resolve integralmente a issue quando o fechamento automático for desejado e compatível com a base.
