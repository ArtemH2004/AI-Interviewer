# Qwen

Тестов: 2; ошибок: 0; пропущено: 0; время: 55.2 с

## test_blank_question_is_rejected (test_qwen.QwenIntegrationTests.test_blank_question_is_rejected)

Результат: OK


## test_real_model_generates_answer (test_qwen.QwenIntegrationTests.test_real_model_generates_answer)

Результат: OK

Модель: `qwen3:1.7b`

### Вопрос: Чем список отличается от кортежа в Python?

В Python список и кортеж отличаются тем, что список изменяем (mutable), а кортеж — неизменяем (immutable).

Пример:
Список:
```python
my_list = [1, 2, 3]
my_list[0] = 10  # Изменяется
```

Кортеж:
```python
my_tuple = (1, 2, 3)
my_tuple[0] = 10  # Ошибка! Не возможно
```

### Вопрос: Что такое индекс в базе данных и когда он замедляет работу?

Индекс в базе данных — это структура, которая ускоряет поиск данных. Он создается на колонке или колонках таблицы и позволяет быстрее находить информацию по определенным критериям. Индексы уменьшают время выполнения операций выборки, но они также увеличивают время вставки и удаления данных, так как требуют дополнительной памяти и времени.

Пример: Если вы часто выполняете поиски по столбцу "имя" в таблице пользователей, создание индекса на этом столбце ускорит эти операции.

Однако, если индекс становится слишком большим или если данные редко используются, он может замедлить работу базы данных.

### Вопрос: What is the difference between a process and a thread?

The difference between a **process** and a **thread** lies in their scope and level of abstraction:

- **Process**:
  A process is an instance of a program in execution. It includes the program's code, data, and system resources. A process is a separate entity from other processes, and it can contain multiple threads.

- **Thread**:
  A thread is a lightweight subset of a process. It is a sequence of instructions that can be executed within a process. Threads share the same memory space as the process, allowing for efficient communication and resource sharing.

**Example**:
If you have a program that runs multiple tasks (like sorting and searching), each task can be a separate thread of the same process. The process is the overall program, and the threads are the individual tasks.

### Вопрос: Explain REST API in simple terms.

REST API refers to an application programming interface (API) that uses the Representational State Transfer (REST) architectural style. It is based on standard HTTP methods (GET, POST, PUT, DELETE) and follows a stateless design, where each request from a client to a server contains all the information needed to understand and process the request.

**Example:**
A user wants to retrieve a user's profile. The server uses the GET method, and the URL specifies the user's ID. The server returns the user's data in the response, and the client does not need to maintain any session state.

**Note:** The candidate's response should be concise, accurate, and based on the information provided. If additional details are missing, they should be acknowledged.


