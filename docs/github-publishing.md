# Первая публикация на GitHub

## Новый репозиторий

```bash
git init -b main
git add .
git commit -m "Опубликовать первый выпуск dotnet-mentor"
gh repo create dotnet-mentor --public --source . --remote origin --push
```

Перед внешней публикацией проверить, под какой учётной записью выполнен `gh auth status`, и просмотреть `git status`, `git diff --cached` и список файлов.

## Защита ветки

После первого запуска GitHub Actions можно включить защиту `main`: запрет force push, обязательный успешный процесс `Validate`, review для внешних изменений.

## Выпуск

После проверки основной ветки создать аннотированный тег по инструкции [release.md](release.md). Не публиковать архивы, которые не прошли локальную и удалённую проверку.
