from urllib.parse import urlparse

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
DIAS_CORTOS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

ESTADOS_CITA = {
    "agendada": "Agendada",
    "completada": "Completada",
    "cancelada": "Cancelada",
    "no_asistio": "No asistió",
}


def fecha_larga(d):
    if not d:
        return "—"
    return f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month - 1]} de {d.year}"


def fecha_corta(d):
    if not d:
        return "—"
    return f"{d.day} {MESES[d.month - 1][:3]} {d.year}"


def dia_corto(d):
    return DIAS_CORTOS[d.weekday()]


def iniciales(nombre):
    partes = [p for p in (nombre or "").split() if p]
    return "".join(p[0] for p in partes[:2]).upper() or "?"


def estado_cita(estado):
    return ESTADOS_CITA.get(estado, estado)


def destino_seguro(url, por_defecto):
    """Solo acepta rutas relativas del mismo sitio para evitar redirecciones abiertas."""
    if url and url.startswith("/") and not url.startswith("//") and not urlparse(url).netloc:
        return url
    return por_defecto
