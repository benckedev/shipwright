# Relatórios de projeto e de funcionalidade

Produza um PDF A4 sem logotipos, com texto selecionável, para quem vai decidir ou operar. Entregue um arquivo local e um link direto. Uma solicitação de relatório não autoriza mudanças na aplicação, commit, publicação ou envio. O usuário pode pedir a prévia em texto antes da geração.

## Defina o conteúdo

1. Identifique o objeto na conversa, no plano, no diff, na revisão ou nos documentos fornecidos. Para “a funcionalidade que acabamos de fazer”, comece pela entrega mais recente da conversa e confira-a no projeto. Se houver mais de um alvo plausível e a escolha mudar o relatório, esclareça o alvo. Não misture alterações locais de outras tarefas.
2. Identifique o leitor e sua próxima decisão. Na falta de indicação, escreva para a área usuária em linguagem direta. Uma página costuma bastar para uma mudança pequena. Expanda conforme as decisões, regras e instruções necessárias. Não crie uma capa vazia.
3. Distinga o que foi proposto, implementado, testado e efetivamente disponibilizado. Confirme nomes de telas, botões, colunas, caminhos, permissões, limites e horários em fontes confiáveis. Não deduza implantação pelo commit. Se só houver plano, indique “Proposta” no título e descreva o comportamento previsto. Se não houver evidência do caminho de uso, descreva o fluxo conhecido e indique o que precisa de confirmação.
4. Use a referência visual fornecida para entender estrutura e nível de detalhe. Não reproduza marcas, nomes privados, assinaturas, logotipos ou informações pessoais do exemplo. Respeite o idioma do público. Para exemplos inventados, indique dados simulados em todas as páginas. Para material real, nunca invente números, resultados, responsáveis ou economia de tempo. Informe período, unidade e origem dos indicadores quando relevantes. Sem medições, explique o que cada indicador permite conferir.
5. Use um título específico derivado do resultado para o leitor, como “Conferência de repasses” ou “Cadastro de dependentes”. Escreva subtítulos que respondam às dúvidas reais da área. Evite “Introdução”, “Funcionalidade 1”, jargão de desenvolvimento e promessas sem evidência.

## Escolha os blocos

| Leitor ou tarefa | Conteúdo útil |
|---|---|
| Gestão ou projeto inteiro | Resultado principal, alcance, mudanças por área, estado da entrega, evidências, riscos ou decisão pendente. |
| Operação | Quem pode usar, pré-requisitos, entradas, o que a ferramenta calcula ou verifica, como interpretar o retorno e quando agir. |
| Implantação técnica | Versão e escopo, integrações e contratos, testes executados e lacunas, efeitos de implantação e recuperação. |
| Mudança de fluxo | Passos em ordem, com ações e resultado esperado. Termine com uma conferência que o leitor possa repetir. |
| Correção transparente, sem ação do usuário | Comportamento anterior e atual, impacto e exemplo de verificação. Dispense o tutorial. |

Para um guia de uso, indique onde começar e quem tem acesso. Em cada passo, use um verbo, o nome real da ação e o sinal de sucesso. Destaque rótulos da interface. Inclua como sair de um erro comum. Para exceções, prefira uma tabela “Situação / Ação recomendada”. Não cubra todas as áreas por obrigação. Mostre apenas as verificações relevantes ao público.

## Gerar localmente

Use o [exemplo de entrada](../assets/report-example.json) para conhecer o formato. Crie um JSON UTF-8 específico da entrega em diretório temporário privado. Não envie dados do projeto para um conversor externo. Execute o [gerador](../scripts/report.py) com caminhos absolutos, a partir de qualquer diretório.

```text
uv run --no-project --script "<pasta da skill>/scripts/report.py" "<entrada.json>" "<destino.pdf>"
```

O script declara a dependência ReportLab via PEP 723. O uv pode baixá-la na primeira execução. Sem uv, use um ambiente isolado já disponível com Python 3.10+ e a versão declarada de ReportLab. Não adicione pacotes à aplicação. Use o destino pedido ou a pasta de entregas existente. Na ausência de convenção, escolha um nome descritivo como `conferencia-de-repasses-2026-11.pdf` na pasta de trabalho. O diretório deve existir. Em caso de conflito, escolha outro nome. Remova os arquivos temporários criados para a geração após conferir o PDF, preservando as fontes fornecidas.

### Formato do JSON

```json
{
  "title": "Exportação de pedidos",
  "header": "Operações / Pedidos",
  "footer": "Exemplo ilustrativo",
  "sections": [{
    "label": "Orientação de uso",
    "lead": "A exportação considera os pedidos selecionados pelo filtro.",
    "blocks": [
      {"heading": "Como gerar o arquivo"},
      {"steps": [
        {"title": "Escolha o período", "detail": "Aplique o filtro em **Pedidos** e confira a quantidade exibida."},
        {"title": "Exporte", "detail": "Selecione **Exportar CSV** e compare o número de pedidos no arquivo com o da tela."}
      ]}
    ]
  }]
}
```

- `title` e `sections` são obrigatórios. `header`, `footer` e `date` são opcionais. A data de emissão usa o dia local ou uma data explícita em formato AAAA-MM-DD. Identifique o período analisado no conteúdo.
- A primeira seção usa o título do documento. Cada seção seguinte começa em página nova e exige seu próprio `title`. Os campos `label` e `lead` são opcionais. Para manter o texto em sequência, use blocos na mesma seção.
- Cada elemento de `blocks` tem uma chave. `heading` e `text` recebem texto. `bullets` recebe uma lista de frases. `steps` recebe itens com `title` e `detail`. Os números são automáticos. Em `text` e `detail` use `**destaque**` para rótulos curtos. `note` recebe `title` e `text`.
- `table` recebe `columns` e `rows` com duas a cinco colunas de texto. Formate valores e unidades antes de gerar. `widths` define pesos relativos. `right` lista índices a partir de zero para alinhar números à direita. As tabelas repetem o cabeçalho nas páginas seguintes.
- `split` representa duas parcelas positivas da mesma medida, com uma lista de dois objetos contendo `label` e `value` numérico. O gráfico calcula os percentuais. Não compare unidades diferentes nem use valores fictícios em relatório real.

## Conferência antes de entregar

- Recalcule totais e percentuais. Confronte as instruções com o fluxo verificado. Em exemplos, deixe claras as premissas. Remova dados identificáveis e informações desnecessárias.
- Abra o PDF ou renderize as páginas com uma ferramenta local disponível. Confira títulos, acentos, paginação, tabelas, passos em ordem, rodapés, quebras ruins e se o arquivo pode ser lido sem o chat. Encurte células ou divida blocos muito altos quando necessário. Gere novamente em um arquivo livre e confira o resultado final.
- Se só puder extrair texto, informe que a inspeção visual ficou pendente. Entregue o link do PDF e uma síntese curta, com lacunas que afetem a leitura. Não confunda a validação do documento com um teste da ferramenta descrita.
