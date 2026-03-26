from __future__ import annotations

from collections import defaultdict

from db_explorer_mcp.db.gateway import PostgresGateway
from db_explorer_mcp.explorer.queries import ExplorerQueries
from db_explorer_mcp.schemas.explorer import (
    ColumnInfo,
    DescribeTableResponse,
    ForeignKeyInfo,
    IndexInfo,
    ListForeignKeysResponse,
    ListIndexesResponse,
    ListSchemasResponse,
    ListTablesResponse,
    TableItem,
)


class ExplorerService:
    """Read-only schema exploration backed by Postgres catalogs."""

    def __init__(self, p_db_gateway: PostgresGateway) -> None:
        self._db_gateway = p_db_gateway

    def list_schemas(self) -> ListSchemasResponse:
        """Return non-system schemas visible in the database."""
        result = self._db_gateway.execute_readonly_query(ExplorerQueries.list_schemas, p_timeout_ms=2_000)
        schemas = [str(row["nspname"]) for row in result.rows]
        return ListSchemasResponse(schemas=schemas)

    def list_tables(self, p_schema: str, p_include_views: bool) -> ListTablesResponse:
        """List tables (and optionally views) for a given schema."""
        sql = ExplorerQueries.list_tables_with_views if p_include_views else ExplorerQueries.list_tables
        result = self._db_gateway.execute_readonly_query(
            sql,
            {"schema": p_schema},
            p_timeout_ms=2_000,
        )

        items: list[TableItem] = []
        for row in result.rows:
            schema = str(row["schema"])
            name = str(row["name"])
            kind = str(row["kind"]).lower()
            kind = "table" if kind in {"base table", "table"} else kind
            items.append(TableItem(schema=schema, name=name, kind=kind))
        return ListTablesResponse(items=items)

    def describe_table(self, p_schema: str, p_table: str) -> DescribeTableResponse:
        """Describe table columns, primary key, and foreign keys."""
        columns_result = self._db_gateway.execute_readonly_query(
            ExplorerQueries.describe_columns,
            {"schema": p_schema, "table": p_table},
            p_timeout_ms=2_000,
        )
        columns: list[ColumnInfo] = []
        for row in columns_result.rows:
            columns.append(
                ColumnInfo(
                    name=str(row["column_name"]),
                    data_type=str(row["data_type"]),
                    is_nullable=str(row["is_nullable"]).lower() == "yes",
                    default=str(row["column_default"]) if row["column_default"] is not None else None,
                    ordinal_position=int(row["ordinal_position"]),
                )
            )

        pk_result = self._db_gateway.execute_readonly_query(
            ExplorerQueries.primary_key_columns,
            {"schema": p_schema, "table": p_table},
            p_timeout_ms=2_000,
        )
        primary_key = [str(row["column_name"]) for row in pk_result.rows]

        foreign_keys = self._fetch_foreign_keys(p_schema=p_schema, p_table=p_table)

        return DescribeTableResponse(columns=columns, primary_key=primary_key, foreign_keys=foreign_keys)

    def list_indexes(self, p_schema: str, p_table: str) -> ListIndexesResponse:
        """List indexes for a given table."""
        result = self._db_gateway.execute_readonly_query(
            ExplorerQueries.list_indexes,
            {"schema": p_schema, "table": p_table},
            p_timeout_ms=2_000,
        )

        indexes: list[IndexInfo] = []
        for row in result.rows:
            indexes.append(
                IndexInfo(
                    name=str(row["index_name"]),
                    is_unique=bool(row["is_unique"]),
                    is_primary=bool(row["is_primary"]),
                    definition=str(row["definition"]),
                )
            )
        return ListIndexesResponse(indexes=indexes)

    def list_foreign_keys(self, p_schema: str, p_table: str) -> ListForeignKeysResponse:
        """List foreign keys for a given table."""
        foreign_keys = self._fetch_foreign_keys(p_schema=p_schema, p_table=p_table)
        return ListForeignKeysResponse(foreign_keys=foreign_keys)

    def _fetch_foreign_keys(self, *, p_schema: str, p_table: str) -> list[ForeignKeyInfo]:
        fk_result = self._db_gateway.execute_readonly_query(
            ExplorerQueries.foreign_keys,
            {"schema": p_schema, "table": p_table},
            p_timeout_ms=2_000,
        )

        grouped: dict[str, dict[str, object]] = defaultdict(dict)
        fk_columns: dict[str, list[str]] = defaultdict(list)
        fk_ref_columns: dict[str, list[str]] = defaultdict(list)

        for row in fk_result.rows:
            constraint_name = str(row["constraint_name"])
            fk_columns[constraint_name].append(str(row["column_name"]))
            grouped[constraint_name]["referenced_schema"] = str(row["referenced_schema"])
            grouped[constraint_name]["referenced_table"] = str(row["referenced_table"])
            fk_ref_columns[constraint_name].append(str(row["referenced_column"]))

        foreign_keys: list[ForeignKeyInfo] = []
        for constraint_name, meta in grouped.items():
            foreign_keys.append(
                ForeignKeyInfo(
                    constraint_name=constraint_name,
                    columns=fk_columns[constraint_name],
                    referenced_schema=str(meta["referenced_schema"]),
                    referenced_table=str(meta["referenced_table"]),
                    referenced_columns=fk_ref_columns[constraint_name],
                )
            )
        return foreign_keys

