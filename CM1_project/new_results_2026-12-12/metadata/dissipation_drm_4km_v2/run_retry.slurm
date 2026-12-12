#!/bin/bash
#SBATCH -J beta-drm-4km
#SBATCH -p wzhcnormal
#SBATCH -N 1
#SBATCH -n 32
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH -t 24:00:00
#SBATCH -o run-%A_%a.out
set -eo pipefail
r=$SLURM_SUBMIT_DIR
mode=${1:-smoke};idx=$SLURM_ARRAY_TASK_ID
source "$r/../environment.sh"
# Avoid conflicting resource variables inherited from a submitting compute job.
unset SLURM_MEM_PER_NODE SLURM_MEM_PER_GPU
export I_MPI_HYDRA_BOOTSTRAP=slurm
(cd "$r"; sha256sum -c perturbation.sha256)
betas=(0 002 004 008 024);closures=(tke drm0 drm1 drm2 drm3 drm4)
np=32;target=21600;prefix=
if [ "$idx" -eq 30 ]; then name=4km_even6_b0_tke;prefix=alt_;np=16;target=300
elif [ "$idx" -eq 31 ]; then name=4km_even6_b004_drm4;prefix=alt_;np=16;target=300
else name=4km_even6_b${betas[$((idx/6))]}_${closures[$((idx%6))]}; if [ "$mode" = smoke ]; then prefix=smoke_;target=300;fi
fi
cd "$r/${prefix}${name}"
test ! -e cm1.log
mpirun -np "$np" "$r/../resolution_sweep_v2/build/run/cm1.exe" > cm1.log 2>&1
grep -q 'Program terminated normally' cm1.log
module load apps/anaconda3/2023.09
python "$r/../verify_output.py" "$PWD" "$target" > verification.log
