# Consistência de dados e migrações

## Descubra antes de modelar

Compare migrations recentes, definição do ORM, esquema versionado, seeds e consultas reais do módulo. Identifique a fonte que governa o esquema e o comando que gera artefatos. Verifique motor e versão. Não use credenciais de produção nem altere o banco para descobrir seu formato.

Registre o padrão observado para tabelas ou coleções, caixa e pluralização, IDs, vínculos, cardinalidade, escopo de tenant, nulabilidade, defaults, datas, precisão, estados, exclusão, auditoria, índices, constraints e sequência das migrations. Cite dois objetos análogos quando possível. Preserve nomes legados, inclusive quando divergirem da API. Use o mecanismo de mapeamento existente. Não edite migrations já aplicadas ou compartilhadas.

Exemplo: se o banco usa `Pedido.ClienteId`, a API usa `clienteId` e o domínio usa `Cliente`, siga o mapeamento atual. Não crie `cliente_id` como segunda representação do mesmo vínculo. Não duplique tabelas ou enumerações para contornar diferenças de nomenclatura.

## Padrão sugerido somente para banco relacional novo sem convenções

- Use o idioma do domínio e `snake_case` minúsculo para identificadores SQL. Prefira tabelas no plural, chave primária `id`, vínculo `<entidade>_id`. Escolha uma estratégia de IDs por contexto e mantenha tipos compatíveis nas referências. Evite palavras reservadas e identificadores que dependam de aspas.
- Se o gerador não nomear constraints, use nomes determinísticos como `pk_orders`, `fk_orders_customer_id`, `uq_orders_account_id_external_id`, `ck_orders_amount_nonnegative` e `idx_orders_customer_id_created_at`. Confira limites do motor e colisões por truncamento. Nomeie migrations pelo mecanismo da ferramenta e pela intenção, como `add_external_id_to_orders`.
- Expresse invariantes no banco quando suportado. Escolha conscientemente nulabilidade, unicidade, checks, regras de exclusão e defaults. Use valores monetários exatos com moeda e escala explícitas. Diferencie instante, data civil e horário local. Para instantes, preserve a semântica de fuso e normalize na fronteira. Só adicione auditoria e exclusão lógica se exigidas pelo domínio.
- Para documentos e eventos, preserve chaves de partição, formato de identificadores, versão do contrato, validação e política de retenção. Planeje leitura de versões antigas e comportamento em duplicatas. Adapte o desenho ao acesso predominante.

## Integridade, concorrência e custo

1. Escreva o invariante e o cenário que poderia violá-lo. Para referência externa única por conta, use unicidade em `(account_id, external_id)` quando aplicável. Impeça também vínculos entre contas por chaves compostas ou mecanismo equivalente. Confira a semântica de nulos do motor. Teste mesma conta, contas diferentes e corrida de duas gravações.
2. Defina fronteira transacional, comportamento de repetição, falha parcial e retentativa. Um teste de existência anterior à gravação não garante unicidade sob concorrência. Evite efeitos externos duplicados após retry. Parametrize consultas e limite privilégios.
3. Derive índices de filtros, ordenação, junções, seletividade e consultas observadas. Confira índices equivalentes e custo de escrita. Use plano estimado primeiro. PostgreSQL executa o comando com `EXPLAIN ANALYZE`. Use execução real somente em ambiente seguro e representativo. Meça antes e depois quando houver alegação de desempenho.

## Evolução segura

- Para mudanças incompatíveis, prefira expandir, migrar e só então retirar o formato anterior. Adicione o novo campo de forma compatível, faça backfill reiniciável em lotes, confira contagens e invariantes, mude os leitores, observe e retire o legado em entrega autorizada separada.
- Verifique tamanho, locks, tempo, compatibilidade com versão anterior do aplicativo, backups e estratégia de recuperação. Não assuma que DDL é transacional ou que desfazer uma migration recupera dados. Interrompa antes de perda, truncamento ou quebra de contrato sem autorização explícita.
- Em instância descartável compatível, teste criação do zero e atualização de uma versão anterior com dados sintéticos. Verifique dados pré-existentes, constraints, duplicatas, órfãos, rollback ou recuperação por nova migration e consistência com ORM e contratos. Registre o que não pôde ser ensaiado. Nunca trate teste com outro motor como prova de equivalência.
