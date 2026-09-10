#!/bin/sh
set -e

python3 -m src.bot.webhook set

exec "$@"
