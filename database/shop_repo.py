"""Queries for the items and inventory tables. Coins and quantities never go below zero."""


async def get_items(conn):
	return await conn.fetch("select * from items order by price")


async def get_shelf(conn, user_id):
	"""The items of the shop, each with how many of it the player already has."""
	return await conn.fetch(
		"""
		select i.*, coalesce(v.quantity, 0) as owned
		from items i
		left join inventory v on v.item_id = i.id and v.user_id = $1
		order by i.price
		""",
		user_id,
	)


async def count_item(conn, user_id, item_id):
	quantity = await conn.fetchval(
		"select quantity from inventory where user_id = $1 and item_id = $2", user_id, item_id
	)
	return quantity or 0


async def get_item(conn, item_id):
	return await conn.fetchrow("select * from items where id = $1", item_id)


async def buy_item(conn, user_id, item_id):
	"""Run inside a transaction. Return False if there are not enough coins."""
	# the condition and the payment are one query, so two taps cannot overspend
	coins = await conn.fetchval(
		"""
		update users set coins = users.coins - items.price
		from items
		where items.id = $2 and users.telegram_id = $1 and users.coins >= items.price
		returning users.coins
		""",
		user_id,
		item_id,
	)
	if coins is None:
		return False
	await conn.execute(
		"""
		insert into inventory (user_id, item_id, quantity)
		values ($1, $2, 1)
		on conflict (user_id, item_id) do update set quantity = inventory.quantity + 1
		""",
		user_id,
		item_id,
	)
	return True


async def use_item(conn, user_id, code):
	"""Spend one item. Return False if the player has none."""
	left = await conn.fetchval(
		"""
		update inventory set quantity = quantity - 1
		from items
		where items.id = inventory.item_id and items.code = $2
			and inventory.user_id = $1 and inventory.quantity > 0
		returning inventory.quantity
		""",
		user_id,
		code,
	)
	return left is not None


async def get_inventory(conn, user_id):
	return await conn.fetch(
		"""
		select i.code, i.title, v.quantity
		from inventory v
		join items i on i.id = v.item_id
		where v.user_id = $1 and v.quantity > 0
		order by i.price
		""",
		user_id,
	)
