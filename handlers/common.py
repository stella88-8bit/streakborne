"""/start, /help, /language, Cancel and registration."""

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from callbacks import ChooseClass, Language, Open
from clock import yesterday
from database.users_repo import add_user, get_user, set_language
from handlers.helpers import clean_line, redraw
from i18n import language, tr
from keyboards import CANCEL, cancel_kb, class_kb, language_kb, main_kb, ready_kb
from services.menu import set_chat_menu
from services.refusal import Refusal
from services.reminders import DEFAULT_REMIND_AT, schedule_reminder
from states import Register
from texts import CHOOSE_LANGUAGE, CHOOSE_PATH, COLD_BUTTON, COMMANDS

router = Router()

MAX_NAME = 30


def help_text():
	return "\n".join(
		[
			tr("Keep your oaths to earn XP and coins. Break them and you bleed."),
			tr("A new day begins at midnight in Dushanbe (UTC+5)."),
			*(f"/{command} - {tr(description)}" for command, description in COMMANDS.items()),
		]
	)


# /start, /help and Cancel stay above the form steps, so they are never read as input.
@router.message(CommandStart())
async def start(message: Message, state: FSMContext, pool, admins):
	await state.clear()
	async with pool.acquire() as conn:
		hero = await get_user(conn, message.from_user.id)

	if hero:
		await message.answer(
			tr("Welcome back, {name}. The hunt continues.", name=hero["name"]),
			reply_markup=main_kb(message.from_user.id in admins),
		)
		return

	await state.set_state(Register.language)
	await message.answer(CHOOSE_LANGUAGE, reply_markup=language_kb())


@router.message(Command("help"))
async def show_help(message: Message):
	await message.answer(help_text())


@router.message(Command("language"))
async def show_language(message: Message):
	await message.answer(CHOOSE_LANGUAGE, reply_markup=language_kb(language.get()))


@router.callback_query(Open.filter(F.page == "language"))
async def open_language(callback: CallbackQuery):
	await callback.message.answer(CHOOSE_LANGUAGE, reply_markup=language_kb(language.get()))
	await callback.answer()


@router.callback_query(Language.filter())
async def pick_language(
	callback: CallbackQuery, callback_data: Language, state: FSMContext, pool, admins
):
	user_id = callback.from_user.id
	language.set(callback_data.code)
	async with pool.acquire() as conn:
		hero = await get_user(conn, user_id)
		if hero:
			await set_language(conn, user_id, callback_data.code)

	if hero:
		# the old keyboard has the old words, and a half-filled form would lose its Cancel
		await state.clear()
		await set_chat_menu(callback.bot, user_id, user_id in admins)
		await redraw(callback, language_kb(callback_data.code))
		await callback.message.answer(
			tr("Now I speak English."), reply_markup=main_kb(user_id in admins)
		)
	else:
		# without a hero the choice waits in the form, whatever step it is at
		step = await state.get_state()
		await state.update_data(language=callback_data.code)
		if step == Register.hero_class.state:
			await callback.message.answer(tr(CHOOSE_PATH), reply_markup=class_kb())
		else:
			# the first step, or no /start yet: the name is the next question
			await state.set_state(Register.name)
			await callback.message.answer(
				tr("The night is long, stranger. What is your name, hunter?"),
				reply_markup=cancel_kb(),
			)
	await callback.answer()


@router.message(F.text.in_(CANCEL))
async def cancel(message: Message, state: FSMContext, pool, admins):
	await state.clear()
	async with pool.acquire() as conn:
		hero = await get_user(conn, message.from_user.id)

	if hero:
		keyboard = main_kb(message.from_user.id in admins)
		await message.answer(tr("The rite is abandoned."), reply_markup=keyboard)
	else:
		await message.answer(
			tr("The rite is abandoned. Send /start to awaken."),
			reply_markup=ReplyKeyboardRemove(),
		)


# typed instead of tapped: ask again
@router.message(Register.language, F.text, ~F.text.startswith("/"))
async def repeat_language(message: Message):
	await message.answer(CHOOSE_LANGUAGE, reply_markup=language_kb())


# Other commands fall through to other.py instead of becoming a name.
@router.message(Register.name, F.text, ~F.text.startswith("/"))
async def register_name(message: Message, state: FSMContext):
	name = clean_line(message.text)
	if not 1 <= len(name) <= MAX_NAME:
		await message.answer(
			tr("A name must be 1-{limit} characters. Speak again.", limit=MAX_NAME)
		)
		return

	await state.update_data(name=name)
	await state.set_state(Register.hero_class)
	await message.answer(tr(CHOOSE_PATH), reply_markup=class_kb())


@router.callback_query(Register.hero_class, ChooseClass.filter())
async def register_class(
	callback: CallbackQuery, callback_data: ChooseClass, state: FSMContext, pool, admins
):
	name = await state.get_value("name")
	# leave the form first, so a second tap changes nothing
	await state.clear()
	if not name:
		raise Refusal(tr(COLD_BUTTON), alert=False)

	async with pool.acquire() as conn:
		# yesterday counts as closed: no penalty for the days before joining
		created = await add_user(
			conn,
			callback.from_user.id,
			name,
			yesterday(),
			callback_data.hero_class.title(),
			language.get(),
		)
	if not created:
		raise Refusal(tr(COLD_BUTTON), alert=False)
	await set_chat_menu(callback.bot, callback.from_user.id, callback.from_user.id in admins)
	# a hero who joins after that hour is first called tomorrow
	await schedule_reminder(pool, callback.from_user.id, DEFAULT_REMIND_AT)

	keyboard = main_kb(callback.from_user.id in admins)
	await callback.message.answer(
		tr("Hunter {name} has awakened.", name=name), reply_markup=keyboard
	)
	await callback.message.answer(
		tr(
			"If oaths remain unkept, I will call you at {time}. /remind off to silence me.",
			time=f"{DEFAULT_REMIND_AT:%H:%M}",
		)
	)
	await callback.message.answer(tr("Choose your first oath:"), reply_markup=ready_kb())
	await callback.answer()
