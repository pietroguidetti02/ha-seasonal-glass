"""Calendario dei periodi lato server: stessa logica di src/core.js (vincitore, giorni "normale"),
con le impostazioni dell'integrazione. Gli override scritti nello YAML della card valgono solo nel frontend."""
from __future__ import annotations

from datetime import date, timedelta

from .const import PERIODI, converti_opzioni


def pasqua(y: int) -> date:  # algoritmo di Meeus, come in core.js
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    n = h + l - 7 * m + 114
    return date(y, n // 31, n % 31 + 1)


def _giorno(v, anno: int) -> date:
    if isinstance(v, dict):
        return pasqua(anno) + timedelta(days=v["pasqua"])
    mese, g = (int(x) for x in v.split("-"))
    try:
        return date(anno, mese, g)
    except ValueError:  # 02-29 negli anni non bisestili
        return date(anno, mese, 28)


def _attivo(p: dict, oggi: date) -> bool:
    d = p.get("date", {})
    da, a = ({"pasqua": d["pasqua"][0]}, {"pasqua": d["pasqua"][1]}) if "pasqua" in d else (d.get("da"), d.get("a"))
    if not da or not a:
        return False
    for anno in (oggi.year - 1, oggi.year):
        inizio, fine = _giorno(da, anno), _giorno(a, anno)
        if fine < inizio:
            fine = _giorno(a, anno + 1)
        if inizio <= oggi <= fine:
            return True
    return False


def periodi_effettivi(opzioni: dict) -> tuple[list[dict], int]:
    man = converti_opzioni(opzioni)
    out = []
    for p in PERIODI:
        m = man.get("periodi", {}).get(p["id"], {})
        if m.get("disattivo"):
            continue
        date_p = p.get("date", {})
        if "da" in m or "a" in m:
            base = ({"da": {"pasqua": date_p["pasqua"][0]}, "a": {"pasqua": date_p["pasqua"][1]}}
                    if "pasqua" in date_p else dict(date_p))
            base.update({k: m[k] for k in ("da", "a") if k in m})
            date_p = base
        out.append({**p, "date": date_p})
    out.extend(man.get("ricorrenze", []))  # ricorrenze personali (compleanni, anniversari) da "Configura"
    return out, max(0, man.get("giorni_normale", 1))


def _vincitore(periodi: list[dict], giorno: date):
    attivi = [p for p in periodi if _attivo(p, giorno)]
    return max(attivi, key=lambda p: p.get("priorita", 0), default=None)


def periodo_del_giorno(opzioni: dict, oggi: date | None = None, _cache=None):
    periodi, n = _cache or periodi_effettivi(opzioni)
    oggi = oggi or date.today()
    p = _vincitore(periodi, oggi)
    if not p:
        return None
    d = oggi
    for _ in range(n):  # iniziato da meno di N giorni subito dopo un altro periodo -> normale
        d -= timedelta(days=1)
        prima = _vincitore(periodi, d)
        if prima is not p:  # "senza_pausa" (Capodanno, ricorrenze): niente cuscinetto ne' in entrata ne' in uscita
            return p if prima is None or p.get("senza_pausa") or prima.get("senza_pausa") else None
    return p


def calendario(opzioni: dict, dal: date, giorni: int = 400) -> list[dict]:
    """Sequenza di tratti consecutivi {id, periodo (None = normale), inizio, fine} a partire da `dal`."""
    cache = periodi_effettivi(opzioni)
    out: list[dict] = []
    for i in range(giorni):
        d = dal + timedelta(days=i)
        p = periodo_del_giorno(opzioni, d, cache)
        pid = p["id"] if p else "normale"
        if out and out[-1]["id"] == pid:
            out[-1]["fine"] = d
        else:
            out.append({"id": pid, "periodo": p, "inizio": d, "fine": d})
    return out


MESI = {
    "it": "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split(),
    "en": "January February March April May June July August September October November December".split(),
}


def riepilogo(tratti: list[dict], lingua: str = "en") -> tuple[str, str]:
    """(periodi, giorni senza addobbo) come elenchi Markdown col mese in lettere: un 01-12 scritto
    pensando al 1 dicembre si vede subito."""
    mesi = MESI["it" if (lingua or "").startswith("it") else "en"]

    def giorni(t: dict) -> str:
        da, a = (f"{d.day} {mesi[d.month - 1]}" for d in (t["inizio"], t["fine"]))
        return da if da == a else f"{da} → {a}"

    periodi = [f"- {t['periodo'].get('icona', '')} **{t['periodo']['nome']}**: {giorni(t)}" for t in tratti if t["periodo"]]
    vuoti = [f"- {giorni(t)}" for t in tratti if not t["periodo"]]
    return "\n".join(periodi) or "-", "\n".join(vuoti) or "-"
