# Arquitetura, nomenclatura e melhorias

## Contexto

Este MCP foi definido como um **selector de banco**:

- explora catálogo (schemas, tabelas, colunas, índices e chaves estrangeiras);
- executa apenas leitura (`SELECT`/`CTE`/`EXPLAIN`);
- não é um executor SQL genérico;
- não deve permitir escrita nem DDL.

## Por que a estrutura anterior existia

A divisão anterior em `explorer/service.py`, `query/service.py` e `explorer/queries.py` seguia um padrão comum de backend:

- separar exploração de catálogo de execução de queries;
- reduzir tamanho de arquivos;
- facilitar testes por blocos.

Esse padrão é válido em outros contextos, mas aqui trouxe nomes genéricos (`service`) e semântica fraca para o objetivo MCP.

## Problema semântico no contexto MCP

No contexto deste projeto:

- o domínio é único: **Database Explorer Selector**;
- `service` não comunica papel de tool MCP;
- `query` sugere subsistema genérico de consulta;
- duas camadas de orquestração fragmentavam um domínio único.

## Decisão arquitetural atual

A estrutura final foi consolidada no módulo `explorer`:

- `src/db_explorer_mcp/explorer/database_explorer.py`
- `src/db_explorer_mcp/explorer/catalog_queries.py`

### Papel de cada arquivo

- **`DatabaseExplorer`**: backend único de domínio usado pelas tools MCP.
- **`CatalogQueries`**: SQL estático de introspecção em `information_schema` e `pg_catalog`.
- **`server.py`**: apenas wiring das tools para métodos de `DatabaseExplorer`.

### Capacidades centralizadas em `DatabaseExplorer`

- exploração de catálogo: `list_schemas`, `list_tables`, `describe_table`, `list_indexes`, `list_foreign_keys`;
- execução selector com limites: `run_select`;
- análise de query: `explain_query`, `explain_query_intent`.

## Como essa separação faz sentido agora

A separação atual é por papel real, não por camada genérica:

- `DatabaseExplorer`: domínio MCP;
- `PostgresGateway`: infraestrutura de banco read-only;
- `SqlSafety`: política de segurança selector;
- `CatalogQueries`: consultas de catálogo reutilizáveis.

## Regras de naming para próximas contribuições

1. Evitar nomes genéricos (`service`, `manager`, `handler`) quando houver nome de domínio claro.
2. Nomear pelo papel real da capacidade:
   - `DatabaseExplorer`
   - `SqlSafety`
   - `PostgresGateway`
   - `CatalogQueries`
3. Se o nome não comunica propósito, renomear antes do arquivo crescer.
4. Diferenciar claramente domínio, infraestrutura, segurança e contratos de schema.

## Guia de evolução sem regressão semântica

Ao adicionar novas tools:

1. Confirmar se pertencem ao domínio selector.
2. Implementar o comportamento em `DatabaseExplorer`.
3. Se houver SQL de catálogo reutilizável, adicionar em `CatalogQueries`.
4. Manter `server.py` apenas como camada de binding de tool MCP.
5. Evitar recriar um módulo `query` separado, salvo novo domínio explícito.

## Resultado esperado

- código alinhado ao modelo mental de MCP tools;
- semântica forte para manutenção;
- menor risco de desvio para executor SQL genérico;
- onboarding mais rápido para novos mantenedores.

