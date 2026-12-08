"""Data access layer for PostgreSQL warehouse and Olist CSV/reference datasets."""

from .warehouse_reader import WarehouseReader

__all__ = ["WarehouseReader"]
