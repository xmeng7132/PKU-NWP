#!/bin/bash
#SBATCH -J adv-drm-4km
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
unset SLURM_MEM_PER_NODE SLURM_MEM_PER_GPU
export I_MPI_HYDRA_BOOTSTRAP=slurm
(cd "$r"; sha256sum -c perturbation.sha256)
ads=(weno5 odd5);closures=(tke drm0 drm1 drm2 drm3 drm4)
name=4km_${ads[$((idx/6))]}_${closures[$((idx%6))]}
prefix=;target=21600
if [ "$mode" = smoke ]; then prefix=smoke_;target=300;fi
cd "$r/${prefix}${name}"
test ! -e cm1.log
mpirun -np 32 "$r/../resolution_sweep_v2/build/run/cm1.exe" > cm1.log 2>&1
grep -q 'Program terminated normally' cm1.log
module load apps/anaconda3/2023.09
python "$r/../verify_output.py" "$PWD" "$target" > verification.log
