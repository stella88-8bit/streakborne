"""The connection pool and the tables."""

from pathlib import Path

import asyncpg

SQL_DIR = Path(__file__).parent


async def get_pool(database_url):
	# the timeout frees a connection if one query hangs
	return await asyncpg.create_pool(database_url, min_size=1, command_timeout=30)


async def create_tables(conn):
	"""Create what is missing and fill the shop. Safe to run on every start."""
	for file_name in ("schema.sql", "seed.sql"):
		await conn.execute((SQL_DIR / file_name).read_text(encoding="utf-8"))
