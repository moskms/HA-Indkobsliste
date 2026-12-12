"""
Sidst opdateret: 2026-12-12 | Version: 2.0.50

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
from datetime import datetime, timezone
from typing import Optional

import requests
from sqlmodel import Session

from app.database import engine

logger = logging.getLogger("indkobsliste.scheduler")

OPTIONS_PATH = os.environ.get("INDKOBSLISTE_OPTIONS", "/data/options.json")
SUPERVISOR_CORE_API = "http://supervisor/core/api"

# Seneste status for hver opgave - vises af GET /diagnostics/scheduler, så man
# kan se hvad planlæggeren sidst gjorde (og hvorfor den evt. ikke gjorde noget).
STATUS: dict = {"started": None, "ticks": 0, "last_tick": None, "proximity": {}, "expiry": {}, "sync": {}}
_missing_position_count = 0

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


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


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


def get_tracker_position(entity_id: str) -> tuple:
    """Returnerer ((lat, lon), None) ved succes, ellers (None, "årsag på dansk")
    - fx hvis enheden ikke findes, er utilgængelig eller mangler koordinater."""
    headers = _headers()
    if headers is None:
        return None, "SUPERVISOR_TOKEN mangler - er 'homeassistant_api: true' sat i config.yaml?"
    try:
        response = requests.get(f"{SUPERVISOR_CORE_API}/states/{entity_id}", headers=headers, timeout=5)
        response.raise_for_status()
        data = response.json()
    except Exception as exc:
        return None, f"Kunne ikke hente {entity_id} fra Home Assistant: {exc}"
    attributes = data.get("attributes", {}) or {}
    lat, lon = attributes.get("latitude"), attributes.get("longitude")
    if lat is None or lon is None:
        return None, (
            f"{entity_id} har ingen koordinater lige nu (tilstand: {data.get('state')!r}). "
            "Brug en device_tracker fra Companion-appen, som har latitude og longitude."
        )
    try:
        return (float(lat), float(lon)), None
    except (TypeError, ValueError):
        return None, f"{entity_id} har ugyldige koordinater: {lat!r}, {lon!r}"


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
    global _missing_position_count
    from app import main as m  # sent import: undgår cirkulær import

    status = STATUS["proximity"] = {"time": _now()}
    tracker = _clean(opts.get("tracker_entity"))
    service = _notify_service_name(opts.get("notify_service"))
    if not tracker or not service:
        status["outcome"] = "slået fra (tracker_entity eller notify_service mangler)"
        return
    position, error = get_tracker_position(tracker)
    if position is None:
        status.update(outcome="ingen position", error=error)
        _missing_position_count += 1
        if _missing_position_count % 10 == 1:  # første gang, og derefter hvert 10. minut
            logger.warning("Nærhedstjek sprunget over: %s", error)
        return
    _missing_position_count = 0
    threshold = opts.get("proximity_threshold_m")
    threshold = threshold if isinstance(threshold, int) and threshold > 0 else 50

    with Session(engine) as session:
        result = m.check_proximity(lat=position[0], lon=position[1], threshold_m=threshold, session=session)
        status.update(
            outcome="tjekket", lat=position[0], lon=position[1],
            store=result.get("store_name"), distance_m=result.get("distance_m"),
            should_notify=bool(result.get("should_notify")), message=result.get("message"),
        )
        if not result.get("should_notify"):
            return
        sent = send_notification(service, "Indkøbsliste", result["message"])
        status["notification_sent"] = sent
        if sent:
            return
        # Beskeden nåede ikke frem: nulstil "husket" butik, så næste tjek prøver igen.
        state = m._get_proximity_state(session)
        state.last_notified_store_id = None
        session.add(state)
        session.commit()


def expiry_tick(opts: dict) -> None:
    from app import main as m

    status = STATUS["expiry"] = {"time": _now()}
    service = _notify_service_name(opts.get("notify_service"))
    if not service:
        status["outcome"] = "slået fra (notify_service mangler)"
        return
    with Session(engine) as session:
        result = m.check_expiring_soon(session=session)
        status.update(outcome="tjekket", should_notify=bool(result.get("should_notify")), message=result.get("message"))
        if not result.get("should_notify"):
            return
        sent = send_notification(service, "Over dato snart", result["message"])
        status["notification_sent"] = sent
        if sent:
            return
        settings = m._get_expiry_notification_settings(session)
        settings.last_notified_date = None
        session.add(settings)
        session.commit()


def sync_tick(opts: dict) -> None:
    from app import main as m

    status = STATUS["sync"] = {"time": _now()}
    if opts.get("sync_ha_list") is not True:
        status["outcome"] = "slået fra (sync_ha_list er ikke true)"
        return
    with Session(engine) as session:
        result = m.sync_from_ha(session=session)
        status.update(outcome="tjekket", result=result)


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
    STATUS["started"] = _now()
    tick = 0
    while True:
        STATUS["ticks"] = tick + 1
        STATUS["last_tick"] = _now()
        for name, fn, due in (
            ("nærhed", proximity_tick, True),
            ("udløb", expiry_tick, tick % EXPIRY_EVERY_TICKS == 0),
            ("synkronisering", sync_tick, True),
        ):
            if not due:
                continue
            try:
                await asyncio.to_thread(fn, opts)
            except Exception as exc:
                logger.exception("Planlagt opgave '%s' fejlede", name)
                STATUS.setdefault("errors", {})[name] = f"{_now()}: {exc}"
        tick += 1
        await asyncio.sleep(TICK_SECONDS)
