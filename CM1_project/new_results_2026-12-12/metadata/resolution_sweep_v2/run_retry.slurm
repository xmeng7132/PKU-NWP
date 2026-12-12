#!/bin/bash
#SBATCH -J sweep-v2
#SBATCH -p wzhcnormal
#SBATCH -N 1
#SBATCH -n 32
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH -t 48:00:00
#SBATCH -o run-%A_%a.out
set -eo pipefail
r=$SLURM_SUBMIT_DIR
mode=${1:-smoke}
source "$r/../environment.sh"
# Avoid conflicting resource variables inherited from a submitting compute job.
unset SLURM_MEM_PER_NODE SLURM_MEM_PER_GPU
export I_MPI_HYDRA_BOOTSTRAP=slurm
idx=$SLURM_ARRAY_TASK_ID
if [ "$idx" -eq 14 ]; then name=alt_1000m; np=16
elif [ "$idx" -eq 15 ]; then name=alt_4000m; np=15
else
 dxs=(1000 1500 2000 2500 3000 3500 4000)
 dx=${dxs[$((idx/2))]}; cls=tke; if [ $((idx%2)) -eq 1 ]; then cls=drm2; fi
 name=${dx}m_weno5_${cls}; np=32
 if [ "$dx" -eq 2000 ] || [ "$dx" -eq 4000 ]; then np=30; fi
fi
prefix=; target=21600
if [ "$mode" = smoke ]; then prefix=smoke_;target=60;fi
cd "$r/${prefix}${name}"
test ! -e cm1.log
mpirun -np "$np" "$r/build/run/cm1.exe" > cm1.log 2>&1
grep -q 'Program terminated normally' cm1.log
module load apps/anaconda3/2023.09
python "$r/../verify_output.py" "$PWD" "$target" > verification.log
