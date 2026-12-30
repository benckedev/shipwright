# Perfil e regras de desenvolvimento

## Descoberta proporcional

Em `init`, faça um inventário técnico. Em uma mudança pontual, pesquise apenas no módulo alvo, no seu contrato e nos consumidores afetados. Em monorepos, diferencie regras da raiz e regras do pacote. Não leia segredos nem despeje arquivos de ambiente.

1. Localize as instruções aplicáveis ao cliente e ao módulo, incluindo `AGENTS.md`, `CLAUDE.md`, `.claude/rules/`, `CONTRIBUTING`, `docs/CONVENTIONS.md`, ADRs e documentação de produto e design. Confira scripts, CI, manifests, lockfiles, wrappers, linters, formatadores, geradores e regras de importação.
2. Siga uma funcionalidade semelhante do ponto de entrada ao teste e à persistência. Compare com um segundo precedente recente se houver divergência. Identifique quem chama, quem detém o dado e quem consome o contrato. Cite caminhos e símbolos. Diferencie regra escrita, padrão observado, exceção e proposta.
3. Produza um perfil enxuto por módulo. Inclua stack e versões, organização, fronteiras, pontos de extensão, vocabulário, dados, design, dependências e comandos de verificação com diretório de execução. Para cada regra relevante anote a evidência. Em `doctor`, mostre exigido, observado, impacto e menor correção recomendada. Não execute scripts desconhecidos para descobrir o que fazem.
4. Escolha as regras que afetam o diff. Em caso de conflito, siga as instruções aplicáveis e ferramentas obrigatórias. Use o precedente local mais próximo para lacunas. Registre divergências sem iniciar limpeza paralela. Escale apenas decisões com efeito material no contrato ou escopo.

## Consistência no código

| Decisão | O que identificar antes de criar |
|---|---|
| Vocabulário | Nome do conceito no produto, tipos, API e armazenamento. Preserve distinções de domínio e idioma local. |
| Nomes | Caixa, singular e plural, siglas, nomes de arquivos, sufixos, verbos de ações, predicados e nomes dos testes. Prefira termos precisos a `manager`, `helper` ou `data` sem contexto. |
| Diretórios | Organização por domínio, camadas ou convenção de framework. Localize rotas, testes, migrations, configuração e arquivos gerados. Crie cada arquivo perto do precedente equivalente. |
| Fronteiras | Direção de dependências, interfaces públicas, imports permitidos, validação, erros, transações, logs e telemetria. Reaproveite mecanismos existentes. |
| Contratos | Formato de IDs, datas, dinheiro, enumerações, paginação, campos opcionais, serialização e comportamento em erro. Confira leitores antigos antes de mudar escritores. |

**Projeto existente.** Não mova pastas, renomeie símbolos ou tabelas, reformate em massa nem introduza outra arquitetura para padronizar. Quando o módulo usa `Pedidos/Servicos` e testes em árvore espelhada, a nova operação segue esses lugares. Corrija o gerador em vez de editar saída gerada. Para refatoração estrutural explicitamente pedida, delimite o alvo, proteja contratos e migre por etapas.

**Projeto novo.** Comece pelas convenções oficiais do framework. Na ausência delas, agrupe por capacidade de negócio conforme surgirem responsabilidades. Exemplo para um serviço pequeno: `src/orders/` com o fluxo de pedidos e `tests/orders/` com seus testes se a ferramenta usar testes separados. Abra subpastas de transporte, domínio ou persistência quando a separação reduzir dependências reais. Evite diretórios vazios e camadas sem consumidor. Alinhe nomes entre domínio, banco e API por mapeamentos explícitos. Se documentação for parte do pedido, registre as decisões no guia de contribuição já usado pelo projeto.

## Especializações disponíveis

Consulte o catálogo da sessão. Leia apenas as skills disponíveis que mudam uma decisão concreta, usando os caminhos e instruções do ambiente. Informe o primeiro uso. Compartilhe a conclusão com quem precisa dela. Não instale skills, não ative integrações nem inicie fluxos extras por conta do roteamento.

| Necessidade | Opções, se instaladas |
|---|---|
| Roteamento, renderização e cache Next.js | `nextjs-developer` |
| Componentes, estado ou desempenho React | `react-expert`, `vercel-react-best-practices` |
| Contratos de tipo avançados | `typescript-pro` |
| Consultas, índices e recursos de PostgreSQL | `postgres-pro` |
| Proteção de dados ou autenticação | `secure-code-guardian` |
| Estratégia e lacunas de teste | `test-master` |
| Hierarquia, design e pesquisa visual | `impeccable`, `ui-design`, `ui-radar` |
| Crítica visual ou movimento | `anti-ui-slop`, `emil-design-eng` |

Evite sobrepor playbooks para o mesmo problema. As especializações não ampliam o pedido. Quando uma opção faltar, use o guia correspondente do Shipwright e as ferramentas do projeto. Não exija uma stack que o projeto não usa.
