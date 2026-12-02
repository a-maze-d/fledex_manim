#!/usr/bin/env bash
# Copyright 2026, Matthias Reik <fledex@reik.org>
#
# SPDX-License-Identifier: Apache-2.0

set -euo pipefail

if [[ -f ./.venv/bin/activate ]]; then
  # shellcheck disable=SC1091
  source ./.venv/bin/activate
fi

# Fast iteration variant: manim -pql scene.py BusLedScene
manim -pqh scene.py BusLedScene
