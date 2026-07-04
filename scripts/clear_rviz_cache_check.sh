#!/usr/bin/env bash
set -euo pipefail

ts="$(date +%Y%m%d_%H%M%S)"

if [ -d "$HOME/.cache/mesa_shader_cache" ]; then
  mv "$HOME/.cache/mesa_shader_cache" "$HOME/.cache/mesa_shader_cache.bak_$ts"
  echo "Backed up Mesa shader cache to: $HOME/.cache/mesa_shader_cache.bak_$ts"
else
  echo "Mesa shader cache does not exist."
fi

if [ -f "$HOME/.rviz/persistent_settings" ]; then
  mv "$HOME/.rviz/persistent_settings" "$HOME/.rviz/persistent_settings.bak_$ts"
  echo "Backed up RViz persistent settings to: $HOME/.rviz/persistent_settings.bak_$ts"
else
  echo "RViz persistent_settings does not exist."
fi

echo
echo "Now start a fresh roscore and RViz again. If RViz stops crashing after this,"
echo "the cause was likely Mesa shader cache or RViz persistent state."
