"""
Sidst opdateret: 2026-12-12 | Version: 2.0.49

Indbygget planlægger (valgfri). Gør det muligt at undvære Home Assistant-
automationer og rest_command: add-on'et henter selv telefonens position fra
Home Assistant, kører de samme tjek som webhook-endpoints'ene, og sender selv
notifikationerne via Home Assistants notify-tjeneste.

Slås til i add-on'ets indstillinger (Konfiguration-fanen):
  - tracker_entity: telefonens device_tracker, fx device_tracker.min_telefon
  - notify_service: notify-tjenesten, fx notify.mobile_app_min_telefon
  - proximity_threshold_m: afstand til en butik i meter (standard 50)
  - sync_ha_list: true for også at hente varer fra Home Assistants egen liste

Tomme indstillinger = den del af planlæggeren er slået fra. De eksisterende
webhook-endpoints virker uændret, så en eksisterende automation kan blive
stående; delte tilstande (last_notified_*) forhindrer dobbelte beskeder.
"""
import asyncio
import json
import logging
import os
from typing import Optional

import requests
from sqlmodel import Session

from app.database import engine

logger = logging.getLogger("indkobsliste.scheduler")

OPTIONS_PATH = os.environ.get("INDKOBSLISTE_OPTIONS", "/data/options.json")
SUPERVISOR_CORE_API = "http://supervisor/core/api"

TICK_SECONDS = 60          # nærhed + synkronisering
EXPIRY_EVERY_TICKS = 5     # udløbstjek hvert 5. minut (endpointet sender kun 1 besked/dag)


def load_options() -> dict:
    """Læser add-on'ets indstillinger (skrevet af Supervisor til options.json)."""
    try:
        with open(OPTIONS_PATH, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return {}
    except Exception as exc:  # ødelagt fil må aldrig vælte appen
        logger.warning("Kunne ikke læse %s: %s", OPTIONS_PATH, exc)
        return {}
    return data if isinstance(data, dict) else {}


def _clean(value) -> str:
    return value.strip() if isinstance(value, str) else ""


def _notify_service_name(raw: str) -> str:
    """Accepterer både 'notify.mobile_app_x' og 'mobile_app_x'."""
    raw = _clean(raw)
    return raw[len("notify."):] if raw.startswith("notify.") else raw


def _headers() -> Optional[dict]:
    token = os.environ.get("SUPERVISOR_TOKEN")
    if not token:
        return None
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


def get_tracker_position(entity_id: str) -> Optional[tuple]:
    """Returnerer (lat, lon) for en device_tracker, eller None hvis den ikke
    kan hentes lige nu (utilgængelig, ingen koordinater, HA nede...)."""
    headers = _headers()
    if headers is None:
        logger.warning("SUPERVISOR_TOKEN mangler - er 'homeassistant_api: true' sat i config.yaml?")
        return None
    try:
        response = requests.get(f"{SUPERVISOR_CORE_API}/states/{entity_id}", headers=headers, timeout=5)
        response.raise_for_status()
        attributes = response.json().get("attributes", {})
        lat, lon = attributes.get("latitude"), attributes.get("longitude")
        if lat is None or lon is None:
            return None
        return float(lat), float(lon)
    except Exception as exc:
        logger.warning("Kunne ikke hente position for %s: %s", entity_id, exc)
        return None


def send_notification(service: str, title: str, message: str) -> bool:
    """Sender en notifikation via Home Assistants notify-tjeneste. True ved succes."""
    headers = _headers()
    if headers is None:
        return False
    try:
        response = requests.post(
            f"{SUPERVISOR_CORE_API}/services/notify/{service}",
            headers=headers,
            json={"title": title, "message": message},
            timeout=10,
        )
        response.raise_for_status()
        return True
    except Exception as exc:
        logger.warning("Kunne ikke sende notifikation via notify.%s: %s", service, exc)
        return False


def proximity_tick(opts: dict) -> None:
    from app import main as m  # sent import: undgår cirkulær import

    tracker = _clean(opts.get("tracker_entity"))
    service = _notify_service_name(opts.get("notify_service"))
    if not tracker or not service:
        return
    position = get_tracker_position(tracker)
    if position is None:
        return
    threshold = opts.get("proximity_threshold_m")
    threshold = threshold if isinstance(threshold, int) and threshold > 0 else 50

    with Session(engine) as session:
        result = m.check_proximity(lat=position[0], lon=position[1], threshold_m=threshold, session=session)
        if not result.get("should_notify"):
            return
        if send_notification(service, "Indkøbsliste", result["message"]):
            return
        # Beskeden nåede ikke frem: nulstil "husket" butik, så næste tjek prøver igen.
        state = m._get_proximity_state(session)
        state.last_notified_store_id = None
        session.add(state)
        session.commit()


def expiry_tick(opts: dict) -> None:
    from app import main as m

    service = _notify_service_name(opts.get("notify_service"))
    if not service:
        return
    with Session(engine) as session:
        result = m.check_expiring_soon(session=session)
        if not result.get("should_notify"):
            return
        if send_notification(service, "Over dato snart", result["message"]):
            return
        settings = m._get_expiry_notification_settings(session)
        settings.last_notified_date = None
        session.add(settings)
        session.commit()


def sync_tick(opts: dict) -> None:
    from app import main as m

    if opts.get("sync_ha_list") is not True:
        return
    with Session(engine) as session:
        m.sync_from_ha(session=session)


def has_work(opts: dict) -> bool:
    return bool(
        (_clean(opts.get("tracker_entity")) and _notify_service_name(opts.get("notify_service")))
        or _notify_service_name(opts.get("notify_service"))
        or opts.get("sync_ha_list") is True
    )


async def run_scheduler() -> None:
    """Kører i baggrunden så længe appen kører. Hver opgave er skærmet af
    try/except, så en fejl i én aldrig stopper de andre eller selve appen."""
    opts = load_options()
    if not has_work(opts):
        logger.info("Indbygget planlægger er slået fra (ingen indstillinger udfyldt).")
        return
    logger.info(
        "Indbygget planlægger startet: nærhed=%s, udløb=%s, HA-liste=%s",
        bool(_clean(opts.get("tracker_entity")) and _notify_service_name(opts.get("notify_service"))),
        bool(_notify_service_name(opts.get("notify_service"))),
        opts.get("sync_ha_list") is True,
    )
    tick = 0
    while True:
        for name, fn, due in (
            ("nærhed", proximity_tick, True),
            ("udløb", expiry_tick, tick % EXPIRY_EVERY_TICKS == 0),
            ("synkronisering", sync_tick, True),
        ):
            if not due:
                continue
            try:
                await asyncio.to_thread(fn, opts)
            except Exception:
                logger.exception("Planlagt opgave '%s' fejlede", name)
        tick += 1
        await asyncio.sleep(TICK_SECONDS)
