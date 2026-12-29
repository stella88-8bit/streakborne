from tests.support import BotTestCase
from texts import CHOOSE_PATH

SECTIONS = (
	"basics",
	"buttons",
	"habits",
	"rewards",
	"midnight",
	"classes",
	"shop",
	"achievements",
	"reminder",
	"commands",
)


class AboutTest(BotTestCase):
	def keyboard(self):
		rows = self.telegram.calls[0].reply_markup.inline_keyboard
		return [button.callback_data for row in rows for button in row]

	async def test_a_stranger_can_read_it(self):
		reply = (await self.say("/about"))[0]
		self.assertIn("Streakborne", reply)
		self.assertEqual(self.keyboard(), [f"about_{section}" for section in SECTIONS])

	async def test_every_button_opens_its_page_and_keeps_the_buttons(self):
		pages = []
		for section in SECTIONS:
			pages.append((await self.tap(f"about_{section}"))[0])
			self.assertEqual(type(self.telegram.calls[0]).__name__, "EditMessageText")
			self.assertEqual(len(self.keyboard()), len(SECTIONS))
		self.assertEqual(len(set(pages)), len(SECTIONS))
		self.assertTrue(all(len(page) <= 4096 for page in pages))

	async def test_shop_page_shows_the_real_prices(self):
		page = (await self.tap("about_shop"))[0]
		for line in ("Potion - 50 coins", "Shield - 80 coins", "Scroll - 120 coins"):
			self.assertIn(line, page)

	async def test_shop_page_keeps_the_capital_letters(self):
		page = (await self.tap("about_shop"))[0]
		for line in ("+30 HP, up to 100.", "Saves you from", "Double XP until midnight."):
			self.assertIn(line, page)

	async def test_menu_button_is_not_taken_as_a_name(self):
		await self.say("/start")
		await self.tap("lang_en")
		self.assertIn("Streakborne", (await self.say("About"))[0])
		self.assertEqual(await self.say("Aziz"), [CHOOSE_PATH])

	async def test_about_is_under_the_input_field(self):
		await self.add_hero()
		await self.say("/start")
		rows = self.telegram.calls[0].reply_markup.keyboard
		self.assertIn("❓ Guide", [button.text for row in rows for button in row])
