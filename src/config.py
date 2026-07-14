from dataclasses import dataclass

@dataclass(frozen=True)
class City:
    city_id: str
    name: str
    latitude: float
    longitude: float

GERMAN_CITIES = [
    City("berlin", "Berlin", 52.5200, 13.4050),
    City("hamburg", "Hamburg", 53.5511, 9.9937),
    City("munich", "Munich", 48.1351, 11.5820),
    City("cologne", "Cologne", 50.9375, 6.9603),
    City("frankfurt", "Frankfurt", 50.1109, 8.6821),
]

DAILY_METRICS = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
    "rain_sum",
    "wind_speed_10m_max",
]
