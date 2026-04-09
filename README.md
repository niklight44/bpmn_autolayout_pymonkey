# PythonMonkey + bundled bpmn-auto-layout MVP (Windows fix)

Этот вариант делает две вещи:

1. Бандлит `bpmn-auto-layout` в один `CommonJS`-файл через `esbuild`.
2. На Windows ищет `npm.cmd`, а не только `npm`, чтобы `subprocess` мог реально запустить сборку из Python.

## Почему предыдущая версия падала

Предыдущий шаг уже дошёл до bundle-режима, но сборка запускалась через `subprocess.run(["npm", ...])`.
На Windows это часто ломается с `WinError 2`, потому что для запуска нужен именно `npm.cmd`.

## Что внутри

- `main.py` — запускает autolayout через уже собранный bundle
- `build_bundle.cjs` — собирает `vendor/bpmn-auto-layout.bundle.cjs`
- `debug_env.py` — показывает, видны ли `npm.cmd`, `npm`, `pythonmonkey`, bundle и т.д.
- `example.bpmn` — тестовый BPMN
- `run.bat` / `run.sh` — быстрый запуск

## Быстрый запуск на Windows

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
npm install
npm run build:bundle
python .\main.py
```

или просто:

```powershell
run.bat
```

## Ожидаемый результат

После успешного запуска появится файл:

```text
output/layouted_from_pythonmonkey.bpmn
```

## Если снова упадёт

Тогда точка отказа уже почти наверняка будет не в поиске `npm` и не во вложенных `require`, а в совместимости самого PythonMonkey runtime с кодом после bundling.
