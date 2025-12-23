import os
from aiogram import types, Dispatcher, F, Router
from aiogram.filters import Command, CommandStart, StateFilter, CommandObject, CREATOR
from aiogram.fsm.context import FSMContext
from aiogram.filters.command import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from service import generate_options_keyboard, get_question, new_quiz, get_quiz_index, update_quiz_state, get_score_count, get_total_questions_count, get_correct_answer

router = Router()

@router.callback_query(F.data == "right_answer")
async def right_answer(callback: types.CallbackQuery):
    questions_count = await get_total_questions_count()

    await callback.bot.edit_message_reply_markup(
        chat_id=callback.from_user.id,
        message_id=callback.message.message_id,
        reply_markup=None
    )

    await callback.message.answer("✅ Верно!")
    current_question_index = await get_quiz_index(callback.from_user.id)
    current_score_count = await get_score_count(callback.from_user.id)

    current_question_index += 1
    current_score_count += 1

    await update_quiz_state(callback.from_user.id, current_question_index, current_score_count)

    if current_question_index <= questions_count:
        await get_question(callback.message, callback.from_user.id)
    else:
        await callback.message.answer(
            f"🎉 Квиз завершён!\n🏆 Результат: {current_score_count} / {questions_count}"
            )

  
@router.callback_query(F.data == "wrong_answer")
async def wrong_answer(callback: types.CallbackQuery):
    questions_count = await get_total_questions_count()
    
    await callback.bot.edit_message_reply_markup(
        chat_id=callback.from_user.id,
        message_id=callback.message.message_id,
        reply_markup=None
    )

    current_score_count = await get_score_count(callback.from_user.id)
    current_question_index = await get_quiz_index(callback.from_user.id)
    correct_answer = await get_correct_answer(current_question_index)

    await callback.message.answer(f"❌ Неправильно\n✅ Правильный ответ: {correct_answer}")
    
    current_question_index += 1
    await update_quiz_state(callback.from_user.id, current_question_index, current_score_count)


    if current_question_index <= questions_count:
        await get_question(callback.message, callback.from_user.id)
    else:
        await callback.message.answer(
            f"🎉 Квиз завершён!\n🏆 Результат: {current_score_count} / {questions_count}"
        )


@router.message(Command("start"))
async def cmd_start(message: types.Message):
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="Начать игру")]
        ], 
        resize_keyboard=True
    )
    
    image_url = "https://storage.yandexcloud.net/quiz-bot-store/logo.jpeg"
    
    try:
        await message.answer_photo(
            photo=image_url,
            caption="Добро пожаловать в python-викторину!",
            reply_markup=keyboard
        )
    except Exception as e:
        await message.answer(
            f"Добро пожаловать в python-викторину! (ошибка: {str(e)})",
            reply_markup=keyboard
        )


@router.message(F.text=="Начать игру")
@router.message(Command("quiz"))
async def cmd_quiz(message: types.Message):
    
    await message.answer(f"Давайте начнем квиз!")
    await new_quiz(message)
    

