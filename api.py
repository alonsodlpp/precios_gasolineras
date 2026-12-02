import time
import requests

BASE_URL = (
    "https://sedeaplicaciones.minetur.gob.es/"
    "ServiciosRESTCarburantes/PreciosCarburantes/"
    "EstacionesTerrestres/"
)

PROVINCIAS = {
    "Ávila": "05",
    # "Burgos": "09",
    # "León": "24",
    # "Palencia": "34",
    "Salamanca": "37",
    # "Segovia": "40",
    # "Soria": "42",
    "Valladolid": "47",
    "Zamora": "49",
    "Toledo": "45",
    "Madrid": "28",
}


def obtener_gasolineras(id_provincia):
    url = f"{BASE_URL}FiltroProvincia/{id_provincia}"
    ultimo_error = None

    for intento in range(3):
        try:
            response = requests.get(
                url,
                timeout=30,
                headers={"User-Agent": "MiGasolinera/1.0"}
            )
            response.raise_for_status()

            datos = response.json()
            return datos["ListaEESSPrecio"]

        except (requests.RequestException, ValueError, KeyError) as error:
            ultimo_error = error

            if intento < 2:
                time.sleep(2 * (intento + 1))

    raise RuntimeError(
        f"No se pudieron obtener los datos del Ministerio: {ultimo_error}"
    )
