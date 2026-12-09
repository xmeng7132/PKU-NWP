#!/bin/bash
#SBATCH --job-name=nwp-paper-extra
#SBATCH --partition=wzhcnormal
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --time=06:00:00
#SBATCH --array=0-14%15
#SBATCH --output=extra-%A_%a.out
set -eo pipefail
root=$SLURM_SUBMIT_DIR
source "$root/environment.sh"
(cd "$root"; sha256sum -c SOURCE.sha256; sha256sum -c executable.sha256)
cases=(4km_even6_b002_tke 4km_even6_b008_tke 4km_even6_b024_tke 4km_weno5_drm0 4km_weno5_drm2 4km_odd5_drm0 4km_odd5_drm2 4km_weno5_nosgs 1km_even6_b002_tke 1km_even6_b008_tke 1km_even6_b024_tke 1km_weno5_drm0 1km_weno5_drm2 1km_odd5_drm0 1km_odd5_drm2)
cd "$root/${cases[$SLURM_ARRAY_TASK_ID]}"
test ! -e cm1.log
mpirun -np "$SLURM_NTASKS" "$root/author_cm1r19.7-DRM/run/cm1.exe" > cm1.log 2>&1
grep -q 'Program terminated normally' cm1.log
module load apps/anaconda3/2023.09
python "$root/verify_output.py" "$PWD" 21600 > verification.log
