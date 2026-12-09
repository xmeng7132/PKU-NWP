#!/bin/bash
#SBATCH -J nwp-200m-ref
#SBATCH -p wzhcnormal
#SBATCH -N 16
#SBATCH -n 512
#SBATCH --ntasks-per-node=32
#SBATCH --cpus-per-task=1
#SBATCH -t 14-00:00:00
#SBATCH -o reference-200m-%j.out
set -eo pipefail
root=$SLURM_SUBMIT_DIR
source "$root/environment.sh"
cm1_runtime_ld=$LD_LIBRARY_PATH
module unload mpi/intelmpi/2021.3.0
module load mpi/intelmpi/2018.4.274
export LD_LIBRARY_PATH="$LD_LIBRARY_PATH:$cm1_runtime_ld"
export I_MPI_FABRICS=shm:tcp
unset I_MPI_PMI_LIBRARY
unset I_MPI_SHM FI_PROVIDER I_MPI_OFI_PROVIDER FI_PROVIDER_PATH I_MPI_OFI_LIBRARY_INTERNAL
export I_MPI_DEBUG=5
(cd "$root"; sha256sum -c SOURCE.sha256; sha256sum -c executable.sha256)
cd "$root/200m_weno5_tke"
test ! -e cm1.log
mpi_runner=$(command -v mpirun)

"$mpi_runner" -ppn 32 -np 512 "$root/author_cm1r19.7-DRM/run/cm1.exe" > cm1.log 2>&1 &
model_pid=$!
/public/software/apps/anaconda3/2023.09/bin/python "$root/reduce_200m.py" "$PWD" "$model_pid" > reduction.log 2>&1 &
reduce_pid=$!
while kill -0 "$model_pid" 2>/dev/null; do
  if ! kill -0 "$reduce_pid" 2>/dev/null; then
    kill "$model_pid" 2>/dev/null || true
    wait "$reduce_pid"
    exit 1
  fi
  sleep 5
done
wait "$model_pid"
wait "$reduce_pid"
grep -q 'Program terminated normally' cm1.log
