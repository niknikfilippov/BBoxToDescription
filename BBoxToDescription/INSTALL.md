# BBoxToDescription для Autodesk Fusion

Команда **BBox → Description** записывает габариты компонентов по осям X, Y и Z в поле `Description`. Размеры указываются в миллиметрах с точностью до 0,1 мм. При нескольких вхождениях одного компонента используются габариты последнего вхождения по порядку обхода сборки.

## Установка

1. Скачайте `BBoxToDescription-1.0.0.zip` со страницы выпуска и распакуйте папку `BBoxToDescription` в постоянное место.
2. В Fusion откройте **Utilities → Scripts and Add-Ins → + → Script or add-in from device**. Выберите распакованную папку.
3. Выберите **BBoxToDescription** и нажмите **Run**. Команда появится на панели **Design → Solid → Modify**. Автозапуск по умолчанию выключен.

[Инструкция Autodesk по подключению аддинов](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/WritingDebugging_UM.htm)

## Использование

Откройте сборку и запустите **BBox → Description**. Команда заменит прежнее содержимое `Description` у обновляемых компонентов и покажет список строк, запись которых не удалось подтвердить. Внешние ссылки пропускаются.

Fusion может блокировать запись `Description` у компонентов с общим артикулом. Аддин сохраняет `Part Number` без изменений.

Работу кнопки и запись `Description` проверили в Autodesk Fusion на macOS. Для этой версии проверка на Windows остаётся открытой.
