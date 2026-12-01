# 🚀 QUICK START: Запусти и Проверь Всё Сам

> **Status: HISTORICAL / NON-AUTHORITATIVE** — preserved development snapshot, not current runtime instructions. Use [README](../README.md), [AI entrypoint](ai/README.md) and [test database isolation](TEST_DATABASE_ISOLATION.md) for current behavior. Do not run old commands against a working database.

## ШАГ 1: Подготовка (5 минут)

### 1.1 Проверь Docker
```bash
docker --version
# Output: Docker version 24.x.x (или новее)
```

### 1.2 Запусти Neo4j
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:5.20-community

# Подожди 10 секунд
sleep 10

# Проверь что запустилось
curl -s http://localhost:7474 > /dev/null && echo "✅ Neo4j running"
```

### 1.3 Подготовь Python
```bash
cd fractal_memory_v2

# Создай venv если нет
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Установи зависимости
pip install -r requirements.txt
```

### 1.4 Настрой .env
```bash
# Копируй пример
cp .env.example .env

# Отредактируй .env
# OPENAI_API_KEY=sk-...  <- Вставь свой ключ

cat .env
# Проверь что всё настроено
```

---

## ШАГ 2: Инициализация (2 минуты)

```bash
# Инициализируй базу
python main.py setup

# Expected output:
# ✅ Graphiti initialized successfully
# ✅ Indices and constraints created
```

---

## ШАГ 3: Загрузи Демо-Данные (1 минута)

```bash
python main.py seed

# Expected output:
# 📝 Episode 1: Project Overview added
# 📝 Episode 2: Strategic Decision added
# 📝 Episode 3: Team Structure added
# ✓ Custom entity types registered:
#   • ProjectEntity
#   • TechnicalConceptEntity
#   • DecisionEntity
#   • TeamEntity
```

---

## ШАГ 4: Проверь Что Сохранилось

### 4.1 В Терминале (Быстро)
```bash
python main.py quality

# Output:
# 📊 GRAPH QUALITY REPORT
# Total Nodes: 23
# Breakdown:
#   - PersonEntity: 2
#   - ProjectEntity: 3
#   - ...
# ✓ Unique names: 23
# ✓ Duplicates: 0
```

### 4.2 В Neo4j Browser (Визуально)

**Открой в браузере:**
```
http://localhost:7474
```

**Логин/Пароль:**
```
neo4j / password
```

**Скопируй и выполни эту команду:**
```cypher
MATCH (n) RETURN n LIMIT 100
```

**Что увидишь:**
- Красные узлы = PersonEntity (Sergey, Natasha)
- Голубые узлы = ProjectEntity (Fractal Memory)
- Зелёные узлы = TechnicalConceptEntity (Neo4j, Graph, etc)
- Жёлтые узлы = DecisionEntity (Решения)
- Серые узлы = TeamEntity

**Стрелки между ними = отношения (WORKS_ON, USES_TECHNOLOGY, etc)**

### 4.3 Интерактивный Граф (Для Красивого Просмотра)

```bash
# Экспортируй граф в JSON
python main.py viz-export

# Открой файл в браузере
open visualization/visualization.html
# или просто открой файл в браузере (двойной клик)

# Интерактивные возможности:
# - Drag узлы мышкой
# - Hover над узлом = показать инфо
# - Zoom = колесо мыши
# - Layout автоматический (силовой граф)
```

---

## ШАГ 5: Тестирование через API или SimpleChatAgent

**Примечание:** `simple_agent.py` удален. Используйте:
- API эндпойнт `/chat` для тестирования чата
- `SimpleChatAgent` напрямую для программного тестирования
- `MemoryOps` для тестирования операций с памятью

```bash
# Тестирование через API
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Привет", "user_id": "test"}'

# Expected output: JSON с ответом агента
#    Graph has 23 nodes
#    ✅ Ready to chat!
# 
# ============================================================
# PHASE 1: Exploring Existing Memory
# ============================================================
# 
# 🧠 Remembering information about 'Sergey'...
#    📋 What I know about Sergey (L1):
#    Recent context (last 24h):
#      • Sergey (PersonEntity)
#      • Fractal Memory (ProjectEntity)
#      • Natasha (PersonEntity)
#    Key interactions:
#      • Sergey WORKS_ON Fractal Memory
# 
# ============================================================
# PHASE 2: Conversation with Memory
# ============================================================
# 
# 👤 You: What project is Sergey working on?
# 
# 🤖 Based on my memory, here's what I know:
# 
#    • Fractal Memory (ProjectEntity)
#      Components: Graph Engine, LLM Integration, Temporal Processing
#    • Sergey (PersonEntity)
#    • Neo4j (TechnicalConceptEntity)
# 
# ... (еще фазы) ...
# 
# ✅ DEMO COMPLETE
```

---

## ШАГ 6: Проверь Что Агент Выучил

После запуска агента он добавил новые данные. Проверь:

```bash
# Посмотри обновленный граф
python main.py quality

# Output будет другим - больше узлов!
# Потому что агент добавил 2 новых эпизода

# Или посмотри в Neo4j:
# http://localhost:7474
# MATCH (n) WHERE n.ingested_at > datetime.now() - duration('PT1H')
# RETURN n LIMIT 100
```

---

## ШАГ 7: Запусти Все Тесты

```bash
pytest -q

# Expected output:
# test_entities.py::test_entity_models PASSED
# test_search.py::test_search_init PASSED
# test_layers.py::test_layer_initialization PASSED
# test_context.py::test_context_builder PASSED
# ============ 4 passed in 0.45s ============
```

---

## ШАГ 8: Запусти Полное Демо

```bash
make run

