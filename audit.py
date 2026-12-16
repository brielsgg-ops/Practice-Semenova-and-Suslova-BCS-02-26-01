"""ПР № 4 (Вариант Б): энергоаудит, сортировка вставками, k*sigma, бинарный поиск и CLI-меню."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from loader import FLOOR_ID, KNOWN_ROOMS, N, load_meters

Record = dict[str, Any]

# Нормативы (формулы Раздела 4.1)
POWER_MAX: float = 6.0 + 0.5 * (N % 8)
WATER_MAX: float = 40.0 + 5.0 * (N % 6)
TEMP_MIN: float = 18.0
TEMP_MAX: float = 25.0 + float(N % 4)

# Дополнительный коэффициент Варианта Б (Раздел 4.2)
K_SIGMA: float = 2.5 + 0.5 * (N % 2)


def median(values: list[float]) -> float:
    """Медиана числового ряда без изменения исходного списка."""
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def insertion_sort(
    items: list[Any],
    key: Callable[[Any], Any] | None = None,
    reverse: bool = False,
) -> list[Any]:
    """Собственная сортировка вставками (возвращает новый список)."""
    arr = list(items)
    key_fn = key if key is not None else (lambda x: x)

    for i in range(1, len(arr)):
        current = arr[i]
        j = i - 1
        if reverse:
            while j >= 0 and key_fn(arr[j]) < key_fn(current):
                arr[j + 1] = arr[j]
                j -= 1
        else:
            while j >= 0 and key_fn(arr[j]) > key_fn(current):
                arr[j + 1] = arr[j]
                j -= 1
        arr[j + 1] = current
    return arr


def binary_search_room(sorted_rooms: list[str], target: str) -> int:
    """Бинарный поиск аудитории в отсортированном списке. Возвращает индекс или -1."""
    low, high = 0, len(sorted_rooms) - 1
    while low <= high:
        mid = (low + high) // 2
        if sorted_rooms[mid] == target:
            return mid
        if sorted_rooms[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def find_violations(records: list[Record]) -> list[Record]:
    """Проверяет каждую запись по нормативам света, воды и температуры."""
    violations: list[Record] = []
    for rec in records:
        if rec["power_kwh"] > POWER_MAX:
            violations.append({**rec, "type": "СВЕТ_ПЕРЕРАСХОД", "val": rec["power_kwh"]})
        if rec["water_l"] > WATER_MAX:
            violations.append({**rec, "type": "ВОДА_ПРОТЕЧКА", "val": rec["water_l"]})
        if not (TEMP_MIN <= rec["temp_c"] <= TEMP_MAX):
            violations.append({**rec, "type": "ТЕМП_НАРУШЕНИЕ", "val": rec["temp_c"]})
    return violations


def detect_sigma_outliers(records: list[Record]) -> list[Record]:
    """Поиск статистических выбросов по правилу |x - mean| > K_SIGMA * sigma.

    Mean и sigma считаются отдельно по каждой аудитории по показанию power_kwh.
    """
    by_room: dict[str, list[Record]] = {}
    for rec in records:
        by_room.setdefault(rec["room_id"], []).append(rec)

    outliers: list[Record] = []
    for room, recs in sorted(by_room.items()):
        values = [r["power_kwh"] for r in recs]
        if not values:
            continue
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        sigma = variance ** 0.5
        if sigma == 0:
            continue

        for r in recs:
            if abs(r["power_kwh"] - mean) > K_SIGMA * sigma:
                kind = "ТИХИЙ_ВЫБРОС" if r["power_kwh"] <= POWER_MAX else "ВЫБРОС_НАРУШЕНИЕ"
                outliers.append(
                    {
                        **r,
                        "type": kind,
                        "mean": mean,
                        "sigma": sigma,
                        "delta": abs(r["power_kwh"] - mean),
                    }
                )
    return outliers


def self_check() -> None:
    """Автопроверка assert при запуске (TC-01)."""
    nums = [3.0, 1.0, 2.0]
    snapshot = list(nums)
    assert median(nums) == 2.0, "Медиана нечётного ряда неверна"
    assert nums == snapshot, "median() изменил исходный список"
    assert median([4.0, 1.0, 3.0, 2.0]) == 2.5, "Медиана чётного ряда неверна"

    assert insertion_sort([3, 1, 2]) == [1, 2, 3], "Сортировка вставками неверна"
    assert insertion_sort([1, 3, 2], reverse=True) == [3, 2, 1], "Сортировка по убыванию неверна"

    rooms = sorted(KNOWN_ROOMS)
    assert binary_search_room(rooms, rooms[0]) == 0, "Бинарный поиск не нашёл первую комнату"
    assert binary_search_room(rooms, "12-999") == -1, "Бинарный поиск должен вернуть -1 для 12-999"


def build_report(
    records: list[Record],
    err_count: int,
    violations: list[Record],
    outliers: list[Record],
) -> str:
    """Формирует итоговый акт энергоаудита для коменданта корпуса."""
    by_room: dict[str, list[Record]] = {}
    for rec in records:
        by_room.setdefault(rec["room_id"], []).append(rec)

    lines: list[str] = [
        "=" * 68,
        f"АКТ ЭНЕРГОАУДИТА КОРПУСА № 12 · ЭТАЖ {FLOOR_ID} (Вариант Б, N={N})",
        f"Нормативы: Свет <= {POWER_MAX:.1f} кВт*ч | Вода <= {WATER_MAX:.1f} л/ч | "
        f"T [{TEMP_MIN:.1f}; {TEMP_MAX:.1f}] °C | K_SIGMA = {K_SIGMA:.1f}",
        "=" * 68,
        f"1. ЗАГРУЗКА CSV: принято {len(records)} строк | отсеяно в errors.log: {err_count}",
        "",
        "2. СВОДКА ПО АУДИТОРИЯМ (Свет ср/медиана, Сумма воды, Мин..Макс Т):",
    ]

    for room in sorted(by_room):
        recs = by_room[room]
        pwr = [r["power_kwh"] for r in recs]
        wtr = [r["water_l"] for r in recs]
        tmp = [r["temp_c"] for r in recs]
        lines.append(
            f" Ауд. {room}: свет {sum(pwr)/len(pwr):.2f} / мед. {median(pwr):.2f} кВт*ч | "
            f"вода {sum(wtr):.0f} л | T {min(tmp):.1f}..{max(tmp):.1f} °C"
        )

    # Рейтинг проблемных аудиторий (сортировка вставками по убыванию числа нарушений)
    counts: dict[str, int] = {}
    for v in violations:
        counts[v["room_id"]] = counts.get(v["room_id"], 0) + 1

    ranking = insertion_sort(list(counts.items()), key=lambda pair: pair[1], reverse=True)

    lines.append(f"\n3. РЕЙТИНГ НАРУШЕНИЙ (всего зафиксировано: {len(violations)} случаев):")
    for idx, (room, cnt) in enumerate(ranking, start=1):
        types = sorted({v["type"] for v in violations if v["room_id"] == room})
        lines.append(f" {idx}. Ауд. {room} - {cnt} ч ({', '.join(types)})")

    # Выборки на множествах set
    pwr_rooms = {v["room_id"] for v in violations if v["type"] == "СВЕТ_ПЕРЕРАСХОД"}
    wtr_rooms = {v["room_id"] for v in violations if v["type"] == "ВОДА_ПРОТЕЧКА"}
    tmp_rooms = {v["room_id"] for v in violations if v["type"] == "ТЕМП_НАРУШЕНИЕ"}
    all_bad = set(counts)

    both_pwr_tmp = sorted(pwr_rooms & tmp_rooms)
    exemplary = sorted(KNOWN_ROOMS - all_bad)

    lines += [
        "",
        "4. ВЫБОРКИ НА МНОЖЕСТВАХ (set):",
        f" Перерасход света и нарушение температуры (pwr & tmp): {both_pwr_tmp or ['нет']}",
        f" Протечки воды: {sorted(wtr_rooms) or ['нет']}",
        f" Образцовые аудитории без нарушений (KNOWN_ROOMS - all_bad): {exemplary or ['нет']}",
        "",
        f"5. ДЕТЕКТОР ВЫБРОСОВ k·σ (|x - mean| > {K_SIGMA:.1f} * sigma):",
    ]

    if not outliers:
        lines.append(" Выбросов не обнаружено.")
    else:
        for o in outliers:
            mark = "ТИХИЙ" if o["type"] == "ТИХИЙ_ВЫБРОС" else "ЯВНЫЙ"
            lines.append(
                f" [{mark}] {o['timestamp']} Ауд. {o['room_id']}: "
                f"P={o['power_kwh']:.2f} кВт*ч (mean={o['mean']:.2f}, "
                f"sigma={o['sigma']:.2f}, |Δ|={o['delta']:.2f})"
            )

    lines.append("=" * 68)
    return "\n".join(lines) + "\n"


def cli_menu(
    records: list[Record],
    violations: list[Record],
    outliers: list[Record],
    report_text: str,
) -> None:
    """Интерактивное консольное меню на match-case."""
    sorted_rooms = sorted(KNOWN_ROOMS)

    menu = """
