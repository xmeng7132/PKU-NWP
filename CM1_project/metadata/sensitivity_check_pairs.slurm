#!/bin/bash
#SBATCH -J nwp-sens-pairs
#SBATCH -p wzhcnormal
#SBATCH -N 1
#SBATCH -n 1
#SBATCH --mem=2G
#SBATCH -t 00:10:00
#SBATCH -o pairs-%j.out
set -eo pipefail
source /etc/profile.d/modules.sh
module load apps/anaconda3/2023.09
python verify_pairs.py
