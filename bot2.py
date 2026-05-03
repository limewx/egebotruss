import asyncio
import logging
import random
from maxapi.filters.middleware import BaseMiddleware
from maxapi.types import UpdateUnion
from typing import Any, Awaitable, Callable
from maxapi import Bot, Dispatcher
from maxapi.types import MessageCreated, Command
from typing import Dict, Any, Callable, Awaitable
user_states = {}


dp = Dispatcher()
from typing import Dict, Any, Callable, Awaitable
import random

class UdarenieMiddleware:
    def __init__(self):
        # Хранилище состояний пользователей
        self.user_states: Dict[int, Dict[str, Any]] = {}

    async def __call__(
        self,
        handler: Callable,
        event: MessageCreated,
        data: Dict[str, Any]
    ) -> Awaitable[Any]:
        # получить ID пользователя
        user_id = event.from_user.user_id

        # Добавляем состояние пользователя в контекст
        if user_id in self.user_states:
            data['user_state'] = self.user_states[user_id]
        else:
            data['user_state'] = None

        # Вызываем следующий обработчик в цепочке
        result = await handler(event, data)
        return result

    def set_user_state(self, user_id: int, state: Dict[str, Any]):
        """Установить состояние пользователя"""
        self.user_states[user_id] = state

    def get_user_state(self, user_id: int) -> Dict[str, Any]:
        """Получить состояние пользователя"""
        return self.user_states.get(user_id)

    def clear_user_state(self, user_id: int):
        """Очистить состояние пользователя"""
        if user_id in self.user_states:
            del self.user_states[user_id]

# Создаём экземпляр middleware
udar_middleware = UdarenieMiddleware()

# Регистрируем его в диспетчере
dp.middleware(udar_middleware)

file = open('Ударения.txt', encoding='utf-8')
words = file.readlines()
words = [word.rstrip() for word in words]
cor_otv = ['Правильно! Так держать 🥳', 'Всё верно!', 'Верный ответ!']
n = len(words)




# Обработчик команды /start
@dp.message_created(Command('start'))
async def start_handler(event: MessageCreated):
    await event.message.answer("Привет! 👋\nВ этом боте ты можешь подготовиться к ЕГЭ по русскому языку\nСписок комманд:\n/udar - ударения\n/kor - правописание гласных и согласных в корне\n/prist - правописание приставок\n/suf - правописание суффиксов\n/n - правописание Н и НН")
    



@dp.message_created(Command('udar'))
async def start_udar(event: MessageCreated, user_state: Dict[str, Any] = None):
    global n, words, cor_otv
    

    user_id = event.from_user.user_id

    # Проверяем, не находится ли пользователь уже в упражнении
    if user_state and user_state.get('in_exercise'):
        await event.message.answer("Вы уже выполняете упражнение. Завершите его командой «Завершить».")
        return


    # Выбираем случайное слово
    ind = random.randint(0, n - 1)
    mess = words[ind].lower()

    # Создаём состояние пользователя
    state_data = {
        'exercise': 'udar',
        'current_word_index': ind,
        'correct_count': 0,
        'negative_count': 0,
        
        'in_exercise': True
    }

    # Сохраняем состояние через middleware
    udar_middleware.set_user_state(user_id, state_data)

    # Отправляем приветственное сообщение
    await event.message.answer(
        "Ты начал упражнения по ударениям для ЕГЭ по русскому! "
        "Все слова пиши маленькими буквами, но только гласную, на которую падает ударение, пиши заглавной буквой.\n"
        "Чтобы завершить упражнение, напиши в чат «Завершить»."
    )
    await event.message.answer('---------------')
    await event.message.answer(f'Вот первое слово: {mess}')


#---------------------
# 1. Читаем файл
word_pairs = []
word_pairs_prist = []
word_pairs_suf = []
word_pairs_n = []
def load_word_pairs():
    global word_pairs
    with open('Корень.txt', 'r', encoding='utf-8') as f:
            word_pairs = [
                [line.strip().split(':', 1)[0].lower(),
                 line.strip().split(':', 1)[1]
            ] for line in f if line.strip()
        ]
