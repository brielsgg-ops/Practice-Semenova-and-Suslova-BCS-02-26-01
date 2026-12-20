import json

import sys

from pathlib import Path

from typing import Any



from jsonschema import Draft7Validator



BASE_DIR = Path(__file__).parent

SCHEMA_FILE = BASE_DIR / "schema.json"

DEFAULT_DATA = BASE_DIR / "data.json"





def check_physics(data: dict[str, Any]) -> list[str]:

    errors: list[str] = []

    mode = data.get("mode")

    p_res = data.get("p_res_mpa")

    p_bhp = data.get("p_bhp_mpa")

    if (

        mode == "PUMPING"

        and isinstance(p_res, (int, float))

        and not isinstance(p_res, bool)

        and isinstance(p_bhp, (int, float))

        and not isinstance(p_bhp, bool)

        and float(p_bhp) > float(p_res)

    ):

        errors.append(

            f"поле 'p_bhp_mpa': физическое противоречие при PUMPING (Pзаб={p_bhp} > Pпл={p_res})"

        )

    return errors





def validate(data_path: Path, schema_path: Path) -> bool:

    try:

        with open(schema_path, encoding="utf-8") as f:

            schema = json.load(f)

        with open(data_path, encoding="utf-8") as f:

            data = json.load(f)

    except FileNotFoundError as e:

        print(f"[ERROR] Файл не найден: {e.filename}")

        return False

    except json.JSONDecodeError as e:

        print(f"[ERROR] Некорректный JSON в {data_path.name}: {e}")

        return False



    validator = Draft7Validator(schema)

    schema_errors = sorted(validator.iter_errors(data), key=lambda e: list(e.path))

    physics_errors = check_physics(data) if isinstance(data, dict) else []



    total_errors = len(schema_errors) + len(physics_errors)

    if total_errors == 0:

        print(f"[OK] {data_path.name}: валидно")

        return True



    print(f"[FAIL] {data_path.name}: найдено ошибок — {total_errors}")

    for err in schema_errors:

        path = ".".join(map(str, err.path)) or "<root>"

        print(f" • поле '{path}': {err.message}")

    for msg in physics_errors:

        print(f" • {msg}")

    return False





if __name__ == "__main__":

    target = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DATA

    ok = validate(target, SCHEMA_FILE)

    sys.exit(0 if ok else 1)