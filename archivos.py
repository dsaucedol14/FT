"""Guarda fotos clínicas y estudios externos fuera de la carpeta pública.

El tipo real se decide por el contenido del archivo (no por su extensión) y cada archivo
recibe un nombre aleatorio; el nombre original solo se conserva como dato para mostrarlo.
"""

import os
import uuid

from flask import current_app
from PIL import Image, ImageOps, UnidentifiedImageError
from pillow_heif import register_heif_opener

from models import Archivo

register_heif_opener()  # Fotos HEIC del iPhone: se convierten a JPG al subirlas

MAX_ARCHIVOS_POR_ENVIO = 20
LADO_MINIATURA = 480

# extensión guardada -> tipo MIME servido
TIPOS = {
    "jpg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
    "pdf": "application/pdf",
}
ACEPTA_FOTOS = "image/*,.heic,.heif"
ACEPTA_ESTUDIOS = "application/pdf,image/*,.heic,.heif"


class ArchivoInvalido(ValueError):
    pass


def _detectar(cabecera):
    if cabecera.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if cabecera.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if cabecera[:4] == b"RIFF" and cabecera[8:12] == b"WEBP":
        return "webp"
    if cabecera.startswith(b"%PDF-"):
        return "pdf"
    if cabecera[4:8] == b"ftyp" and cabecera[8:12] in (b"heic", b"heix", b"mif1", b"msf1", b"heif", b"hevc"):
        return "heic"
    return None


def carpeta_paciente(paciente_id):
    ruta = os.path.join(current_app.config["ARCHIVOS_DIR"], str(int(paciente_id)))
    os.makedirs(ruta, exist_ok=True)
    return ruta


def ruta_de(archivo, miniatura=False):
    nombre = archivo.nombre_miniatura if miniatura else archivo.nombre_guardado
    return os.path.join(carpeta_paciente(archivo.paciente_id), nombre)


def guardar(fs, paciente, categoria, historia=None, nota=None, descripcion=None, fecha_estudio=None):
    """Valida y guarda un FileStorage; devuelve el Archivo (sin hacer commit)."""
    nombre_original = os.path.basename(fs.filename or "archivo")[:255]
    cabecera = fs.stream.read(16)
    fs.stream.seek(0)
    tipo = _detectar(cabecera)

    if tipo is None or (categoria == "foto" and tipo == "pdf"):
        permitido = "JPG, PNG, WEBP o HEIC" if categoria == "foto" else "PDF o imagen (JPG, PNG, WEBP, HEIC)"
        raise ArchivoInvalido(f"«{nombre_original}» no es un formato permitido ({permitido}).")

    base = uuid.uuid4().hex
    carpeta = carpeta_paciente(paciente.id)
    imagen = None

    if tipo != "pdf":
        try:
            imagen = Image.open(fs.stream)
            imagen.load()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
            raise ArchivoInvalido(f"«{nombre_original}» está dañado o no es una imagen válida.")

    if tipo == "heic":
        tipo = "jpg"
        imagen = ImageOps.exif_transpose(imagen).convert("RGB")
        imagen.save(os.path.join(carpeta, f"{base}.jpg"), "JPEG", quality=90)
    else:
        fs.stream.seek(0)
        fs.save(os.path.join(carpeta, f"{base}.{tipo}"))

    archivo = Archivo(
        paciente_id=paciente.id,
        historia_id=historia.id if historia else None,
        nota_id=nota.id if nota else None,
        categoria=categoria,
        nombre_original=nombre_original,
        nombre_guardado=f"{base}.{tipo}",
        mime=TIPOS[tipo],
        descripcion=(descripcion or "").strip()[:255] or None,
        fecha_estudio=fecha_estudio,
    )
    archivo.tamano = os.path.getsize(ruta_de(archivo))

    if imagen is not None:
        mini = ImageOps.exif_transpose(imagen)
        mini.thumbnail((LADO_MINIATURA, LADO_MINIATURA))
        if mini.mode not in ("RGB", "L"):
            fondo = Image.new("RGB", mini.size, "white")
            fondo.paste(mini, mask=mini.convert("RGBA").split()[-1])
            mini = fondo
        mini.save(ruta_de(archivo, miniatura=True), "JPEG", quality=82)
        archivo.con_miniatura = True

    return archivo


def guardar_varios(lista, paciente, categoria, **datos):
    """Guarda todos los archivos válidos; devuelve (guardados, errores)."""
    lista = [fs for fs in lista if fs and fs.filename]
    errores = []
    if len(lista) > MAX_ARCHIVOS_POR_ENVIO:
        errores.append(f"Solo se suben {MAX_ARCHIVOS_POR_ENVIO} archivos por vez; el resto se ignoró.")
        lista = lista[:MAX_ARCHIVOS_POR_ENVIO]
    guardados = []
    for fs in lista:
        try:
            guardados.append(guardar(fs, paciente, categoria, **datos))
        except ArchivoInvalido as e:
            errores.append(str(e))
    return guardados, errores


def borrar_del_disco(archivo):
    for miniatura in (False, True):
        try:
            os.remove(ruta_de(archivo, miniatura))
        except FileNotFoundError:
            pass


def tamano_legible(n):
    if not n:
        return ""
    for unidad in ("B", "KB", "MB"):
        if n < 1024 or unidad == "MB":
            return f"{n:.0f} {unidad}" if unidad == "B" else f"{n:.1f} {unidad}"
        n /= 1024
