#!/bin/bash
export LC_ALL=C
if ! type module >/dev/null 2>&1; then source /etc/profile.d/modules.sh; fi
module purge
module load compiler/intel/2021.3.0
module load mpi/intelmpi/2021.3.0
module load mathlib/netcdf/4.4.1/intel
export NETCDF=$(nf-config --prefix)
export OMP_NUM_THREADS=1 I_MPI_PIN_RESPECT_CPUSET=1 I_MPI_FABRICS=shm
ulimit -s unlimited
