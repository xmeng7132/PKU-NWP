#!/bin/bash
#SBATCH -J nwp-sens-build
#SBATCH -p wzhcnormal
#SBATCH -N 1
#SBATCH -n 32
#SBATCH --ntasks-per-node=32
#SBATCH -t 00:20:00
#SBATCH -o build-%j.out
set -eo pipefail
root=$SLURM_SUBMIT_DIR
source "$root/../environment.sh"
mkdir -p "$root/build/run"
test ! -d "$root/build/src"
cp -a "$root/../author_cm1r19.7-DRM/src" "$root/build/src"
cp "$root/init3d_seeded.F" "$root/build/src/init3d.F"
cd "$root/build/src"
make -j8 > "$root/build.log" 2>&1
cd "$root"
sha256sum build/run/cm1.exe init3d_seeded.F > seeded_executable.sha256
