#!/usr/bin/env python3

import sys
import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT = 10

WEATHER_CODES = {
    0: "Ciel dégagé",
    1: "Principalement dégagé",
    2: "Partiellement nuageux",
    3: "Couvert",
    45: "Brouillard",
    48: "Brouillard givrant",
    51: "Bruine légère",
    53: "Bruine modérée",
    55: "Bruine dense",
    56: "Bruine verglaçante légère",
    57: "Bruine verglaçante dense",
    61: "Pluie faible",
    63: "Pluie modérée",
    65: "Pluie forte",
    66: "Pluie verglaçante légère",
    67: "Pluie verglaçante forte",
    71: "Chute de neige faible",
    73: "Chute de neige modérée",
    75: "Chute de neige forte",
    77: "Grains de neige",
    80: "Averses faibles",
    81: "Averses modérées",
    82: "Averses violentes",
    85: "Averses de neige faibles",
    86: "Averses de neige fortes",
     95: "Orage",
    96: "Orage avec grêle légère",
    99: "Orage avec grêle forte",
}


def get_json(url, params):
    """Effectue une requête GET et retourne la réponse JSON."""
    response = requests.get(url, params=params, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def search_location(city):
    """Recherche une ville et retourne le premier résultat de géolocalisation."""
    data = get_json(
        GEOCODING_URL,
        {"name": city, "count": 5, "language": "fr", "format": "json"},
    )
    locations = data.get("results", [])
    if not locations:
        raise ValueError(f"Aucune ville trouvée pour « {city} ».")

    # Si plusieurs villes portent le même nom, affiche les possibilités.
    if len(locations) > 1:
        print("\nPlusieurs lieux correspondent à votre recherche :")
        for index, location in enumerate(locations, start=1):
            details = ", ".join(
                value for value in
                [location.get("admin1"), location.get("country")]
                if value
            )
            print(f"  {index}. {location['name']} ({details})")

        choice = input("Choisissez un numéro (Entrée = premier résultat) : ").strip()
        if choice:
            try:
                selected = int(choice)
                if 1 <= selected <= len(locations):
                    return locations[selected - 1]
                print("Choix invalide : le premier résultat sera utilisé.")
            except ValueError:
                print("Choix invalide : le premier résultat sera utilisé.")

    return locations[0]


def get_forecast(location):
    """Récupère les conditions actuelles et les prévisions journalières."""
    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "current": (
            "temperature_2m,relative_humidity_2m,apparent_temperature,"
            "precipitation,wind_speed_10m,weather_code"
        ),
        "daily": (
            "weather_code,temperature_2m_max,temperature_2m_min,"
            "precipitation_probability_max"
        ),
        "forecast_days": 5,
        "timezone": location.get("timezone", "auto"),
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
    }
    return get_json(FORECAST_URL, params)


def describe_weather(code):
    """Convertit un code météo WMO en description française."""
    return WEATHER_CODES.get(code, "Conditions météorologiques inconnues")


def display_weather(location, data):
    """Affiche les conditions actuelles et les prévisions."""
    current = data["current"]
    daily = data["daily"]

    place = location["name"]
    if location.get("admin1"):
        place += f", {location['admin1']}"
    if location.get("country"):
        place += f", {location['country']}"

    print("\n" + "=" * 58)
    print(f" MÉTÉO – {place.upper()}")
    print("=" * 58)
    print(f"Coordonnées : {location['latitude']}°, {location['longitude']}°")
    print(f"Mis à jour : {current['time'].replace('T', ' ')}")
    print("\nCONDITIONS ACTUELLES")
    print("-" * 58)
    print(f"État du ciel       : {describe_weather(current['weather_code'])}")
    print(f"Température        : {current['temperature_2m']} °C")
    print(f"Température ressentie : {current['apparent_temperature']} °C")
    print(f"Humidité relative  : {current['relative_humidity_2m']} %")
    print(f"Précipitations     : {current['precipitation']} mm")
    print(f"Vitesse du vent    : {current['wind_speed_10m']} km/h")

    print("\nPRÉVISIONS JOURNALIÈRES")
    print("-" * 58)
    for index, date in enumerate(daily["time"]):
        code = daily["weather_code"][index]
        tmin = daily["temperature_2m_min"][index]
        tmax = daily["temperature_2m_max"][index]
        rain = daily["precipitation_probability_max"][index]
        print(
            f"{date} | {describe_weather(code)} | "
            f"{tmin} à {tmax} °C | risque de précipitations : {rain} %"
        )

    print("\nDonnées météorologiques : Open-Meteo (open-meteo.com)")
    print("=" * 58)


def main():
    """Point d'entrée de l'application."""
    print("Application météo UE19 - Lab 05")
    city = input("Entrez le nom d'une ville : ").strip()
    if not city:
        print("Erreur : vous devez saisir un nom de ville.")
        return 1

    try:
        location = search_location(city)
        forecast = get_forecast(location)
        display_weather(location, forecast)
    except requests.exceptions.Timeout:
        print("Erreur : le service météo ne répond pas (délai dépassé).")
        return 1
    except requests.exceptions.HTTPError as error:
        print(f"Erreur HTTP lors de l'appel à l'API : {error}")
        return 1
    except requests.exceptions.RequestException as error:
        print(f"Erreur réseau : {error}")
        return 1
    except (ValueError, KeyError) as error:
        print(f"Erreur : {error}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