def load_word_pairs_prist():
    global word_pairs_prist
    with open('Приставки.txt', 'r', encoding='utf-8') as f1:
            word_pairs_prist = [
                [line.strip().split(':', 1)[0].lower(),
                 line.strip().split(':', 1)[1]
            ] for line in f1 if line.strip()
        ]
def load_word_pairs_suf():
    global word_pairs_suf
    with open('Суффиксы.txt', 'r', encoding='utf-8') as f2:
            word_pairs_suf = [
                [line.strip().split(':', 1)[0].lower(),
                 line.strip().split(':', 1)[1]
            ] for line in f2 if line.strip()
        ]
def load_word_pairs_n():
    global word_pairs_n
    with open('Н и нн.txt', 'r', encoding='utf-8') as f3:
            word_pairs_n = [
                [line.strip().split(':', 1)[0].lower(),
                 line.strip().split(':', 1)[1]
            ] for line in f3 if line.strip()
        ]
load_word_pairs_n()
load_word_pairs_suf()
load_word_pairs()  
load_word_pairs_prist()
#-----------------------------------------------------------
@dp.message_created(Command('kor'))
async def start_kor(event: MessageCreated, user_state: Dict[str, Any] = None):
    global word_pairs, cor_otv

    # Выбираем случайную пару вопрос:ответ
    question, correct_answer = random.choice(word_pairs)
    user_id = event.from_user.user_id
    # Проверяем, не находится ли пользователь уже в упражнении
    if user_state and user_state.get('in_exercise'):
        await event.message.answer("Вы уже выполняете упражнение. Завершите его командой «Завершить».")
        return

    # Создаём состояние пользователя
    state_data = {
        'exercise': 'kor',
        'current_word_index': correct_answer,
        'correct_count': 0,
        'negative_count': 0,
        'in_exercise': True
    }

    # Сохраняем состояние через middleware
    udar_middleware.set_user_state(user_id, state_data)

    # Отправляем приветственное сообщение
    await event.message.answer(
        "Ты начал упражнения по правописанию в корне для ЕГЭ по русскому! "
        "Все слова пиши маленькими буквами, вставляя нужные буквы вместо пропусков.\n"
        "Чтобы завершить упражнение, напиши в чат «завершить»."
    )
    await event.message.answer('---------------')
    await event.message.answer(f'Вот первое слово: {question}')

#----
@dp.message_created(Command('prist'))
async def start_prist(event: MessageCreated, user_state: Dict[str, Any] = None):
    global word_pairs_prist, cor_otv
    # Выбираем случайную пару вопрос:ответ
    question, correct_answer = random.choice(word_pairs_prist)
    user_id = event.from_user.user_id
    # Проверяем, не находится ли пользователь уже в упражнении
    if user_state and user_state.get('in_exercise'):
        await event.message.answer("Вы уже выполняете упражнение. Завершите его командой «Завершить».")
        return

    # Создаём состояние пользователя
    state_data = {
        'exercise': 'prist',
        'current_word_index': correct_answer,
        'correct_count': 0,
        'negative_count': 0,
        'in_exercise': True
    }

    # Сохраняем состояние через middleware
    udar_middleware.set_user_state(user_id, state_data)

    # Отправляем приветственное сообщение
    await event.message.answer(
        "Ты начал упражнения по правописанию приставок для ЕГЭ по русскому! "
        "Все слова пиши маленькими буквами, вставляя нужные буквы вместо пропусков.\n"
        "Чтобы завершить упражнение, напиши в чат «завершить»."
    )
    await event.message.answer('---------------')
    await event.message.answer(f'Вот первое слово: {question}')

#----
@dp.message_created(Command('suf'))
async def start_suf(event: MessageCreated, user_state: Dict[str, Any] = None):
    global word_pairs_suf, cor_otv
    # Выбираем случайную пару вопрос:ответ
    question, correct_answer = random.choice(word_pairs_suf)
    user_id = event.from_user.user_id
    # Проверяем, не находится ли пользователь уже в упражнении
    if user_state and user_state.get('in_exercise'):
        await event.message.answer("Вы уже выполняете упражнение. Завершите его командой «Завершить».")
        return

    # Создаём состояние пользователя
    state_data = {
        'exercise': 'suf',
        'current_word_index': correct_answer,
        'correct_count': 0,
        'negative_count': 0,
        'in_exercise': True
    }

    # Сохраняем состояние через middleware
    udar_middleware.set_user_state(user_id, state_data)

    # Отправляем приветственное сообщение
    await event.message.answer(
        "Ты начал упражнения по правописанию суффиксов для ЕГЭ по русскому! "
        "Все слова пиши маленькими буквами, вставляя нужные буквы вместо пропусков.\n"
        "Чтобы завершить упражнение, напиши в чат «завершить»."
    )
    await event.message.answer('---------------')
    await event.message.answer(f'Вот первое слово: {question}')