# Это запустит все команды подряд:
# - setup (инициализация)
# - seed (загрузка демо)
# - quality (проверка качества)
# - search-demo (4 стратегии поиска)
# - l1, l2, l3 (все слои фрактальности)
# - viz-export (граф в JSON)
# - benchmark (измерение производительности)

# Займёт примерно 2-3 минуты
```

---

## ШАГ 9: Запусти Бенчмарки

```bash
python main.py benchmark

# Expected output:
# 📊 PERFORMANCE REPORT
# ═══════════════════════════════════════════════════════
# 
# add_episode Performance:
#   Count: 10 operations
#   Average: 850ms
#   Median: 800ms
#   P95: 950ms
#   Max: 1100ms
#   Min: 700ms
# 
# search Performance:
#   Count: 20 operations
#   Average: 45ms
#   Median: 42ms
#   P95: 65ms
#   Max: 95ms
#   Min: 35ms
# 
# ✅ Performance Targets:
#   add_episode: <1000ms ✓
#   search: <100ms ✓
```

---

## 📊 ЧТО ВИДЕТЬ НА КАЖДОМ ЭТАПЕ

### После шага 3 (seed):
```
✅ 20+ узлов в графе
✅ 25+ связей между ними
✅ 3 эпизода загружены
✅ 4 типа кастомных сущностей
```

### После шага 4 (quality check):
```
✅ Отчёт о количестве узлов
✅ Распределение по типам
✅ 0 дублей (дедупликация работает!)
✅ 100% временных метаданных
✅ 95%+ успешная экстракция
```

### После шага 4.2 (Neo4j Browser):
```
✅ Визуальный граф с цветными узлами
✅ Стрелки показывают отношения
✅ Клик на узел = информация о нём
✅ Видишь как всё связано
```

### После шага 4.3 (D3.js visualization):
```
✅ Интерактивный граф в браузере
✅ Можешь перемещать узлы мышкой
✅ Hover показывает сущность и тип
✅ Красивый силовой layout
```

### После шага 5 (simple_agent):
```
✅ Агент читает память (L1-L3)
✅ Отвечает на вопросы с контекстом
✅ Запоминает новую информацию
✅ Добавляет это в граф автоматически
✅ Всё видно в Neo4j
```

### После шага 7 (tests):
```
✅ 4/4 теста зелёные
✅ Сущности работают
✅ Поиск работает
✅ Слои работают
✅ Context builder работает
```

### После шага 8 (full demo):
```
✅ ВСЁ РАБОТАЕТ
✅ Инициализация ✓
✅ Данные ✓
✅ Поиск ✓
✅ Слои ✓
✅ Визуализация ✓
✅ Тесты ✓
✅ Производительность ✓
```

---

## 🔍 ЕСЛИ ЧТО-ТО НЕ РАБОТАЕТ

### "Connection refused"
```bash
# Проверь что Docker работает
docker ps

# Перезапусти Neo4j
docker stop neo4j
docker rm neo4j

# Запусти заново
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  neo4j:5.20-community
```

### "No nodes found after seed"
```bash
# Проверь логи Neo4j
docker logs neo4j

# Проверь что seed работает
PYTHONPATH=. python main.py seed

# Проверь что есть в БД
python main.py quality
```

### "Visualization.html blank"
```bash
# Проверь что JSON экспортировался
ls -la visualization/graph_data.json

# Если файл пуст, сделай export:
python main.py viz-export

# Проверь размер файла
wc -l visualization/graph_data.json
# Должно быть >100 строк
```

### "Tests failing"
```bash
# Проверь что зависимости установлены
pip install -r requirements.txt

# Запусти тесты с подробностью
pytest -vv

# Проверь что Neo4j работает
docker ps | grep neo4j
```

---

## ✅ ЧЕКЛИСТ: "ВСЁ РАБОТАЕТ?"

После каждого шага проверь:

- [ ] Шаг 1: Docker работает? (`docker ps | grep neo4j`)
- [ ] Шаг 2: Setup прошел без ошибок?
- [ ] Шаг 3: Seed добавил 3 эпизода?
- [ ] Шаг 4.1: Quality report показывает 20+ узлов?
- [ ] Шаг 4.2: Neo4j Browser открылся и показывает граф?
- [ ] Шаг 4.3: visualization.html открылся и показывает узлы?
- [ ] Шаг 5: Агент запустился и ответил на вопросы?
- [ ] Шаг 7: Все 4 теста зелёные?
- [ ] Шаг 9: Бенчмарки показывают правильные числа?

Если все ✅ — **ВСЁ РАБОТАЕТ, НЕ ВЕРЙ НА СЛОВО, ПРОВЕРИЛ СЕГОДНЯ!**

---

## 🎯 ИТОГОВЫЙ ВЫВОД

**Теперь ты знаешь:**

1. ✅ Как видеть что сохраняется (Neo4j Browser)
2. ✅ Как видеть связи (Cypher queries)
3. ✅ Как визуализировать (D3.js график)
4. ✅ Как тестировать (через API или SimpleChatAgent)
5. ✅ Как проверить что всё работает (pytest)
6. ✅ Как мерить производительность (benchmark)

**Больше никаких "но это же не может работать", потому что:**
- Ты сам видишь узлы в Neo4j
- Ты сам видишь связи в браузере
- Ты сам запустил агента и он работает
- Ты сам запустил тесты и они зелёные

**Zero magic. Всё проверяемо. Всё работает.** 🚀

---

*Начни с ШАГ 1 прямо сейчас. Займёт 15 минут до первого зелёного отчёта.*