# Система txt-001 (записано до разметки)

- Репозиторий: f24margo/normos-host, ветка feature/layered-inspector
- Коммит: 80e6a92d3af3e9b91df2014246ad85f4a4e2c327
- Зависимость normos-lab-demo: 1846494
- Функция: hostui/services/markup.analyze_document_pipeline (правила, без языковой модели)
- Словари и карточки берутся из packages/msu_ua самого Host.
- После прочтения выборки правила разбора не менялись под эти нормы.

## Базовая линия

- Модель: gemini-3.8-flash, параметры генерации по умолчанию, ответ в JSON.
- Промпт и код: `scripts/run_baseline.py`; инструкция берётся из `annotation_form.md`, та же, что у людей.
- Один прогон после тега; ответы сохраняются без правок.
