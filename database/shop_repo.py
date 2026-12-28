# КВЕСТ 7. Магазин и инвентарь. ТЗ, раздел 8: "не уйти в минус".


async def get_items(conn):
	pass


async def buy_item(conn, user_id, item_id):
	# TODO: списать монеты (update ... where coins >= $2 returning),
	#   добавить в inventory (on conflict ... do update set quantity = ...)
	# Подумай: где должна открываться транзакция?
	pass


async def use_item(conn, user_id, code):
	pass


async def get_inventory(conn, user_id):
	pass
