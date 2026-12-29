"""/start, /help, Cancel and registration."""

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from callbacks import ChooseClass
from clock import yesterday
from database.users_repo import add_user, get_user
from handlers.helpers import clean_line
from keyboards import cancel_kb, class_kb, main_kb, ready_kb
from services.refusal import Refusal
from states import Register
from texts import COLD_BUTTON

router = Router()

MAX_NAME = 30

# The one list of commands: both the "/" menu and /help are built from it.
COMMANDS = {
	"start": "Awaken your hunter",
	"help": "How the hunt works",
	"inventory": "Your belongings",
	"stats": "Your chronicle",
	"top": "Mightiest hunters",
	"remind": "A daily call: 09:00 or off",
}

HELP = "\n".join(
	[
		"Keep your oaths to earn XP and coins. Break them and you bleed.",
		"A new day begins at midnight in Dushanbe (UTC+5).",
		*(f"/{command} - {description}" for command, description in COMMANDS.items()),
	]
)


# /start, /help and Cancel stay above the form steps, so they are never read as input.
@router.message(CommandStart())
async def start(message: Message, state: FSMContext, pool):
	await state.clear()
	async with pool.acquire() as conn:
		hero = await get_user(conn, message.from_user.id)

	if hero:
		await message.answer(
			f"Welcome back, {hero['name']}. The hunt continues.", reply_markup=main_kb()
		)
		return

	await state.set_state(Register.name)
	await message.answer(
		"The night is long, stranger. What is your name, hunter?", reply_markup=cancel_kb()
	)


@router.message(Command("help"))
async def show_help(message: Message):
	await message.answer(HELP)


@router.message(F.text == "Cancel")
async def cancel(message: Message, state: FSMContext, pool):
	await state.clear()
	async with pool.acquire() as conn:
		hero = await get_user(conn, message.from_user.id)

	if hero:
		await message.answer("The rite is abandoned.", reply_markup=main_kb())
	else:
		await message.answer(
			"The rite is abandoned. Send /start to awaken.", reply_markup=ReplyKeyboardRemove()
		)


# Other commands fall through to other.py instead of becoming a name.
@router.message(Register.name, F.text, ~F.text.startswith("/"))
async def register_name(message: Message, state: FSMContext):
	name = clean_line(message.text)
	if not 1 <= len(name) <= MAX_NAME:
		await message.answer(f"A name must be 1-{MAX_NAME} characters. Speak again.")
		return

	await state.update_data(name=name)
	await state.set_state(Register.hero_class)
	await message.answer("Choose your path: Warrior, Mage or Rogue.", reply_markup=class_kb())


@router.callback_query(Register.hero_class, ChooseClass.filter())
async def register_class(
	callback: CallbackQuery, callback_data: ChooseClass, state: FSMContext, pool
):
	name = await state.get_value("name")
	# leave the form first, so a second tap changes nothing
	await state.clear()
	if not name:
		raise Refusal(COLD_BUTTON, alert=False)

	async with pool.acquire() as conn:
		# yesterday counts as closed: no penalty for the days before joining
		created = await add_user(
			conn, callback.from_user.id, name, yesterday(), callback_data.hero_class.title()
		)
	if not created:
		raise Refusal(COLD_BUTTON, alert=False)

	await callback.message.answer(f"Hunter {name} has awakened.", reply_markup=main_kb())
	await callback.message.answer("Choose your first oath:", reply_markup=ready_kb())
	await callback.answer()
