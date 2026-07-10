# Разработка

## Окружение

Требуется Python 3.10 или новее.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
```

## Цикл изменения

1. Добавить или обновить сценарий поведения.
2. Для служебного кода сначала получить падающий тест.
3. Изменить русскую редакцию.
4. Синхронизировать смысл в английской редакции.
5. Запустить тесты, строгую проверку и пробную сборку.
6. Просмотреть diff по корректности, ясности, безопасности и совместимости.

## Команды

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_skill.py . --strict
python3 scripts/build_release.py --output-dir dist
```

Валидатор Codex запускается отдельно для каждого устанавливаемого каталога:

```bash
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/dotnet-mentor
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/dotnet-mentor-en
```

## Обновление ресурсов

Текущие версии .NET, бесплатность курсов, тарифы и возможности внешних сервисов не фиксировать навсегда. Проверять официальный источник в сеансе, где даётся рекомендация.
