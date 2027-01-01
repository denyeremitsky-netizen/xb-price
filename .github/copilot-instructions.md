# Инструкции для GitHub Copilot

## О проекте
Веб-каталог и трекер цен на игры Xbox. Данные автоматически обновляются через GitHub Actions и отображаются на статическом фронтенде (`index.html`).

## Структура репозитория
- `discover_games.py` — сбор и пополнение каталога `games.json` (до 1500 базовых игр + издания и до 800 DLC; источники: Game Pass SIGL, xbox.com, Autosuggest).
- `update_prices.py` — обновление цен по регионам (`PL`, `TR`, `KR`, `JP`, `UA`), обложек, состава бандлов (`includes` / `includedIn`) и `history.json`.
- `index.html` — статический фронтенд (поиск, фильтры, сортировка, выбор изданий, модальное окно, локализация `ru` / `ua` / `en`).
- `.github/workflows/update.yml` — автоматический запуск скриптов по расписанию и вручную.
- `games.json`, `prices.json`, `history.json` — сгенерированные файлы данных.

## Строгие ограничения
1. **Не редактируй вручную** `games.json`, `prices.json` и `history.json`, если это не запрошено явно.
2. Меняй только те файлы, которые напрямую относятся к поставленной задаче.
3. Не возвращай на фронтенд (`index.html`) логику предзаказов и дат релиза (`preorder`, `releaseDate`, `preorderBadge`, `releaseDateLabel`, `ICON_CALENDAR`, `formatReleaseDate`, `modalReleaseDateHint`).
4. В `index.html` сохраняй пропуск позиций без цен (`Object.keys(prices).length === 0`) и поддержку всех трёх языков (`ru`, `ua`, `en`).
5. В `.github/workflows/update.yml`:
   - сохраняй актуальные версии экшенов (`actions/checkout@v5`, `actions/setup-python@v6`, Python `3.11`);
   - не убирай `if: always()` и `git pull --rebase --autostash` в шаге сохранения прогресса.

## Стиль и проверки перед завершением
- **Python (`discover_games.py`, `update_prices.py`):** по возможности используй стандартную библиотеку без добавления новых зависимостей, если это не оговорено в задаче. Проверяй синтаксис (`python -m py_compile discover_games.py update_prices.py`).
- **Frontend (`index.html`):** сохраняй существующий дизайн и адаптивность под мобильные устройства. Не ломай загрузку JSON, поиск, фильтры, сортировку и переключение изданий. Проверяй корректность встроенного JavaScript.
- В ответе или описании Pull Request кратко перечисляй, какие файлы и что именно было изменено.
