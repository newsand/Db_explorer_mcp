from __future__ import annotations


class CatalogQueries:
    """Centralized readonly SQL templates for Postgres catalog introspection.

    Keeping catalog queries isolated here makes `DatabaseExplorer` focused on
    tool behavior and response shaping while this module owns catalog SQL text.
    """

    list_schemas = """
        SELECT nspname
        FROM pg_namespace
        WHERE nspname NOT LIKE 'pg_%'
          AND nspname <> 'information_schema'
        ORDER BY nspname
    """.strip()

    list_tables = """
        SELECT
            table_schema AS schema,
            table_name AS name,
            table_type AS kind
        FROM information_schema.tables
        WHERE table_schema = %(schema)s
        ORDER BY table_name
    """.strip()

    list_tables_with_views = """
        SELECT
            n.nspname AS schema,
            c.relname AS name,
            CASE c.relkind
                WHEN 'r' THEN 'table'
                WHEN 'v' THEN 'view'
                WHEN 'm' THEN 'materialized_view'
                ELSE c.relkind::text
            END AS kind
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = %(schema)s
          AND c.relkind IN ('r', 'v', 'm')
        ORDER BY c.relname
    """.strip()

    describe_columns = """
        SELECT
            column_name,
            data_type,
            is_nullable,
            column_default,
            ordinal_position
        FROM information_schema.columns
        WHERE table_schema = %(schema)s
          AND table_name = %(table)s
        ORDER BY ordinal_position
    """.strip()

    primary_key_columns = """
        SELECT kcu.column_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
          ON tc.constraint_name = kcu.constraint_name
         AND tc.table_schema = kcu.table_schema
        WHERE tc.constraint_type = 'PRIMARY KEY'
          AND tc.table_schema = %(schema)s
          AND tc.table_name = %(table)s
        ORDER BY kcu.ordinal_position
    """.strip()

    foreign_keys = """
        SELECT
            tc.constraint_name,
            kcu.column_name,
            ccu.table_schema AS referenced_schema,
            ccu.table_name AS referenced_table,
            ccu.column_name AS referenced_column
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
          ON tc.constraint_name = kcu.constraint_name
         AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage ccu
          ON ccu.constraint_name = tc.constraint_name
         AND ccu.table_schema = tc.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY'
          AND tc.table_schema = %(schema)s
          AND tc.table_name = %(table)s
        ORDER BY tc.constraint_name, kcu.ordinal_position
    """.strip()

    list_indexes = """
        SELECT
            i.relname AS index_name,
            ix.indisunique AS is_unique,
            ix.indisprimary AS is_primary,
            pg_get_indexdef(ix.indexrelid) AS definition
        FROM pg_index ix
        JOIN pg_class t ON t.oid = ix.indrelid
        JOIN pg_class i ON i.oid = ix.indexrelid
        JOIN pg_namespace n ON n.oid = t.relnamespace
        WHERE n.nspname = %(schema)s
          AND t.relname = %(table)s
        ORDER BY i.relname
    """.strip()

