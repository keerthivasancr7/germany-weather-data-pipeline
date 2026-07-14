DROP VIEW IF EXISTS mart_city_weather_daily;
CREATE VIEW mart_city_weather_daily AS
SELECT
    f.weather_date,
    c.city_name,
    f.temperature_2m_max,
    f.temperature_2m_min,
    f.temperature_2m_mean,
    f.precipitation_sum,
    f.rain_sum,
    f.wind_speed_10m_max,
    ROUND(f.temperature_2m_max - f.temperature_2m_min, 2) AS temperature_range,
    CASE
        WHEN f.precipitation_sum >= 10 THEN 'heavy_rain'
        WHEN f.precipitation_sum > 0 THEN 'rain'
        ELSE 'dry'
    END AS precipitation_category
FROM fact_daily_weather f
JOIN dim_city c ON f.city_id = c.city_id;

DROP VIEW IF EXISTS mart_city_weather_summary;
CREATE VIEW mart_city_weather_summary AS
SELECT
    city_name,
    COUNT(*) AS observed_days,
    ROUND(AVG(temperature_2m_mean), 2) AS avg_temperature_c,
    ROUND(MAX(temperature_2m_max), 2) AS max_temperature_c,
    ROUND(MIN(temperature_2m_min), 2) AS min_temperature_c,
    ROUND(SUM(precipitation_sum), 2) AS total_precipitation_mm,
    ROUND(AVG(wind_speed_10m_max), 2) AS avg_max_wind_speed_kmh
FROM mart_city_weather_daily
GROUP BY city_name;
