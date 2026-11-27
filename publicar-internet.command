#!/bin/bash
# Publica el sistema en internet con un túnel rápido de Cloudflare (la dirección cambia en cada arranque).
# Cerrar esta ventana corta el acceso desde internet; el sistema sigue disponible en esta computadora.
cd "$(dirname "$0")"
CLOUDFLARED="$HOME/.local/bin/cloudflared"

if [ ! -x "$CLOUDFLARED" ]; then
  echo "No encuentro cloudflared en $CLOUDFLARED."
  exit 1
fi

if ! curl -s -o /dev/null http://127.0.0.1:5050/login; then
  if [ ! -d venv ]; then
    python3 -m venv venv && ./venv/bin/pip install -q -r requirements.txt
  fi
  FT_NO_BROWSER=1 ./venv/bin/python app.py > /tmp/ft_server.log 2>&1 &
  sleep 3
fi

echo "Abriendo el túnel… (espera la línea con https://…trycloudflare.com)"
"$CLOUDFLARED" tunnel --no-autoupdate --url http://127.0.0.1:5050 2>&1 | while IFS= read -r linea; do
  case "$linea" in
    *trycloudflare.com*)
      url=$(echo "$linea" | grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com')
      [ -n "$url" ] && printf '\n  Dirección pública: %s\n  (deja esta ventana abierta)\n\n' "$url" ;;
  esac
done
