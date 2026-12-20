import json

from typing import Any



N = 28 + 30





def build_telemetry_packet() -> dict[str, Any]:

    mod_20 = N % 20

    temp_c = 45.0 + 1.5 * (N % 15)

    rate_m3d = 60.0 + 4.0 * (N % 25)

    return {

        "pad_id": f"PAD-{10 + mod_20}",

        "well_id": f"W-{200 + N}",

        "p_res_mpa": 22.0 + 0.5 * mod_20,

        "p_bhp_mpa": 12.0 + 0.4 * mod_20,

        "mode": "PUMPING",

        "is_online": True,

        "sensors": [

            {"code": "T-01", "value": temp_c, "unit": "C"},

            {"code": "Q-01", "value": rate_m3d, "unit": "m3/d"},

            {"code": "P-01", "value": 14.0, "unit": "MPa"},

        ],

    }





def save_to_json(data: dict[str, Any], filename: str = "data.json") -> None:

    with open(filename, "w", encoding="utf-8") as file:

        json.dump(data, file, ensure_ascii=False, indent=4)





def load_from_json(filename: str = "data.json") -> dict[str, Any]:

    with open(filename, "r", encoding="utf-8") as file:

        return json.load(file)





def print_telemetry_summary(packet: dict[str, Any]) -> None:

    drawdown = packet["p_res_mpa"] - packet["p_bhp_mpa"]

    print("=" * 58)

    print(f"ПАКЕТ ТЕЛЕМЕТРИИ: Куст {packet['pad_id']} | Скважина {packet['well_id']}")

    print("=" * 58)

    print(f"Режим работы: {packet['mode']} | На связи: {packet['is_online']}")

    print(

        f"Давления: Pпл = {packet['p_res_mpa']} МПа, Pзаб = {packet['p_bhp_mpa']} МПа "

        f"(dP = {drawdown:.2f} МПа)"

    )

    print(f"Опрошено датчиков: {len(packet['sensors'])}")

    for s in packet["sensors"]:

        print(f"  -> Датчик {s['code']}: {s['value']} {s['unit']}")

    print("=" * 58)





if __name__ == "__main__":

    pkt = build_telemetry_packet()

    save_to_json(pkt, "data.json")

    print("[OK] Файл 'data.json' успешно записан на диск!")



    loaded_pkt = load_from_json("data.json")

    assert loaded_pkt == pkt, "Ошибка: данные при чтении JSON исказились!"

    print("[OK] Обратное чтение через json.load() прошло успешно!")



    print_telemetry_summary(loaded_pkt)