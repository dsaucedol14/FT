# FT — Sistema del consultorio

Sistema local de expedientes para el consultorio de rehabilitación de Sandra Cruz Hernández
(LTF, Cédula 12304509, Certificación Kinesiotape MX-1-141-6158, Técnicas de Osteopatía en
Extremidades TOEXPU111916).

Incluye: expediente de pacientes buscable, historia clínica, notas de evolución por sesión,
agenda de citas, y generación de PDF (consentimiento informado, historia clínica, bitácora de
asistencia) listos para imprimir y firmar.

## Primer uso

1. Instala [Python 3.11+](https://www.python.org/downloads/) si no lo tienes.
2. Doble clic en `iniciar.command`. La primera vez instalará todo lo necesario (puede tardar
   unos minutos); las siguientes veces abrirá directo.
3. Se abrirá el navegador en `http://127.0.0.1:5000`.
4. Usuario y contraseña iniciales se muestran en la terminal la primera vez que se crea la base
   de datos (usuario `sandra`). Entra a "Contraseña" en el menú para cambiarla.

## Desarrollo manual (sin el launcher)

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

La base de datos se guarda en `instance/ft.db` (no se sube al repositorio).
