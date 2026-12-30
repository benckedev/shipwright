# Como contribuir

1. Abra uma issue descrevendo o problema ou a ideia. Para mudanças de comportamento, inclua o pedido enviado, o resultado obtido e o esperado.
2. Crie uma branch, como `fix/atalho-ausente`, e faça uma mudança por PR.
3. Edite a fonte em `skills/shipwright/`. Os atalhos em `skills/shipwright-*` são gerados: não os edite à mão.
4. Rode os testes:

```sh
uv run --no-project python -B evals/test_install.py
uv run --no-project python -B evals/test_memory.py
uv run --no-project python -B evals/test_compare.py
uv run --no-project --script evals/test_report.py
```

Ao criar um comando, atualize `skills/shipwright/assets/commands.json` e a tabela de rotas do `SKILL.md` e rode `python tools/shortcuts.py`. O instalador recusa listas divergentes. Para avaliar o comportamento em sessões reais, veja [evals](evals/README.md).

Mantenha as instruções curtas e use [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/).

**Não envie dados reais.** Remova nomes, e-mails, caminhos pessoais, credenciais e dados de clientes de exemplos, logs e capturas de tela.
