# Mensagens de commit

Use [Conventional Commits 1.0.0](https://www.conventionalcommits.org/pt-br/v1.0.0/) como padrão. Confira as regras de contribuição, commitlint, hooks e configuração de release. Respeite exigências do repositório, inclusive outro formato obrigatório. Consulte commits recentes sem merges para identificar idioma e escopos. Na ausência de indicação, escreva em inglês.

## Título

Use `tipo(escopo): descrição`. Omita os parênteses quando não houver escopo útil. Para uma quebra de compatibilidade, coloque `!` imediatamente antes de `:`.

- Identifique o efeito principal do diff preparado. Uma correção com teste de regressão continua sendo `fix`. O PRD de uma feature é `docs`. Separe mudanças independentes dentro da autorização recebida.
- Use tipo em minúsculas e um escopo estável do domínio ou módulo, como `orders` ou `cli`. Evite nomes de agentes, números de slice e escopos genéricos.
- Comece a descrição com verbo no imperativo, indique o comportamento afetado e dispense o ponto final. Prefira até 72 caracteres no título inteiro. Esse limite e o idioma são escolhas do Shipwright.

| Tipo | Quando usar | Exemplo |
|---|---|---|
| `feat` | Nova capacidade | `feat(orders): export filtered orders as CSV` |
| `fix` | Correção de defeito | `fix(cart): count repeated items in the total` |
| `perf` | Otimização medida | `perf(search): reuse the index across queries` |
| `refactor` | Reorganização sem mudar comportamento | `refactor(billing): extract tax calculation` |
| `docs` | Documentação e planejamento | `docs(orders): define CSV export acceptance criteria` |
| `test` | Mudanças apenas nos testes | `test(auth): cover expired sessions` |
| `style` | Formatação do código | `style(cli): normalize indentation` |
| `build` | Build ou dependências | `build: update the compiler to version 5.8` |
| `ci` | Integração contínua | `ci: run integration tests on pull requests` |
| `chore` | Manutenção fora das categorias anteriores | `chore: remove obsolete editor settings` |
| `revert` | Reversão de mudança anterior | `revert(orders): restore the previous CSV format` |

## Corpo e rodapés

Um título basta para mudanças simples. Quando útil, explique a causa, a escolha feita ou uma consequência relevante no corpo. Separe título, corpo e bloco de rodapés por linhas em branco. Use referências reais, como `Refs: #42`, somente quando houver vínculo confirmado. Em uma reversão, identifique o commit revertido.

Para incompatibilidades autorizadas, o Shipwright prefere combinar `!` e o rodapé `BREAKING CHANGE:` em maiúsculas, indicando como migrar. A especificação aceita qualquer um dos dois sinais. A marcação não autoriza a quebra.

```text
feat(api)!: replace page numbers with cursors

Offset pagination could skip orders inserted between requests.

BREAKING CHANGE: replace the page parameter with the returned next_cursor.
```

## Conferência

Compare a mensagem com o conteúdo do índice. Execute o validador de mensagens do projeto quando disponível e respeite os hooks. Se houver rejeição, corrija a causa e confira o índice antes de tentar de novo. Não desative verificações nem instale ferramentas no projeto só para validar o formato.

Confira o resultado em `git log -1 --format=%B`. Se houver squash autorizado, redija uma mensagem para o efeito conjunto da entrega e preserve os avisos de incompatibilidade. Quando a plataforma usar o título do PR como título do squash, aplique o mesmo padrão ao PR.
