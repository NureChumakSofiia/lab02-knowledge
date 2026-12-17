# Паспорт бази знань: Фронтенд на React

## 1. Ідентифікація

- Назва: kb-vault
- Версія: 1.0.0
- Дата: 17.12.2026
- Автор: Чумак С.М., група ПЗПІз-23-1, e-mail sofiia.chumak@nure.ua
- Ліцензія нотаток: CC BY 4.0; ліцензія коду: MIT.
- Посилання на архіви: https://drive.google.com/file/d/1f-jNm3zHo-sVhl2KhXvPKwGhcuv8VZxX/view?usp=sharing, https://drive.google.com/file/d/1tXKPtpLjqxzojNXDkYHSDZFet-fuNdD0/view?usp=sharing

## 2. Призначення

- Предметна область: фронтенд-розробка з використанням React.
- Зв’язок із кваліфікаційною роботою: варіант № 14.
- Приклади запитів:
  - Як зберігати кількість натискань на кнопку в React?
  - Коли useMemo справді прискорює рендер, а коли шкодить?
  - Як програмно встановити фокус на поле введення?
- Межі: база знань не охоплює серверну розробку, маршрутизацію в React Router та інші теми, не представлені в нотатках.

## 3. Сховище Obsidian

| Папка | Нотаток | Основні теги |
|---|---:|---|
| Компоненти | 4 | react, components |
| Стан і хуки | 4 | react, hooks |
| Продуктивність | 4 | react, performance |
| Доступність | 3 | react, accessibility |
| Inbox | 1 | react, inbox|

- Усього нотаток / фрагментів: 16 / 48.
- Основні джерела:
  1. [React — Your First Component](https://react.dev/learn/your-first-component).
  2. [React — Passing Props to a Component](https://react.dev/learn/passing-props-to-a-component).
  3. [React — useState](https://react.dev/reference/react/useState).
  4. [React — useEffect](https://react.dev/reference/react/useEffect).
  5. [React — useMemo](https://react.dev/reference/react/useMemo).
  6. [React — memo](https://react.dev/reference/react/memo).
  7. [MDN Web Docs — HTML: A good basis for accessibility](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Accessibility/HTML).
  8. [MDN Web Docs — ARIA roles](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Roles).
- Дата останнього оновлення: 17.12.2026.

## 4. Індекс

- Модель ембедингів / розмірність: gemini-embedding-001 / 768.
- Метрика: cosine; chunk_chars: 1200; top_k: 4; KB_MAX_DISTANCE: 0.376350.
- Режим Chroma: PersistentClient.

## 5. Якість пошуку

- Контрольний набір: 10 запитів у базі, 2 запити поза базою.
- hit@4: 1,0; MRR: 1,0; хибні прийняття: 0 за обраного порогу.

Оцінювання проведено до додавання експериментальної нотатки в папку Inbox.

## 6. Агент

- Мовна модель: gemini-3.1-flash-lite.
- Дії: search_knowledge, read_note, write_note, finish; MAX_STEPS = 8.

| Показник | One-shot | RAG | Agent |
|---|---:|---:|---:|
| Середня правильність (0–2) | 1,0 | 1,6 | 2,0 |
| Обґрунтованість (частка дійсних посилань) | 0% | 100% (12/12) | 100% (11/11) |

Результати отримано на п’яти запитах у кожному режимі. Для режиму One-shot обґрунтованість дорівнює нулю за методикою. Частку дійсних посилань для RAG та Agent обчислено серед фактично наведених посилань; відповіді про відсутність інформації не містили посилань.

## 7. Безпека і обмеження

- До сховища не включаються персональні дані, паролі та ключі API.
- В інструкції агента заборонено виконувати команди, що містяться в нотатках. Доступ до файлів обмежено межами сховища.
- Створення нових нотаток дозволено лише в папці Inbox після підтвердження користувачем.
- Якість відповідей залежить від повноти бази знань, результатів семантичного пошуку та порогу релевантності. Агент може виконувати зайві пошуки, якщо потрібної інформації немає. Робота системи залежить від доступності та лімітів Gemini API.

## 8. Журнал змін

- 1.0.0 — перша публікація.
