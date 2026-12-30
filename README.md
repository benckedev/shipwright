<div align="center">

# Shipwright

**Do diagnóstico à entrega, com revisão independente e evidência em cada etapa.**

Uma skill em português para **Claude Code** e **Codex**, com 20 comandos e 11 agentes especializados.

[![Testes](https://github.com/benckedev/shipwright/actions/workflows/tests.yml/badge.svg)](https://github.com/benckedev/shipwright/actions/workflows/tests.yml)
[![Versão](https://img.shields.io/github/v/release/benckedev/shipwright?label=vers%C3%A3o)](https://github.com/benckedev/shipwright/releases)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue)](LICENSE)

[Instalação](#instalação) · [Primeiros passos](#primeiros-passos) · [Comandos](#comandos) · [Agentes](#agentes) · [Memória](#memória-local) · [Segurança](#segurança-e-privacidade)

</div>

> **English:** Shipwright is a development workflow skill for Claude Code and Codex. It covers discovery, planning, implementation, independent review, defensive security and delivery. Its instructions are written in Portuguese, and the agent is told to answer in your language.

## Por que usar

Agentes de código costumam partir direto para a implementação, ignorar as convenções do projeto e declarar que terminaram sem provar. O Shipwright dá a eles um processo:

- **Entende antes de editar.** Procura precedentes no seu código e segue os nomes, pastas e contratos que já existem.
- **Ajusta o rigor ao risco.** Um ajuste local recebe um teste focado. Pagamentos, autenticação e dados sensíveis recebem revisores separados e plano de recuperação.
- **Separa quem faz de quem revisa.** Papéis distintos para implementar, revisar e validar.
- **Mostra evidências.** Diferencia o que foi proposto, testado localmente e verificado na CI.
- **Para no limite combinado.** Por padrão, termina em um commit local. Push, PR, merge e deploy dependem da sua autorização.
- **Lembra das decisões.** Retoma o trabalho em outra conversa sem repetir perguntas já respondidas.

## Instalação

```sh
npx skills add benckedev/shipwright --skill "*" -g
```

Escolha os agentes na tela e **abra uma nova sessão**. O comando instala a skill principal e os 20 atalhos para todos os seus projetos. Sem o `-g`, instala só no projeto atual. Você precisa do [Node.js](https://nodejs.org).

```sh
npx skills update -g   # atualiza as skills instaladas globalmente
npx skills remove -g   # escolhe quais remover
```

A memória local e os relatórios em PDF também usam o [uv](https://docs.astral.sh/uv/getting-started/installation/) ou Python 3.10+. Sem eles, o restante funciona normalmente.

<details>
<summary><strong>Instalação completa, com os 11 agentes registrados</strong></summary>

Pelo `npx`, os papéis especializados funcionam como instruções que o agente principal repassa. O instalador abaixo registra cada um no Claude Code ou no Codex e, no Claude Code, restringe os revisores a ferramentas de leitura. Requer uv ou Python 3.11+.

```sh
git clone https://github.com/benckedev/shipwright.git
cd shipwright
uv run --no-project --script install.py --target claude
```

Troque `claude` por `codex` ou `both`. Sem uv, use `python3 install.py --target claude` ou, no Windows, `py -3 install.py --target claude`.

- **Prévia:** acrescente `--preview` para ver as mudanças sem gravar.
- **Atualizar:** rode `git pull` e repita a instalação.
- **Remover:** acrescente `--uninstall`. A memória local é mantida.
- **Sem terminal:** baixe o ZIP em [Releases](https://github.com/benckedev/shipwright/releases/latest), extraia e abra `Instalar.cmd` no Windows ou `Instalar.command` no macOS.

O instalador grava em `~/.claude` ou `~/.codex`, ou no perfil definido em `CLAUDE_CONFIG_DIR` ou `CODEX_HOME`. Ele não sobrescreve arquivos que você editou.

</details>

> [!NOTE]
> Use só um dos métodos em cada cliente. Para trocar, remova a instalação anterior primeiro.

## Primeiros passos

Abra o cliente na pasta do seu projeto e conheça o terreno, sem alterar arquivos:

```text
/shipwright-init Mapeie a estrutura, as convenções e os testes.
```

Depois, diga o que você quer. O Shipwright escolhe o caminho:

```text
/shipwright Corrija a duplicação de pedidos quando o cliente tenta pagar de novo.
```

Ou conduza etapa por etapa:

```text
/shipwright-plan Quero exportar os pedidos filtrados em CSV.
/shipwright-feature Implemente a primeira entrega do plano, só com commit local.
/shipwright-pr Redija o título e a descrição. Não publique.
```

> [!TIP]
> No Codex, troque a primeira `/` por `$`, como em `$shipwright-plan`.

## Comandos

| | Comando | O que faz |
|---|---|---|
| **Entender** | `init` | Mapeia estrutura, tecnologias e convenções |
| | `doctor` | Diagnostica ambiente e ferramentas, sem instalar |
| | `status` | Mostra progresso e pendências |
| | `resume` | Confere o estado atual e retoma uma tarefa |
| **Construir** | `plan` | Pesquisa e define requisitos e entregas, sem código |
| | `feature` | Desenvolve uma funcionalidade em partes pequenas |
| | `quick` | Faz uma alteração pontual |
| | `fix` | Encontra a causa, corrige e testa a regressão |
| **Melhorar** | `perf` | Mede antes e depois de otimizar |
| | `refactor` | Reorganiza preservando o comportamento |
| | `simplify` | Aponta complexidade desnecessária |
| **Verificar** | `review` | Revisa o diff por prioridade, sem editar |
| | `test` | Planeja e executa testes |
| | `validate` | Confere a versão contra os critérios de aceite |
| | `security` | Revisa controles e dependências, em leitura |
| | `pentest` | Planeja a avaliação defensiva em laboratório isolado |
| **Entregar** | `commit` | Confere o diff e registra um commit local |
| | `pr` | Prepara o PR e publica quando autorizado |
| | `release` | Propõe versão, notas e reversão |
| | `report` | Gera um relatório em PDF |

Use com hífen, como `/shipwright-fix`, ou com espaço, como `/shipwright fix`.

### Relatórios para quem não lê código

O `report` transforma uma entrega em um PDF para a gestão ou a operação, com passo a passo quando fizer sentido.

![Duas páginas de um relatório de exemplo, com dados simulados](docs/exemplo-relatorio.png)

## Agentes

| Agente | Responsabilidade |
|---|---|
| `researcher` | Precedentes no código, histórico e referências |
| `architect` | Requisitos, contratos e divisão das entregas |
| `designer` | Interação, estados e acessibilidade |
| `dev` | Implementação, testes e build |
| `qa` | Estratégia de testes e lacunas de cobertura |
| `reviewer` | Revisão do diff |
| `validator` | Validação dos critérios de aceite |
| `appsec` | Ameaças e controles da aplicação |
| `supply-chain` | Dependências, build e CI |
| `pentest` | Escopo defensivo e análise de evidências |
| `release` | Versão, notas e recuperação |

Na instalação completa do Claude Code, `qa`, `reviewer`, `appsec`, `supply-chain`, `pentest` e `release` recebem somente ferramentas de leitura.

## Memória local

O Shipwright guarda resumos curtos de decisões, convenções e progresso para continuar o trabalho em outra conversa. **Ela vem ativada** e fica no seu computador, em `~/.shipwright/`, sem sincronização externa.

| Para | Peça no chat |
|---|---|
| Não gravar nesta conversa | “Sem salvar” |
| Desligar no projeto | “Desative a memória neste projeto” |
| Apagar um item | “Esqueça a decisão X” |
| Apagar tudo do projeto | “Apague toda a memória deste projeto” |

O banco é SQLite sem criptografia própria. Um filtro recusa formatos comuns de credencial, CPF e e-mail, mas é parcial: não grave dados sigilosos. Detalhes no [guia de memória](skills/shipwright/references/memory.md).

## Segurança e privacidade

- O `install.py` usa só a biblioteca padrão do Python, não pede administrador e grava apenas no perfil do cliente escolhido.
- O gerador de PDF baixa o ReportLab pelo uv na primeira execução.
- O `pentest` é defensivo: não explora sistemas reais nem coleta credenciais.
- Skills orientam um agente que pode executar comandos. Leia o conteúdo antes de instalar e mantenha as permissões do cliente adequadas ao seu projeto.

Encontrou uma vulnerabilidade? Veja [SECURITY.md](SECURITY.md).

## Estrutura

```text
skills/shipwright/
├── SKILL.md        Rotas e regras principais
├── references/     Guias carregados conforme a tarefa
├── agents/         Definição dos 11 agentes
├── scripts/        Memória local e gerador de PDF
└── assets/         Lista de comandos e exemplo de relatório
skills/shipwright-*/ Atalhos, como shipwright-fix
evals/              Testes e cenários de avaliação
install.py          Instalador para Claude Code e Codex
```

## Contribuir

Sugestões e correções são bem-vindas. Comece pelo [guia de contribuição](CONTRIBUTING.md) e veja o [histórico de versões](CHANGELOG.md).

## Licença

[MIT](LICENSE). Use, adapte e compartilhe. Este é um projeto independente, sem vínculo com a Anthropic ou a OpenAI.
