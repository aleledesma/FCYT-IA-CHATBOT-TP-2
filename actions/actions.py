from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

import requests
from rasa_sdk import Action, Tracker
from rasa_sdk.events import AllSlotsReset, ReminderCancelled, ReminderScheduled, SlotSet
from rasa_sdk.executor import CollectingDispatcher


OPEN_LIBRARY_URL = "https://openlibrary.org/search.json"
REMINDER_NAME = "book_search_timeout"
TIMEOUT_SECONDS = 30


def _first_entity_value(tracker: Tracker, entity_name: str) -> str | None:
    for entity in tracker.latest_message.get("entities", []):
        if entity.get("entity") == entity_name:
            value = entity.get("value")
            if isinstance(value, str) and value.strip():
                return value.strip()
    return None


def _schedule_timeout() -> ReminderScheduled:
    return ReminderScheduled(
        intent_name="EXTERNAL_no_input",
        trigger_date_time=datetime.utcnow() + timedelta(seconds=TIMEOUT_SECONDS),
        name=REMINDER_NAME,
        kill_on_user_message=False,
    )


def _cancel_timeout() -> ReminderCancelled:
    return ReminderCancelled(name=REMINDER_NAME)


def _safe_join(values: list[str] | None, default: str = "No disponible") -> str:
    if not values:
        return default
    clean_values = [value.strip() for value in values if isinstance(value, str) and value.strip()]
    return ", ".join(clean_values) if clean_values else default


def _search_open_library(params: dict[str, Any]) -> list[dict[str, Any]]:
    response = requests.get(
        OPEN_LIBRARY_URL,
        params=params,
        timeout=15,
        headers={"User-Agent": "rasa-libros-tp (chatbot@example.com)"},
    )
    response.raise_for_status()
    payload = response.json()
    return payload.get("docs", [])


class ActionHandleBuscarLibro(Action):
    def name(self) -> str:
        return "action_handle_buscar_libro"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: dict[str, Any],
    ) -> list[dict[str, Any]]:
        titulo = _first_entity_value(tracker, "titulo_libro")
        if not titulo:
            dispatcher.utter_message(response="utter_ask_titulo_libro")
            return [SlotSet("pending_search_type", "libro"), _schedule_timeout()]

        return _respond_book_search(dispatcher, titulo)


class ActionHandleBuscarAutor(Action):
    def name(self) -> str:
        return "action_handle_buscar_autor"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: dict[str, Any],
    ) -> list[dict[str, Any]]:
        autor = _first_entity_value(tracker, "nombre_autor")
        if not autor:
            dispatcher.utter_message(response="utter_ask_nombre_autor")
            return [SlotSet("pending_search_type", "autor"), _schedule_timeout()]

        return _respond_author_search(dispatcher, autor)


class ActionReceiveTitulo(Action):
    def name(self) -> str:
        return "action_receive_titulo"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: dict[str, Any],
    ) -> list[dict[str, Any]]:
        titulo = _first_entity_value(tracker, "titulo_libro") or tracker.latest_message.get("text", "").strip()
        if not titulo:
            dispatcher.utter_message(response="utter_ask_titulo_libro")
            return [_schedule_timeout()]

        events = _respond_book_search(dispatcher, titulo)
        return [_cancel_timeout(), *events]


class ActionReceiveAutor(Action):
    def name(self) -> str:
        return "action_receive_autor"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: dict[str, Any],
    ) -> list[dict[str, Any]]:
        autor = _first_entity_value(tracker, "nombre_autor") or tracker.latest_message.get("text", "").strip()
        if not autor:
            dispatcher.utter_message(response="utter_ask_nombre_autor")
            return [_schedule_timeout()]

        events = _respond_author_search(dispatcher, autor)
        return [_cancel_timeout(), *events]


class ActionHandleNoInput(Action):
    def name(self) -> str:
        return "action_handle_no_input"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: dict[str, Any],
    ) -> list[dict[str, Any]]:
        if tracker.get_slot("pending_search_type"):
            dispatcher.utter_message(response="utter_no_input")
            return [_cancel_timeout(), AllSlotsReset()]
        return []


class ActionEndConversation(Action):
    def name(self) -> str:
        return "action_end_conversation"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: dict[str, Any],
    ) -> list[dict[str, Any]]:
        dispatcher.utter_message(response="utter_goodbye")
        return [_cancel_timeout(), AllSlotsReset()]


def _respond_book_search(
    dispatcher: CollectingDispatcher,
    titulo: str,
) -> list[dict[str, Any]]:
    try:
        docs = _search_open_library({"title": titulo, "limit": 1, "lang": "es"})
    except requests.RequestException:
        dispatcher.utter_message(
            text="No pude consultar Open Library en este momento. Intenta nuevamente en unos minutos."
        )
        return [SlotSet("pending_search_type", None), SlotSet("titulo_libro", None)]

    if not docs:
        dispatcher.utter_message(text=f"No encontre resultados para el titulo '{titulo}'.")
        return [SlotSet("pending_search_type", None), SlotSet("titulo_libro", None)]

    book = docs[0]
    title = book.get("title") or titulo
    authors = _safe_join(book.get("author_name"))
    year = book.get("first_publish_year") or "No disponible"

    dispatcher.utter_message(
        text=(
            f"Encontre este libro: '{title}'. "
            f"Autor: {authors}. "
            f"Primera publicacion: {year}."
        )
    )
    return [SlotSet("pending_search_type", None), SlotSet("titulo_libro", None)]


def _respond_author_search(
    dispatcher: CollectingDispatcher,
    autor: str,
) -> list[dict[str, Any]]:
    try:
        docs = _search_open_library({"author": autor, "limit": 3, "lang": "es"})
    except requests.RequestException:
        dispatcher.utter_message(
            text="No pude consultar Open Library en este momento. Intenta nuevamente en unos minutos."
        )
        return [SlotSet("pending_search_type", None), SlotSet("nombre_autor", None)]

    if not docs:
        dispatcher.utter_message(text=f"No encontre libros para el autor '{autor}'.")
        return [SlotSet("pending_search_type", None), SlotSet("nombre_autor", None)]

    lines = []
    for index, book in enumerate(docs, start=1):
        title = book.get("title") or "Sin titulo"
        year = book.get("first_publish_year") or "s/f"
        lines.append(f"{index}. {title} ({year})")

    dispatcher.utter_message(
        text=f"Encontre estos libros de {autor}:\n" + "\n".join(lines)
    )
    return [SlotSet("pending_search_type", None), SlotSet("nombre_autor", None)]
