# FT — Sistema del consultorio

Sistema local de expedientes para el consultorio de rehabilitación de Sandra Cruz Hernández
(LTF, Cédula 12304509, Certificación Kinesiotape MX-1-141-6158, Técnicas de Osteopatía en
Extremidades TOEXPU111916).

Incluye: expediente de pacientes buscable, historia clínica, notas de evolución por sesión,
agenda de citas, y generación de PDF (consentimiento informado, historia clínica, bitácora de
asistencia) listos para imprimir y firmar.

## Primer uso

1. Instala [Python 3.11+](https://www.python.org/downloads/) si no lo tienes.
2. Doble clic en el iniciador (`iniciar.command` en Mac, `iniciar.bat` en Windows). La primera
   vez instala todo lo necesario (puede tardar unos minutos); las siguientes abre directo.
3. Se abre el navegador en `http://127.0.0.1:5050`.
4. En una instalación nueva el usuario es `sandra` y la contraseña inicial se muestra en la
   ventana. Cámbiala en "Contraseña" en el menú.

## Instalar en Windows

1. Instala Python desde https://www.python.org/downloads/ y **marca "Add python.exe to PATH"**.
2. Descarga el sistema: botón verde *Code → Download ZIP* en GitHub y descomprímelo
   (por ejemplo en `C:\Consultorio\FT`), o `git clone https://github.com/dsaucedol14/FT`.
3. Doble clic en `iniciar.bat`. Si Windows muestra "Windows protegió su PC", elige
   *Más información → Ejecutar de todas formas*. Deja esa ventana abierta mientras se usa.
4. Opcional, acceso por internet: `winget install --id Cloudflare.cloudflared` y luego doble
   clic en `publicar-internet.bat`; copia la dirección `https://…trycloudflare.com` que aparece.

## Pasar los datos de una computadora a otra

Los pacientes, fotos y estudios **no** están en GitHub; viven en la carpeta `instance/`
(`ft.db`, `archivos/` y `secret_key`). Con el sistema cerrado en ambas computadoras, copia la
carpeta `instance` completa a la misma ubicación dentro de la carpeta del sistema en la otra
máquina (USB o nube privada). Usuario y contraseña viajan con ella. Esa carpeta es también lo
que hay que respaldar.

## Desarrollo manual (sin el launcher)

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

La base de datos se guarda en `instance/ft.db` (no se sube al repositorio).
