#!/bin/sh
# Bakes all artwork, a few items at a time.
cd "$(dirname "$0")" && printf '%s\n' hero desserts ny-pepperoni ny-dolce ny-rocoto ny-meat roman-cheese roman-dolce roman-rocoto roman-margherita roman-veggie roman-pepperoni pesto prosciutto mortadella porchetta | xargs -P "$(nproc)" -n 1 python3 bake.py
