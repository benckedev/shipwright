# Performance baseada em evidência

Use em `perf` ou para sustentar uma alegação de ganho. Em diagnóstico apenas, entregue o gargalo observado ou hipóteses verificáveis e o plano de medição. Respeite pedidos de leitura. Em revisão de diff, diferencie risco estimado de regressão medida.

## Escolha a medida antes de editar

Defina operação, população, unidade, direção desejada, melhora mínima útil e limites aceitáveis para outros custos. Use requisitos e orçamentos do projeto. Sem limite acordado, explicite a premissa e relate apenas o que os dados sustentam. Não invente um SLA.

| Superfície | Métrica possível | Conferir em paralelo |
|---|---|---|
| API ou serviço | Latência p95 sob carga fixa com amostra suficiente | Erros, vazão, CPU, filas e resposta equivalente |
| Banco | Tempo e consultas por operação | Volume, plano, índices, conexões, bloqueios e escrita pelo [guia de dados](data.md) |
| Interface | Tempo até conteúdo útil ou resposta à interação | Esperas em série, bytes transferidos, fluidez e acessibilidade no mesmo dispositivo e rede |
| CLI, lote ou worker | Tempo total ou itens por segundo | Arranque, pico de memória, erros, ordem e igualdade da saída |

## Comparação reproduzível

1. Reproduza a carga com dados sintéticos representativos em ambiente seguro. Registre versões, comandos, infraestrutura, tamanho e distribuição dos dados, concorrência, duração, aquecimento, repetições e estado do cache. Use ferramentas já disponíveis. Evite carga em serviços reais.
2. Meça a base antes de editar. Localize o gargalo por perfil, traço, contagem ou plano. Se a hipótese não explicar a medição, revise-a antes de otimizar. Preserve alterações locais ao comparar revisões.
3. Altere uma causa por vez. Verifique equivalência das saídas, erros e efeitos persistidos. Repita a mesma carga na candidata, alternando base e candidata quando viável. Separe execuções frias e aquecidas. Registre amostras e dispersão além da medida principal. Não estime percentis de cauda com poucas observações.
4. Compare valores absolutos na mesma unidade. Informe variação percentual somente com base diferente de zero, indicando se maior ou menor é melhor. Diferencie a mudança da métrica do benefício para o usuário.

## Decisão

| Resultado | Conduta |
|---|---|
| Diferença reproduzível, meta satisfeita, comportamento preservado e custos dentro dos limites | Relate o ganho no cenário medido e siga os demais critérios de entrega. |
| Resultado dentro do ruído, amostra insuficiente ou ambientes incompatíveis | Marque a avaliação inconclusiva e o aceite dependente como BLOCKED. Identifique a menor medição que falta. |
| Meta descumprida de forma demonstrável, regressão funcional ou custo acima do limite | Marque FAIL e rejeite a otimização. Menor latência com erros acima do limite é regressão. |

Só avance para commit de otimização ou PR se demonstrar o ganho e respeitar todos os limites. Preserve trabalho do usuário. Resuma hipótese, revisões, carga, medida da base e da candidata, variação, custos, decisão e referência reproduzível. Se a memória permitir gravação nessa tarefa, registre apenas o resumo pertinente conforme o [guia de memória](memory.md).
