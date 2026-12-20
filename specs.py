"""Вспомогательные расчёты телеметрии куста скважин (Вариант Б)."""

from typing import Any

N = 28 + 30


def calc_drawdown_mpa(p_res_mpa: float, p_bhp_mpa: float) -> float:
    """Вычисляет депрессию на пласт (МПа)."""
    return p_res_mpa - p_bhp_mpa


def evaluate_telemetry_mode(mode: str, p_res_mpa: float, p_bhp_mpa: float) -> str:
    """Проверяет режим работы относительно давлений."""
    if mode == "PUMPING" and p_bhp_mpa > p_res_mpa:
        return "Авария: забойное давление выше пластового"
    if mode == "SHUT_IN":
        return "Остановлена"
    if mode == "FLOWING":
        return "Фонтанный режим"
    return "Механизированная добыча"


def extract_sensor_values(packet: dict[str, Any]) -> dict[str, float]:
    """Возвращает словарь {код_датчика: значение}."""
    return {item["code"]: float(item["value"]) for item in packet.get("sensors", [])}


if __name__ == "__main__":
    p_res = 22.0 + 0.5 * (N % 20)
    p_bhp = 12.0 + 0.4 * (N % 20)
    dp = calc_drawdown_mpa(p_res, p_bhp)
    status = evaluate_telemetry_mode("PUMPING", p_res, p_bhp)
    print(f"Pпл={p_res} МПа, Pзаб={p_bhp} МПа, dP={dp:.2f} МПа -> {status}")