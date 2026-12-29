"""Russian translations: English phrase from the code -> Russian phrase.

The phrases avoid words that depend on the gender of the player. tests/test_language.py
checks that nothing is missing and that the {gaps} match.
"""

RU = {
	# menu buttons
	"✅ Today": "✅ Сегодня",
	"📋 Habits": "📋 Привычки",
	"🧙 Hero": "🧙 Герой",
	"🛒 Shop": "🛒 Лавка",
	"❓ Guide": "❓ Справка",
	"Cancel": "Отмена",
	# inline buttons
	"➕ Add habit": "➕ Добавить привычку",
	"🗄 Archive…": "🗄 В архив…",
	"⬅️ Back": "⬅️ Назад",
	"Yes, archive": "Да, в архив",
	"Undo": "Отменить",
	"Mark it": "Отметить",
	"Use {item}": "Использовать: {item}",
	"Use now": "Использовать",
	"🎒 Inventory": "🎒 Сумка",
	"📊 Stats": "📊 Летопись",
	"🏆 Top": "🏆 Лучшие",
	"⏰ Reminder": "⏰ Напоминание",
	"🌐 Language": "🌐 Язык",
	"🔕 Off": "🔕 Выкл",
	"{item} - {price} coins": "{item}: {price} монет",
	"{difficulty}: +{xp} XP, -{damage} HP if missed": (
		"{difficulty}: +{xp} XP, пропуск -{damage} HP"
	),
	"Write my own": "Своя привычка",
	# commands in the "/" menu
	"Awaken your hunter": "Пробудить охотника",
	"All rules and buttons": "Все правила и кнопки",
	"A short guide": "Краткая справка",
	"Your belongings": "Твои вещи",
	"Your chronicle": "Твоя летопись",
	"Mightiest hunters": "Сильнейшие охотники",
	"Set the daily reminder": "Ежедневное напоминание",
	"Choose the language": "Выбрать язык",
	# names from the game and the database
	"Warrior": "Воин",
	"Mage": "Маг",
	"Rogue": "Плут",
	"Easy": "Лёгкая",
	"Medium": "Средняя",
	"Hard": "Тяжёлая",
	"easy": "лёгкая",
	"medium": "средняя",
	"hard": "тяжёлая",
	"Potion": "Зелье",
	"Shield": "Щит",
	"Scroll": "Свиток",
	"First deed": "Первое деяние",
	"Streak of 7": "Серия 7",
	"Streak of 30": "Серия 30",
	"Level 5": "Уровень 5",
	"100 deeds": "100 деяний",
	"Read 10 pages": "Прочитать 10 страниц",
	"Walk 20 minutes": "Прогулка 20 минут",
	"Drink water": "Выпить воды",
	# start and registration
	"Welcome back, {name}. The hunt continues.": "С возвращением, {name}. Охота продолжается.",
	"The night is long, stranger. What is your name, hunter?": (
		"Ночь длинна, странник. Как тебя зовут, охотник?"
	),
	"A name must be 1-{limit} characters. Speak again.": (
		"Имя должно быть от 1 до {limit} знаков. Повтори."
	),
	"Choose your path:\nWarrior - 20% less damage\nMage - 10% more XP\nRogue - 20% more coins": (
		"Выбери свой путь:\nВоин: урон меньше на 20%\nМаг: на 10% больше XP\n"
		"Плут: на 20% больше монет"
	),
	"Warrior - 20% less damage\nMage - 10% more XP\nRogue - 20% more coins": (
		"Воин: урон меньше на 20%\nМаг: на 10% больше XP\nПлут: на 20% больше монет"
	),
	"Hunter {name} has awakened.": "Охотник {name} пробуждается.",
	"If oaths remain unkept, I will call you at {time}. /remind off to silence me.": (
		"Если клятвы останутся несдержанными, я позову тебя в {time}. /remind off, чтобы я молчал."
	),
	"Choose your first oath:": "Выбери первую клятву:",
	"The rite is abandoned.": "Обряд прерван.",
	"The rite is abandoned. Send /start to awaken.": (
		"Обряд прерван. Отправь /start, чтобы пробудиться."
	),
	"Now I speak English.": "Теперь я говорю по-русски.",
	"Keep your oaths to earn XP and coins. Break them and you bleed.": (
		"Держи клятвы и получай XP и монеты. Нарушишь, и прольётся кровь."
	),
	"A new day begins at midnight in Dushanbe (UTC+5).": (
		"Новый день начинается в полночь по Душанбе (UTC+5)."
	),
	# general answers
	"You have not awakened. Send /start": "Ты ещё не пробудился для охоты. Отправь /start",
	"This button has gone cold.": "Эта кнопка остыла.",
	"This oath is not yours to touch.": "Эта клятва не твоя.",
	"The night swallowed that. Try again.": "Ночь поглотила это. Попробуй ещё раз.",
	"Answer the question above or press Cancel.": "Ответь на вопрос выше или нажми «Отмена».",
	# habits
	"You have sworn no oaths.": "У тебя нет клятв.",
	"{title} ({difficulty}), streak {streak}": "{title} ({difficulty}), серия {streak}",
	"Your oaths:": "Твои клятвы:",
	"The oath is sworn: {title}. Already done? Mark it.": (
		"Клятва дана: {title}. Уже выполнено? Отметь."
	),
	"Name your oath (up to {limit} characters).": "Назови свою клятву (до {limit} знаков).",
	"An oath must be 1-{limit} characters. Try again.": (
		"Клятва должна быть от 1 до {limit} знаков. Ещё раз."
	),
	"How heavy is this oath?": "Насколько тяжела эта клятва?",
	"The oath is sworn: {title}.": "Клятва дана: {title}.",
	"Already done? Mark it.": "Уже выполнено? Отметь.",
	"Which oath do you release?": "Какую клятву отпускаешь?",
	'Archive "{title}"? Its streak ({streak}) will be lost, the history stays.': (
		"Убрать «{title}» в архив? Серия ({streak}) сгорит, история останется."
	),
	"The oath is released.": "Клятва отпущена.",
	"You already carry {limit} oaths.": "Ты уже несёшь {limit} клятв.",
	"No more than {limit} new oaths in one day.": "Не больше {limit} новых клятв в день.",
	"This oath is already sworn.": "Эта клятва уже дана.",
	# today
	"Tonight's hunt:": "Охота этой ночи:",
	"+{xp} XP, +{coins} coins, streak {streak}. Well hunted.": (
		"+{xp} XP, +{coins} монет, серия {streak}. Славная охота."
	),
	"The flame is low, not gone. +{hp} HP": "Пламя слабо, но не угасло. +{hp} HP",
	"Level {level}. Your wounds close.": "Уровень {level}. Раны затягиваются.",
	"Your oaths grow: {active} at once, {new} new a day.": (
		"Клятв становится больше: {active} разом, {new} новых в день."
	),
	"Achievement earned: {title}": "Получено достижение: {title}",
	"The deed is undone. -{xp} XP, -{coins} coins": "Деяние отменено. -{xp} XP, -{coins} монет",
	"This deed is already done.": "Это уже сделано.",
	"What is done cannot be undone.": "Сделанного не отменить.",
	# hero
	"{name}, level {level}": "{name}, уровень {level}",
	"Class: {hero_class}": "Класс: {hero_class}",
	"Coins: {coins}": "Монеты: {coins}",
	"Best streak: {streak}": "Лучшая серия: {streak}",
	"Oaths: {active}/{limit}, new a day: {new}": "Клятвы: {active}/{limit}, новых в день: {new}",
	"Achievements: {titles}": "Достижения: {titles}",
	"none yet": "пока нет",
	# shop and inventory
	"The merchant waits. Your coins: {coins}": "Торговец ждёт. Твои монеты: {coins}",
	"+{hp} HP, up to {max}.": "+{hp} HP, не выше {max}.",
	"saves you from one missed habit, by itself.": "сам спасает от одного пропуска.",
	"double XP until midnight.": "двойной XP до полуночи.",
	"Your satchel is empty.": "Твоя сумка пуста.",
	"Your belongings:": "Твои вещи:",
	"{item} is yours.": "Теперь у тебя есть: {item}.",
	"It works by itself.": "Действует само.",
	"Not enough coins, hunter.": "Не хватает монет, охотник.",
	"The shelf has changed. Tap again to buy.": "Полка изменилась. Нажми ещё раз, чтобы купить.",
	"You have no wounds to close.": "Ран нет, лечить нечего.",
	"Warmth returns. HP: {hp}/{max}": "Тепло возвращается. HP: {hp}/{max}",
	"XP is already doubled tonight.": "XP этой ночью уже удвоен.",
	"Tonight, XP is doubled.": "Этой ночью XP удвоен.",
	"You do not have that.": "У тебя этого нет.",
	# statistics
	"Your chronicle is empty.": "Твоя летопись пуста.",
	"{title}: {week} in 7 days, {month} in 30 days": (
		"{title}: {week} за 7 дней, {month} за 30 дней"
	),
	"Your chronicle:": "Твоя летопись:",
	"{place}. {name}, level {level}, {xp} XP": "{place}. {name}, уровень {level}, {xp} XP",
	"Mightiest hunters:": "Сильнейшие охотники:",
	"Your place: {place}": "Твоё место: {place}",
	# reminder
	"Daily call: {time}.\nAnother time: /remind 07:30": (
		"Ежедневный зов: {time}.\nДругое время: /remind 07:30"
	),
	"off": "выключен",
	"I will stay silent.": "Я буду молчать.",
	"I will call you at {time}.": "Я позову тебя в {time}.",
	"Use /remind 09:00 or /remind off.": "Напиши /remind 09:00 или /remind off.",
	"The candle flickers. Unfinished:": "Свеча дрожит. Не сделано:",
	"{title} (streak {streak})": "{title} (серия {streak})",
	# midnight
	"Dawn. Yesterday: {done} of {total}, -{lost} HP": (
		"Рассвет. Вчера: {done} из {total}, -{lost} HP"
	),
	"Your shield took the blow.": "Щит принял удар.",
	"Your flame has gone out. Rise again, hunter.": "Твоё пламя угасло. Восстань, охотник.",
	# after a restart
	"The flame burns again. I am back on watch, hunter.": (
		"Пламя снова горит. Я опять на страже, охотник."
	),
	# the guide: page buttons
	"Basics": "Основы",
	"Buttons": "Кнопки",
	"Habits": "Привычки",
	"XP and coins": "XP и монеты",
	"Midnight and HP": "Полночь и HP",
	"Classes": "Классы",
	"Shop": "Лавка",
	"Achievements": "Достижения",
	"Reminder": "Напоминание",
	"Commands": "Команды",
	# the guide: pages
	(
		"Streakborne turns your habits into a hunt.\n"
		"Do a real deed, mark it here and your hero grows. Miss it and your hero bleeds.\n\n"
		"Choose a page below."
	): (
		"Streakborne превращает твои привычки в охоту.\n"
		"Сделай настоящее дело, отметь его здесь, и герой растёт. Пропустишь, и он теряет кровь."
		"\n\nВыбери страницу ниже."
	),
	(
		"Buttons under the input field:\n\n"
		"✅ Today - your habits for today. Tap one to mark it done. Undo takes it back.\n"
		"📋 Habits - all your habits. Add a new one or archive an old one.\n"
		"🧙 Hero - your level, XP, HP, coins and achievements, with buttons for your inventory, "
		"statistics, the top, the reminder and the language.\n"
		"🛒 Shop - buy potions, shields and scrolls.\n"
		"❓ Guide - this guide.\n"
		"Cancel - leaves a question you do not want to answer.\n\n"
		"📍 marks the page or the choice you are on."
	): (
		"Кнопки под полем ввода:\n\n"
		"✅ Сегодня: привычки на сегодня. Нажми, чтобы отметить. «Отменить» возвращает назад.\n"
		"📋 Привычки: все твои привычки. Здесь добавляют новые и убирают старые в архив.\n"
		"🧙 Герой: уровень, XP, HP, монеты и достижения, а ещё кнопки сумки, летописи, "
		"лучших, напоминания и языка.\n"
		"🛒 Лавка: зелья, щиты и свитки.\n"
		"❓ Справка: эти страницы.\n"
		"Отмена: выйти из вопроса, на который не хочешь отвечать.\n\n"
		"📍 показывает, на какой странице или выборе ты сейчас."
	),
	(
		"A new hero is called at {time}, if something is still unfinished.\n"
		"Hero, then Reminder - pick a time or turn it off\n"
		"/remind 07:30 - any other time (one call a day)\n"
		"/remind off - silence\n\n"
		"The call has the same buttons as Today, so you can mark a deed right there."
	): (
		"Нового героя я зову в {time}, если что-то ещё не сделано.\n"
		"«Герой», затем «Напоминание»: выбрать время или выключить\n"
		"/remind 07:30: любое другое время (один зов в день)\n"
		"/remind off: тишина\n\n"
		"Под напоминанием те же кнопки, что в «Сегодня», так что отметить можно прямо там."
	),
	(
		"Start in 📋 Habits, then Add habit. Take a ready one or write your own "
		"(up to 50 characters) and pick how heavy it is.\n\n"
		"You may carry {active} habits and add {new} a day. Both grow by one at levels "
		"{first}, {second}, {third} and so on.\n\n"
		"Archive removes a habit from the list and asks first. Its current streak is lost, "
		"its history stays.\n"
		"The buttons of an old Today list work until midnight only."
	): (
		"Открой «📋 Привычки», затем «Добавить привычку». Возьми готовую или напиши свою "
		"(до 50 знаков) и выбери тяжесть.\n\n"
		"Одновременно можно держать {active} привычек и добавлять {new} в день. Оба числа растут "
		"на 1 на уровнях {first}, {second}, {third} и дальше.\n\n"
		"«В архив» убирает привычку из списка и сначала переспрашивает. Текущая серия сгорает, "
		"история остаётся.\n"
		"Кнопки старого списка «Сегодня» работают только до полуночи."
	),
	"{difficulty}: +{xp} XP, +{coins} coins, -{damage} HP if missed": (
		"{difficulty}: +{xp} XP, +{coins} монет, за пропуск -{damage} HP"
	),
	(
		"Every full 7 days of a streak add 10% XP, up to 50%.\n"
		"The next level needs 100 x level XP. A new level restores all HP.\n\n"
		"Undo gives the reward back. It is closed if the mark brought a new level "
		"or you have already spent the coins."
	): (
		"Каждые полные 7 дней серии дают +10% XP, не больше 50%.\n"
		"До следующего уровня нужно 100 × уровень XP. Новый уровень восстанавливает все HP.\n\n"
		"«Отменить» возвращает награду. Оно закрыто, если отметка дала новый уровень "
		"или монеты уже потрачены."
	),
	(
		"A day ends at midnight in Dushanbe (UTC+5). Then you get the dawn report.\n\n"
		"Each missed habit costs HP and resets its streak. A shield takes one miss by itself.\n"
		"The day after a fully empty one costs no HP. Streaks still reset there, unless a shield "
		"saves them.\n"
		"The first mark after two empty days gives +{back} HP.\n"
		"If the bot itself was off at midnight, that day is not counted against you.\n\n"
		"At 0 HP you lose all XP and half your coins, keep your level and rise with {max} HP."
	): (
		"День кончается в полночь по Душанбе (UTC+5). Потом приходит отчёт на рассвете.\n\n"
		"Каждая пропущенная привычка отнимает HP и обнуляет серию. Щит сам принимает один "
		"пропуск.\n"
		"День после полностью пустого не отнимает HP. Серии в нём всё равно сгорают, если их не "
		"спасёт щит.\n"
		"Первая отметка после двух пустых дней даёт +{back} HP.\n"
		"Если в полночь был выключен сам бот, этот день тебе не засчитывается.\n\n"
		"При 0 HP сгорает весь XP и половина монет, уровень остаётся, и ты встаёшь с {max} HP."
	),
	"You choose a class once, when you awaken.": "Класс выбирают один раз, при пробуждении.",
	"Use a potion or a scroll from Hero, then Inventory, or with /inventory.": (
		"Зелье и свиток используют через «Герой», затем «Сумка», или командой /inventory."
	),
	"Buy in 🛒 Shop.": "Покупки в «🛒 Лавке».",
	"Earned once and kept forever. Hero shows yours.": (
		"Даются один раз и остаются навсегда. Твои видно в «Герое»."
	),
	"/top shows your hero's name to other players.": "/top показывает имя героя другим игрокам.",
}