#----
@dp.message_created(Command('n'))
async def start_nn(event: MessageCreated, user_state: Dict[str, Any] = None):
    global word_pairs_n, cor_otv
    # Выбираем случайную пару вопрос:ответ
    question, correct_answer = random.choice(word_pairs_n)
    user_id = event.from_user.user_id
    # Проверяем, не находится ли пользователь уже в упражнении
    if user_state and user_state.get('in_exercise'):
        await event.message.answer("Вы уже выполняете упражнение. Завершите его командой «Завершить».")
        return

    # Создаём состояние пользователя
    state_data = {
        'exercise': 'n',
        'current_word_index': correct_answer,
        'correct_count': 0,
        'negative_count': 0,
        'in_exercise': True
    }

    # Сохраняем состояние через middleware
    udar_middleware.set_user_state(user_id, state_data)

    # Отправляем приветственное сообщение
    await event.message.answer(
        "Привет, ты начал упражнения по правописанию Н и НН для ЕГЭ по русскому! "
        "Все слова пиши маленькими буквами, вставляя нужные буквы вместо пропусков.\n"
        "Чтобы завершить упражнение, напиши в чат «завершить»."
    )
    await event.message.answer('---------------')
    await event.message.answer(f'Вот первое слово: {question}')
@dp.message_created()
async def check_answer(event: MessageCreated, user_state: Dict[str, Any] = None):
    global word_pairs, cor_otv

    if not user_state or not user_state.get('in_exercise'):
        return  # Игнорируем, если пользователь не в упражнении

        # Получаем ID пользователя 
    user_id = event.from_user.user_id
    user_text = event.message.body.text.strip() if event.message.body else ''

        # Проверяем команду завершения
    if user_text.lower() == 'завершить':
        if user_state['correct_count'] != 0:
            procent = round((user_state['correct_count'] / (user_state['correct_count'] + user_state['negative_count']))*100)
        else:
            procent = 0
        await event.message.answer(f"Хорошо поработали! 👍\nКол-во правильных ответов: {user_state['correct_count']}\nКол-во неправильных ответов: {user_state['negative_count']}\nПроцент правильных ответов: {procent}%")
        udar_middleware.clear_user_state(user_id)
            
        return


        # Проверяем ответ
    answer = user_state['current_word_index']
    if user_text == answer:
            
        ind_cor = random.randint(0, 2)
        await event.message.answer(cor_otv[ind_cor])
            
        user_state['correct_count'] += 1
            
            
    else:

        user_state['negative_count'] += 1
        await event.message.answer(f'Ответ неправильный 😢\n\nПравильный ответ: {answer}')
            

        # Даём следующее слово
    if user_state['exercise'] == 'kor':
        question, correct_answer = random.choice(word_pairs)
    elif user_state['exercise'] == 'prist':
        question, correct_answer = random.choice(word_pairs_prist)
    elif user_state['exercise'] == 'suf':
        question, correct_answer = random.choice(word_pairs_suf)
    elif user_state['exercise'] == 'n':
        question, correct_answer = random.choice(word_pairs_n)
    elif user_state['exercise'] == 'udar':
        correct_answer = random.randint(0, n - 1)
        question = words[next_ind].lower()
    else:
        print('аааа')
        await event.message.answer("Произошла ошибка. Завершаем упражнение.")
        udar_middleware.clear_user_state(user_id)
        return
    user_state['current_word_index'] = correct_answer

        # Обновляем состояние в middleware
    udar_middleware.set_user_state(user_id, user_state)

    await event.message.answer('---------------')
    await event.message.answer(f'Следующее слово: {question}')

async def main():
    # Запуск бота в режиме polling
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
