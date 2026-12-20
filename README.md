# Практическое занятие № 1 — Вариант Б: Аварийная диагностика скважины

- **Пара:** N = 28 + 30 = 58
- **Индивидуальные параметры:** Qж = 112.0 м³/сут, W = 26.0%, Pпл = 28.5 МПа, Pзаб = 15.6 МПа, J_norm = 7.0

## Таблица требований

| Элемент задачи | Описание из текста заказчика | Ограничения / Формула |
| :--- | :--- | :--- |
| Входные данные | Показания 4 датчиков: Qж, W, Pпл, Pзаб | Qж: 0..1000 м³/сут; W: 0..100%; Pпл: 5..60 МПа; Pзаб: 1..60 МПа |
| Гидравлика | Депрессия и продуктивность скважины | dP = Pпл - Pзаб; при dP <= 0 -> J = 0.0, иначе J = Qж / dP |
| Код состояния | Приоритетная диагностика (с правкой Челленджа № 2) | W >= 98% -> CRITICAL_WATER; dP < 0 -> BLOWOUT; dP <= 0.5 -> IDLE; W >= 85% -> WATERED; J < J_norm -> CLOGGED; иначе -> NORMAL |
| Команда диспетчеру | Маршрутизация кода через `match-case` | Текстовая директива по коду состояния |

## Блок-схема алгоритма

```mermaid
flowchart TD
    Start([Вход: Qж, W, Pпл, Pзаб]) --> Validate{Данные в допустимых\nграницах?}
    Validate -- Нет --> Err[/Ошибка телеметрии/]
    Err --> Start
    Validate -- Да --> CalcDP[Депрессия: dP = Pпл - Pзаб]
    CalcDP --> CheckDP{dP > 0?}
    CheckDP -- Да --> CalcJ[Продуктивность: J = Qж / dP]
    CheckDP -- Нет --> SetJZero[J = 0.0]
    CalcJ --> Diag0{W >= 98%?}
    SetJZero --> Diag0
    Diag0 -- Да --> CodeCrit[Код: CRITICAL_WATER]
    Diag0 -- Нет --> Diag1{dP < 0?}
    Diag1 -- Да --> CodeBlow[Код: BLOWOUT]
    Diag1 -- Нет --> Diag2{dP <= 0.5?}
    Diag2 -- Да --> CodeIdle[Код: IDLE]
    Diag2 -- Нет --> Diag3{W >= 85%?}
    Diag3 -- Да --> CodeWat[Код: WATERED]
    Diag3 -- Нет --> Diag4{J < J_norm?}
    Diag4 -- Да --> CodeClog[Код: CLOGGED]
    Diag4 -- Нет --> CodeNorm[Код: NORMAL]
    CodeCrit --> Route[match-case: команда диспетчеру]
    CodeBlow --> Route
    CodeIdle --> Route
    CodeWat --> Route
    CodeClog --> Route
    CodeNorm --> Route
    Route --> End([Вывод кода и директивы])
