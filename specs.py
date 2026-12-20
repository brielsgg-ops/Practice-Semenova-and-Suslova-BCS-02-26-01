"""Спецификации модуля аварийной диагностики скважины (Вариант Б).



Практическое занятие № 1. Выполнено в паре (N = 28 + 30 = 58).

"""



W_CRITICAL: float = 85.0

W_EMERGENCY: float = 98.0

DP_MIN_ACTIVE: float = 0.5

J_NORM_DEFAULT: float = 4.5 + 0.25 * ((28 + 30) % 12)  # 7.0





def validate_telemetry(q_liq: float, w_pct: float, p_res: float, p_bhp: float) -> bool:

    """Проверяет, что все 4 датчика находятся в допустимых физических границах.



    Args:

        q_liq (float): Дебит жидкости (0..1000 м3/сут).

        w_pct (float): Обводнённость (0..100%).

        p_res (float): Пластовое давление (5..60 МПа).

        p_bhp (float): Забойное давление (1..60 МПа).



    Returns:

        bool: True, если все показатели в норме, иначе False.

    """

    return (

        0.0 <= q_liq <= 1000.0

        and 0.0 <= w_pct <= 100.0

        and 5.0 <= p_res <= 60.0

        and 1.0 <= p_bhp <= 60.0

    )





def calc_hydraulics(q_liq: float, p_res: float, p_bhp: float) -> tuple[float, float]:

    """Считает депрессию dP = p_res - p_bhp и продуктивность J = q_liq / dP.



    Если dP <= 0, то J принимается равным 0.0 (защита от деления на ноль).



    Args:

        q_liq (float): Дебит жидкости, м3/сут.

        p_res (float): Пластовое давление, МПа.

        p_bhp (float): Забойное давление, МПа.



    Returns:

        tuple[float, float]: Пара чисел (dP, J).

    """

    drawdown = p_res - p_bhp

    if drawdown <= 0.0:

        return drawdown, 0.0

    return drawdown, q_liq / drawdown





def determine_status_code(

    drawdown: float,

    w_pct: float,

    prod_index: float,

    j_norm: float = J_NORM_DEFAULT,

) -> str:

    """Определяет код состояния скважины по приоритетной цепочке условий.



    Правило (с учётом правки Челленджа № 2):

        w_pct >= 98.0 -> 'CRITICAL_WATER'

        drawdown < 0.0 -> 'BLOWOUT'

        drawdown <= 0.5 -> 'IDLE'

        w_pct >= 85.0 -> 'WATERED'

        prod_index < j_norm -> 'CLOGGED'

        иначе -> 'NORMAL'



    Args:

        drawdown (float): Депрессия dP, МПа.

        w_pct (float): Обводнённость W, %.

        prod_index (float): Коэффициент продуктивности J.

        j_norm (float): Нормативный коэффициент J_norm.



    Returns:

        str: Код состояния ('CRITICAL_WATER', 'BLOWOUT', 'IDLE', 'WATERED', 'CLOGGED' или 'NORMAL').

    """

    if w_pct >= W_EMERGENCY:

        return "CRITICAL_WATER"

    if drawdown < 0.0:

        return "BLOWOUT"

    if drawdown <= DP_MIN_ACTIVE:

        return "IDLE"

    if w_pct >= W_CRITICAL:

        return "WATERED"

    if prod_index < j_norm:

        return "CLOGGED"

    return "NORMAL"





def route_dispatcher_action(status_code: str) -> str:

    """Переводит код состояния в текстовую команду диспетчеру через match-case.



    Args:

        status_code (str): Код состояния скважины.



    Returns:

        str: Текст команды для диспетчера.

    """

    match status_code:

        case "CRITICAL_WATER":

            return "Экстренно остановить скважину и уведомить главного инженера (обводнённость >= 98%)."

        case "BLOWOUT":

            return "Аварийное закрытие устья, проверить герметичность и датчики давления."

        case "IDLE":

            return "Скважина в простое: проверить режим работы и забойное оборудование."

        case "WATERED":

            return "Высокая обводнённость: запланировать отключение или геолого-техническое мероприятие."

        case "CLOGGED":

            return "Снижена продуктивность: проверить КНБК/фильтры и назначить ОПЗ."

        case "NORMAL":

            return "Режим штатный, продолжать мониторинг."

        case _:

            return "Неизвестный код состояния: требуется ручная проверка."





if __name__ == "__main__":

    print("ПРОВЕРКА СПЕЦИФИКАЦИЙ МОДУЛЯ (Вариант Б)")

    print("=" * 55)



    test_q_liq = 40 + 4 * ((28 + 30) % 20)

    test_w = 20 + 3 * ((28 + 30) % 28)

    test_p_res = 22.0 + 0.5 * ((28 + 30) % 15)

    test_p_bhp = 14.0 + 0.4 * ((28 + 30) % 18)



    is_valid = validate_telemetry(test_q_liq, test_w, test_p_res, test_p_bhp)

    dp, j_prod = calc_hydraulics(test_q_liq, test_p_res, test_p_bhp)

    code = determine_status_code(dp, test_w, j_prod, J_NORM_DEFAULT)

    action = route_dispatcher_action(code)



    print(

        f"Вход: Qж={test_q_liq}, W={test_w}%, Pпл={test_p_res}, Pзаб={test_p_bhp}, "

        f"J_norm={J_NORM_DEFAULT} (valid={is_valid})"

    )

    print(f"Расчёт: dP={dp:.2f} МПа, J={j_prod:.2f} -> Код: {code}")

    print(f"Команда диспетчеру: {action}")

    print("-" * 55)

    print("Прогноз аналитика: dP=12.90, J=8.68, Код=NORMAL")

    print(f"Факт программы:    dP={dp:.2f}, J={j_prod:.2f}, Код={code}")



    # Проверка экстренного условия из Челленджа № 2

    crit_code = determine_status_code(dp, 98.5, j_prod, J_NORM_DEFAULT)

    print(f"Тест W=98.5%: Код={crit_code} -> {route_dispatcher_action(crit_code)}")



    print("\nСправка по calc_hydraulics:")

    help(calc_hydraulics)