================ МЕНЮ ЭНЕРГОАУДИТА (Вариант Б, N=58) ================
1. Показать сводный акт report.txt
2. Рейтинг нарушителей (сортировка вставками)
3. Пересечение нарушений (set &)
4. Образцовые аудитории (set -)
5. Выбросы k*sigma (тихие и явные)
6. Сводка по аудиториям (среднее/медиана/вода/T)
7. Список принятых строк (первые 5)
8. Количество строк в errors.log
9. Бинарный поиск аудитории по коду
0. Выход
======================================================================"""

    while True:
        print(menu)
        try:
            choice = input("Выберите пункт меню: ").strip()
        except EOFError:
            print("\n[Завершение меню по EOF]")
            break

        match choice:
            case "1":
                print(report_text)
            case "2":
                counts: dict[str, int] = {}
                for v in violations:
                    counts[v["room_id"]] = counts.get(v["room_id"], 0) + 1
                ranking = insertion_sort(list(counts.items()), key=lambda x: x[1], reverse=True)
                print("Рейтинг нарушений:", ranking or "нарушений нет")
            case "3":
                pwr_rooms = {v["room_id"] for v in violations if v["type"] == "СВЕТ_ПЕРЕРАСХОД"}
                tmp_rooms = {v["room_id"] for v in violations if v["type"] == "ТЕМП_НАРУШЕНИЕ"}
                print("Пересечение pwr_rooms & tmp_rooms:", sorted(pwr_rooms & tmp_rooms) or "нет")
            case "4":
                bad = {v["room_id"] for v in violations}
                print("Образцовые аудитории:", sorted(KNOWN_ROOMS - bad) or "нет")
            case "5":
                if not outliers:
                    print("Выбросов k*sigma нет")
                else:
                    for o in outliers:
                        print(f"{o['type']}: {o['room_id']} @ {o['timestamp']} P={o['power_kwh']:.2f}")
            case "6":
                for line in report_text.splitlines():
                    if line.startswith(" Ауд."):
                        print(line)
            case "7":
                for rec in records[:5]:
                    print(rec)
            case "8":
                lines = Path("errors.log").read_text(encoding="utf-8").splitlines()
                print("Строк в errors.log:", len(lines))
            case "9":
                target = input("Введите код аудитории (например, 12-303): ").strip()
                pos = binary_search_room(sorted_rooms, target)
                if pos == -1:
                    print(f"Аудитория '{target}' не найдена (binary_search = -1)")
                else:
                    print(f"Аудитория '{target}' найдена, индекс в отсортированном списке: {pos}")
            case "0":
                print("Выход.")
                break
            case _:
                print(f"Ошибка: неверный пункт меню '{choice}'. Допустимы 0..9.")


def main() -> None:
    # TC-01: автопроверки assert
    self_check()
    print("[TC-01] Все assert пройдены успешно.")

    records, errors = load_meters("meters.csv")
    violations = find_violations(records)
    outliers = detect_sigma_outliers(records)

    report_text = build_report(records, len(errors), violations, outliers)
    Path("report.txt").write_text(report_text, encoding="utf-8")
    print("[OK] report.txt сформирован (UTF-8).")
    print(report_text)

    cli_menu(records, violations, outliers, report_text)


if __name__ == "__main__":
    main()