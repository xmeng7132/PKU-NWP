#!/bin/bash
#SBATCH --job-name=nwp-sens-smoke
#SBATCH --partition=wzhcnormal
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH --time=00:30:00
#SBATCH --array=0-3%4
#SBATCH --output=smoke-%A_%a.out
set -eo pipefail
root=$SLURM_SUBMIT_DIR
source "$root/../environment.sh"
(cd "$root/.."; sha256sum -c SOURCE.sha256)
(cd "$root"; sha256sum -c seeded_executable.sha256)
cases=(smoke_1km_y240_weno5_tke smoke_1km_y240_weno5_drm2 smoke_2km_y240_weno5_tke smoke_2km_y240_weno5_drm2)
cd "$root/${cases[$SLURM_ARRAY_TASK_ID]}"
test ! -e cm1.log
mpirun -np "$SLURM_NTASKS" "$root/build/run/cm1.exe" > cm1.log 2>&1
grep -q 'Program terminated normally' cm1.log
module load apps/anaconda3/2023.09
python "$root/../verify_output.py" "$PWD" 60 > verification.log
