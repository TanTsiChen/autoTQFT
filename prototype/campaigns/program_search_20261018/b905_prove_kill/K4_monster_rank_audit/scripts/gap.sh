#!/bin/zsh
# Invoke only the installed GAP runtime; no K1 scripts or data are used.
set -eu
cd "${0:A:h:h}"
source "$HOME/miniforge3/etc/profile.d/conda.sh"
conda activate instrMCPdev
export DYLD_LIBRARY_PATH="$CONDA_PREFIX/lib/python3.11/site-packages/symengine.dylibs:$CONDA_PREFIX/lib"
exec ../K1/gap/bin/gap -A -l ../K1/gap/share/gap "$@"
