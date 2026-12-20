# travel-deep-search

Скилл Claude для глубокого подбора отелей и перелётов: многоисточниковый поиск, проверка фактов по уровням источников, стоп-факторы пляжа, слепой опросник для семьи, оценка перелётов в рублях со штрафами.

## Установка в claude.ai

1. Скачать [dist/travel-deep-search.zip](https://github.com/mikhailsharov-arch/travel-deep-search/raw/main/dist/travel-deep-search.zip).
2. claude.ai → Customize → Skills → загрузить архив. В настройках должно быть включено «Code execution and file creation».

Скрипты в облаке claude.ai могут не достучаться до mcp.botclaw.ru и сайтов отелей; правила скилла работают и без них.

## Установка (Claude Code на Mac)

```bash
git clone <этот репозиторий> ~/.claude/skills/travel-deep-search-src
ln -s ~/.claude/skills/travel-deep-search-src/travel-deep-search ~/.claude/skills/travel-deep-search
python3 -m pip install --user playwright    # для engine_reader
# браузер: установленный Google Chrome подхватывается сам; иначе python3 -m playwright install chromium
```


## Состав

| Путь | Что это | Источник |
|---|---|---|
| `travel-deep-search/SKILL.md` | правила и процесс поиска | собран на опыте реального семейного подбора |
| `travel-deep-search/scripts/travel_search.py` | Aviasales, Level.Travel, Travelata, Tutu, экскурсии через mcp.botclaw.ru | [MissiaL/travel-search-skill](https://github.com/MissiaL/travel-search-skill) v2.7.0, MIT, без изменений |
| `travel-deep-search/scripts/engine_reader/` | чтение цены с сайта отеля в браузере без окна | [kirvahe/hotel-skill](https://github.com/kirvahe/hotel-skill), MIT, доработан |
| `travel-deep-search/references/travel_search-usage.md` | параметры travel_search | MissiaL, MIT |

### Что изменено в engine_reader
- Валюты: `--currency EUR|USD|THB|SGD|RUB` (в оригинале только EUR). Запись содержит `price` и `currency`; `price_eur` только для EUR.
- Русский язык: фразы «нет свободных номеров», «за ночь», «итого», месяцы.
- Пробел как разделитель тысяч (`262 300 ₽`).
- Если браузер Playwright не скачан, запускается установленный Google Chrome.
- Тесты оригинала проходят все (58) и добавлены 5 тестов на валюты и русские страницы: `python3 -m pytest travel-deep-search/scripts/engine_reader/tests`.

## Ограничения
- travel_search отправляет параметры поиска (без имён) на сторонний сервер; ссылки в ответах партнёрские. Авиацены из кэша за 48 часов.
- engine_reader не проверен вживую на сайтах отелей Таиланда: облачная среда, где он собран, не пускает на сайты отелей. Первый живой прогон нужен на Mac.
- В `engines.json` только европейские движки из оригинала. Движок добавляется после живой проверки.
