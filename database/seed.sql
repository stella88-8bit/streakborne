-- Shop items. Runs on every start, so an item that already exists is left alone.
insert into items (code, title, price) values
	('potion', 'Potion', 50),
	('shield', 'Shield', 80),
	('scroll', 'Scroll', 120)
on conflict (code) do nothing;
