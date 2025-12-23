from database import pool, execute_update_query, execute_select_query
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from aiogram import types


def generate_options_keyboard(answer_options, right_answer):
    builder = InlineKeyboardBuilder()

    for option in answer_options:
        builder.add(types.InlineKeyboardButton(
            text=option,
            callback_data="right_answer" if option == right_answer else "wrong_answer")
        )

    builder.adjust(1)
    return builder.as_markup()


async def get_question(message, user_id):
    current_question_index = await get_quiz_index(user_id)
    
    if current_question_index is None:
        await message.answer("❌ Ошибка: не удалось определить текущий вопрос.")
        return

    query = """
        DECLARE $question_index AS Uint64;

        SELECT question, options, correct_option
        FROM quiz_question
        WHERE question_id = $question_index;
    """
    
    result = execute_select_query(pool, query, question_index=current_question_index)
    
    # Проверяем, что вопрос найден
    if not result:
        await message.answer("❌ Ошибка: вопрос не найден в базе данных.")
        return
    
    row = result[0]
    question_text = row['question']
    options = row['options'].split(',')
    correct_option_idx = row['correct_option']

    kb = generate_options_keyboard(options, options[correct_option_idx])

    await message.answer(question_text, reply_markup=kb)


async def get_total_questions_count():
    query = "SELECT COUNT(*) AS total FROM quiz_question;"
    
    result = execute_select_query(pool, query)
    
    if result:
        return result[0]['total']
    return 0


async def get_correct_answer(question_index):
    query = """
        DECLARE $question_index AS Uint64;

        SELECT options, correct_option
        FROM quiz_question
        WHERE question_id = $question_index
    """

    result = execute_select_query(pool, query, question_index=question_index)

    row = result[0]
    options = row['options'].split(",")
    correct_option_idx = row['correct_option']

    return options[correct_option_idx]



async def new_quiz(message):
    user_id = message.from_user.id
    current_question_index = 1
    current_score_count = 0

    await update_quiz_state(user_id, current_question_index, current_score_count)
    await get_question(message, user_id)


async def get_quiz_index(user_id):
    get_user_index = """
        DECLARE $user_id AS Uint64;

        SELECT question_index
        FROM `quiz_state`
        WHERE user_id == $user_id;
    """
    results = execute_select_query(pool, get_user_index, user_id=user_id)

    if len(results) == 0:
        return 0
    if results[0]["question_index"] is None:
        return 0
    return results[0]["question_index"]    

    
async def get_score_count(user_id):
    get_user_score = """
        DECLARE $user_id AS Uint64;

        SELECT score
        FROM `quiz_state`
        WHERE user_id == $user_id;
    """

    results = execute_select_query(pool, get_user_score, user_id=user_id)

    if len(results) == 0:
        return 0
    if results[0]["score"] is None:
        return 0
    return results[0]["score"]
    

async def update_quiz_state(user_id, question_index, score):
    set_quiz_state = """
        DECLARE $user_id AS Uint64;
        DECLARE $question_index AS Uint64;
        DECLARE $score AS Uint64;

        UPSERT INTO `quiz_state` (`user_id`, `question_index`, `score`)
        VALUES ($user_id, $question_index, $score);
    """

    execute_update_query(
        pool,
        set_quiz_state,
        user_id=user_id,
        question_index=question_index,
        score=score
    )
