"""Клиент API портала (новый API, как в шаблоне flask_game_template_API_2.0).

Функции:
  get_user_info()       - GET /api/sessions/{sessionId} -> {"userId","name","points"} или None
  post_points()         - POST /api/sessions/{session_id}/points
                           с {"missionId", "points", "deltaTime" (HH:MM:SS)}
  account_login()       - POST /api/account/login
                           {"sessionId", "login", "password"} -> user info или None
"""
import requests
from flask import request, session

TIMEOUT = 10


class ApiError(Exception):
    """Ошибка обращения к API портала (сеть/HTTP/формат ответа)."""


def get_api_url():
    """Адрес API портала: {scheme}://{host}:9001/api"""
    host = request.host.split(':')[0]
    return f"{request.scheme}://{host}:9001/api"


def get_user_info(session_id):
    """GET /api/sessions/{sessionId}. Возвращает {"userId","name","points"} или None."""
    url = f"{get_api_url()}/sessions/{session_id}"
    try:
        response = requests.get(url, timeout=TIMEOUT)
    except requests.RequestException as exc:
        raise ApiError(f"Портал недоступен: {exc}") from exc
    if response.status_code != 200:
        raise ApiError(f"Ошибка API ({response.status_code}): {response.text}")
    data = response.json()
    if not isinstance(data, dict) or not data:
        return None
    return data


def post_points(session_id, mission_id, points, delta_time):
    """POST /api/sessions/{session_id}/points.

    delta_time - строка вида "HH:MM:SS".
    """
    payload = {"missionId": mission_id, "points": points, "deltaTime": delta_time}
    url = f"{get_api_url()}/sessions/{session_id}/points"
    try:
        response = requests.post(url, json=payload, timeout=TIMEOUT)
    except requests.RequestException as exc:
        raise ApiError(f"Портал недоступен: {exc}") from exc
    if response.status_code != 200:
        raise ApiError(f"Ошибка API ({response.status_code}): {response.text}")
    return response.json()


def account_login(session_id, login, password):
    """POST /api/account/login.

    Возвращает {"sessionId", "userId", "name", "points"} или None.
    """
    payload = {"sessionId": session_id, "login": login, "password": password}
    url = f"{get_api_url()}/account/login"
    try:
        response = requests.post(url, json=payload, timeout=TIMEOUT)
    except requests.RequestException as exc:
        raise ApiError(f"Портал недоступен: {exc}") from exc
    if response.status_code != 200:
        raise ApiError(f"Ошибка API ({response.status_code}): {response.text}")
    data = response.json()
    if not isinstance(data, dict) or not data:
        return None
    return data
