# Подготовка выпуска

## Номер версии

Изменить `VERSION` и добавить раздел в `CHANGELOG.md`. Номер должен быть одинаковым для полного, русского и английского архивов.

## Проверка

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_skill.py . --strict
python3 scripts/build_release.py --output-dir dist
```

Сборщик создаёт архивы и файлы `.sha256`. Повторная сборка неизменного дерева должна давать одинаковую контрольную сумму.

## Тег

```bash
git tag -a v1.0.1 -m "Исправить проверку GitHub Actions"
git push origin v1.0.1
```

Тег запускает GitHub Actions, который проверяет репозиторий и сохраняет архивы как артефакты. Создание публичного GitHub Release остаётся явным действием владельца.
