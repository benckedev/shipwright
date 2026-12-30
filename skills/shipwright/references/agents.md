# Delegação por risco

Delegue os papéis pertinentes quando permitido. Use o nome registrado ou passe as instruções do arquivo do agente a um agente genérico. Se o usuário dispensar agentes ou não houver delegação, execute passagens separadas e informe a falta de independência. Preserve os limites de ferramentas, leitura e escopo em todos os modos.

| Agente | Responsabilidade |
|---|---|
| [shipwright_researcher](../agents/shipwright_researcher.toml) | Rastrear precedentes, histórico e referências públicas. |
| [shipwright_architect](../agents/shipwright_architect.toml) | Planejar feature, contratos, dados e decisões estruturais. |
| [shipwright_designer](../agents/shipwright_designer.toml) | Comparar referências visuais e propor interação coerente com o produto. |
| [shipwright_qa](../agents/shipwright_qa.toml) | Derivar cenários e lacunas antes da implementação, especialmente em Advanced e Critical. |
| [shipwright_dev](../agents/shipwright_dev.toml) | Implementar, simplificar, testar, executar build e commitar após liberação. |
| [shipwright_reviewer](../agents/shipwright_reviewer.toml) | Cobrir as lentes pertinentes do diff, em revisão consolidada ou especializada conforme o risco. |
| [shipwright_appsec](../agents/shipwright_appsec.toml) | Conferir requisitos de segurança, autorização, privacidade e isolamento. |
| [shipwright_supply_chain](../agents/shipwright_supply_chain.toml) | Revisar dependências, integridade do build e privilégios da CI. |
| [shipwright_pentest](../agents/shipwright_pentest.toml) | Planejar a avaliação defensiva e analisar as evidências do laboratório. |
| [shipwright_validator](../agents/shipwright_validator.toml) | Exercitar a versão entregue e registrar o observado por critério. |
| [shipwright_release](../agents/shipwright_release.toml) | Preparar proposta de versão, notas e recuperação, em leitura. |

Forneça objetivo, módulo, revisão, critérios, permissões, lente e caminhos resolvíveis dos guias necessários. Filhos não redelegam. Um escritor por vez. Libere vagas ao terminar. Paralelize apenas análises independentes dentro do limite disponível. Garanta que revisores e validador enxerguem o mesmo diff, inclusive arquivos novos ainda sem commit.

Em Quick, faça a verificação focada diretamente. A partir de Standard, siga a [revisão por risco](delivery.md). Passe apenas a síntese do módulo, decisões verificadas e referências úteis. Cada revisor recebe os critérios e o alvo sem o veredito dos pares. Evite repetir o inventário, a consulta de memória ou comandos idênticos. Peça como retorno evidência, impacto e pendências, sem logs completos. O coordenador é o único escritor da memória.

