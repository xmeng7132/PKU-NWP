#!/bin/bash
#SBATCH --job-name=nwp-paper-1km
#SBATCH --partition=wzhcnormal
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --time=06:00:00
#SBATCH --array=0-3%4
#SBATCH --output=formal-1km-%A_%a.out
set -eo pipefail
root=$SLURM_SUBMIT_DIR
source "$root/environment.sh"
(cd "$root"; sha256sum -c SOURCE.sha256; sha256sum -c executable.sha256)
cases=(1km_weno5_tke 1km_odd5_tke 1km_even6_b0_tke 1km_even6_b004_tke)
cd "$root/${cases[$SLURM_ARRAY_TASK_ID]}"
test ! -e cm1.log
mpirun -np "$SLURM_NTASKS" "$root/author_cm1r19.7-DRM/run/cm1.exe" > cm1.log 2>&1
grep -q 'Program terminated normally' cm1.log
module load apps/anaconda3/2023.09
python "$root/verify_output.py" "$PWD" 21600 > verification.log
