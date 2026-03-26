from __future__ import annotations

from pydantic import BaseModel


class ListTablesRequest(BaseModel):
    """Request schema for listing tables in a schema."""

    schema: str
    include_views: bool = False


class TableItem(BaseModel):
    """A table-like object (table/view/materialized view)."""

    schema: str
    name: str
    kind: str


class ListTablesResponse(BaseModel):
    """Response schema for listing tables."""

    items: list[TableItem]


class ListSchemasResponse(BaseModel):
    """Response schema for listing schemas."""

    schemas: list[str]


class DescribeTableRequest(BaseModel):
    """Request schema for describing a table."""

    schema: str
    table: str


class ColumnInfo(BaseModel):
    """Column details for a table."""

    name: str
    data_type: str
    is_nullable: bool
    default: str | None
    ordinal_position: int


class ForeignKeyInfo(BaseModel):
    """Foreign key constraint details."""

    constraint_name: str
    columns: list[str]
    referenced_schema: str
    referenced_table: str
    referenced_columns: list[str]


class DescribeTableResponse(BaseModel):
    """Response schema for describing a table."""

    columns: list[ColumnInfo]
    primary_key: list[str]
    foreign_keys: list[ForeignKeyInfo]


class ListIndexesRequest(BaseModel):
    """Request schema for listing indexes."""

    schema: str
    table: str


class IndexInfo(BaseModel):
    """Index details returned from Postgres catalog."""

    name: str
    is_unique: bool
    is_primary: bool
    definition: str


class ListIndexesResponse(BaseModel):
    """Response schema for listing indexes."""

    indexes: list[IndexInfo]


class ListForeignKeysResponse(BaseModel):
    """Response schema for listing foreign keys."""

    foreign_keys: list[ForeignKeyInfo]

