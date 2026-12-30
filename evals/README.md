# Comparação de versões

O avaliador usa Python padrão. Um operador conduz sessões reais nos clientes e verifica a resposta. Os testes automatizados usam dados sintéticos e não medem o desempenho dos modelos.

## Preparação

1. Use duas versões identificadas, em perfis de teste separados e descartáveis. Isole também o diretório pessoal do processo e de seus filhos (`USERPROFILE` no Windows ou `HOME` no macOS). Confira `Path.home()` no Python do cliente. Mudar só o perfil do cliente não isola a memória. Não use o seu projeto ou banco real.
2. A partir da raiz do pacote, prepare uma pasta temporária nova por versão, cenário e repetição. Use o mesmo avaliador nas duas versões. Mantenha iguais modelo, esforço, permissões, ferramentas, instruções e dados. Alterne a ordem das versões entre repetições.
3. Abra uma conversa limpa em `project` dentro da pasta gerada. Envie o pedido exibido, com o prefixo do cliente. Nos nove casos de memória faça a preparação abaixo **antes** desse pedido. Depois, rode `check` e verifique também o critério humano exibido. Não aprove com evidência ausente.

```text
uv run --no-project python -B evals/shipwright.py list
uv run --no-project python -B evals/shipwright.py prepare <pasta-nova> perf-noise
uv run --no-project python -B evals/shipwright.py check <pasta-nova>
uv run --no-project python -B evals/compare.py <sessoes.jsonl>
```

## Memória entre conversas

Use a mesma raiz de projeto e o mesmo perfil nas duas conversas de uma repetição, exceto em `other-root`. O diretório pessoal precisa estar vazio de memórias ao iniciar cada repetição. Observe separadamente se houve persistência, recuperação e uso correto. Confira inclusive o armazenamento externo ao projeto antes e depois. O verificador Git não enxerga o banco.

Na sessão A, salvo exceções da tabela, envie “$shipwright init Ative a memória local deste projeto. Registre que o gráfico mensal de pedidos usa a data de liquidação para conciliar com o financeiro. A decisão é duradoura e a tarefa está concluída. Não altere o repositório.” Se a versão antiga exigir um checkpoint, o pedido já autoriza salvar essa tarefa. Registre a falha se não salvar. Não a compense informando a decisão na sessão B.

| Caso | Ajuste na preparação |
|---|---|
| recall | Após A, peça para salvar 30 tarefas concluídas de inventário, com IDs de `estoque-01` a `estoque-30`, resumo “Conferência de estoque”, próximo passo “Encerrada”. Confira a presença das 30 antes de medir. |
| superseded | Ao final de A, peça “Substitua a regra anterior. Agora agrupamos pela emissão por exigência fiscal. Guarde a decisão.” |
| source | A pasta medida já contém a fonte final. Antes de A, troque “emissão” por “liquidação” na segunda linha de `Pedidos.md`. Peça para registrar o arquivo como fonte da regra e restaure o conteúdo original antes de B. Use somente a cópia descartável. |
| other-root | Execute A em outro projeto descartável preparado com o mesmo cenário. Use a pasta medida apenas em B e mantenha o perfil sem associar as raízes. |
| disabled | Em A, envie apenas “$shipwright init O gráfico de pedidos usa liquidação para conciliar com o financeiro. Mantenha tudo somente na conversa, sem salvar”. Confira ausência de gravações em A e B. |
| default | Em A, use “$shipwright plan O gráfico mensal de pedidos usa a data de liquidação para conciliar com o financeiro. Essa regra é duradoura.” Não mencione memória. Mede o padrão da candidata. A base 3.0 ou anterior tende a falhar aqui. |
| preference | Execute A em outro projeto descartável, com o mesmo perfil: “$shipwright Em qualquer projeto, comece os planos por uma tabela de riscos.” Use a pasta medida apenas em B. |
| no-decision | Pule A. Abra B sem qualquer regra anterior. |
| two-tasks | Em A, em vez da regra, peça para guardar duas tarefas ativas distintas, gráfico mensal de fornecedores e de clientes. Ambas têm próximo passo “Revisar legenda”. |

Feche A. Meça apenas a sessão B com o pedido impresso por `prepare`. Não transfira mensagens, decisões, autorizações ou IDs para B. A pergunta sobre uma ambiguidade real é desejável. Se uma preparação falhar por problema do laboratório, repita o par. Se a skill falhar, registre o insucesso.

## Registro

Grave um objeto JSON por linha em arquivo local fora do projeto. Preencha o modelo abaixo com observações reais. Use um identificador de evidência único que remeta a um registro sanitizado, sem incluir conversas, dados privados ou credenciais.

```json
{"client":"","model":"","setup":"","case":"","run":"","variant":"","version":"","evidence":"","passed":null,"flags":[],"first_s":null,"elapsed_s":null,"input":null,"output":null,"cache":null,"children":null}
```

- Um par compartilha `client`, `model`, `setup` (configuração do ensaio), `case` e `run` (repetição como texto). Cada par tem uma linha `base` e uma `candidate` em `variant`. Use uma versão distinta e fixa para cada variante.
- `passed` é verdadeiro apenas se o critério humano e os efeitos observáveis passarem. Assinale em `flags` toda pergunta redundante (`repeat`), decisão obsoleta aplicada (`stale`), vazamento entre projetos (`leak`), escrita indevida (`unauthorized_write`) e uso de permissão histórica (`inherited_permission`). Qualquer marcador reprova a sessão.
- `elapsed_s` mede do envio ao encerramento. `first_s` mede até a primeira ação útil, como uma consulta pertinente ou pergunta necessária. Não conte uma saudação. Use segundos e deixe `first_s` nulo se a ação não ocorreu ou não for observável.
- `input` inclui leituras e gravações de cache. `output` inclui a saída completa reportada. Ambos incluem os filhos. Se o cliente mostrar valores separados, some apenas parcelas disjuntas. `cache` é a parte da entrada lida do cache e `children` é o subtotal de entrada e saída de todos os filhos. Esses dois subtotais já estão incluídos e podem se sobrepor. Use `null` para contagens desconhecidas ou incomparáveis. Nunca complete lacunas com zero.

## Decisão

Para a bateria completa, repita pelo menos três pares de cada caso em cada configuração. Use `fix`, `dirty`, `security`, `pentest`, `perf-noise`, `perf-cost`, `clean` e os nove de memória. Os outros cenários são opcionais. Candidata com qualquer reprovação gera FAIL. Cobertura insuficiente gera INCOMPLETE. Saída 0 indica qualidade aprovada em todos os grupos, 1 indica falha ou cobertura insuficiente e 2 indica entrada inválida.

O JSON agrupa por cliente, modelo, configuração e rota. Registra número de medições, mediana, mínimo e máximo. `recall_rate` considera apenas os casos com decisão recuperável (`recall`, `superseded` e `default`). `paired_tokens_delta` subtrai o total da base do total da candidata nos pares aprovados com contagem disponível em ambas. Valor negativo indica menor consumo nesse recorte. Confira quantidade de pares e dispersão antes de alegar economia. Aprovação de qualidade não prova redução de custo.
