from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class RunSelectRequest(BaseModel):
    """Request schema for executing a read-only SELECT query."""

    sql: str = Field(min_length=1)
    max_rows: int = 200
    timeout_ms: int = 5_000


class ColumnSpec(BaseModel):
    """Column metadata for a query result."""

    name: str
    type: str


class RunSelectResponse(BaseModel):
    """Response schema for a SELECT query."""

    columns: list[ColumnSpec]
    rows: list[list[Any]]
    row_count: int
    truncated: bool


class ExplainQueryRequest(BaseModel):
    """Request schema for explaining a query."""

    sql: str = Field(min_length=1)
    analyze: bool = False
    timeout_ms: int = 5_000


class ExplainQueryResponse(BaseModel):
    """Response schema for query explain results."""

    plan_json: Any
    summary: str


class ExplainQueryIntentRequest(BaseModel):
    """Request schema for extracting intent from a SQL query."""

    sql: str = Field(min_length=1)


class JoinInfo(BaseModel):
    """A detected join relationship when inferable."""

    left: str
    right: str
    join_type: str
    condition: str | None = None


class ExplainQueryIntentResponse(BaseModel):
    """Response schema for query intent extraction."""

    tables: list[str]
    joins: list[JoinInfo]
    filters: list[str]
    notes: list[str]

