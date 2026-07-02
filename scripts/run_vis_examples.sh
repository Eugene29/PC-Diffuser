#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"          # parent repo root
export DIFFUSION_PLANNER="$REPO_ROOT/diffusion-planner-cbf"
export NUPLAN_DEVKIT_ROOT="$REPO_ROOT/nuplan-devkit"
export NUPLAN_DATA_ROOT="<NUPLAN_DATA_ROOT>"  # "/home/usr/data"
export NUPLAN_MAPS_ROOT="<NUPLAN_MAPS_ROOT>"  # "$NUPLAN_DATA_ROOT/nuplan-v1.1/maps"
export NUPLAN_EXP_ROOT="<NUPLAN_EXP_ROOT>"    # "$NUPLAN_DEVKIT_ROOT/exp"

export HYDRA_FULL_ERROR=1
export VERBOSE=0
export VIZ_ENABLE=true  # {true, false}

export DIFFUSION_PLANNER
export CHALLENGE="closed_loop_reactive_agents"
# export SPLIT="full_ego_collision"
export SPLIT="vis_example"
export SCENARIO_BUILDER="nuplan"
export DIST_ARG="worker=sequential"
export ARGS_FILE="$DIFFUSION_PLANNER/checkpoints/args.json"
export CKPT_FILE="$DIFFUSION_PLANNER/checkpoints/model.pth"
export RUN_SIM="$NUPLAN_DEVKIT_ROOT/nuplan/planning/script/run_simulation.py"
export LOG_DIR="$DIFFUSION_PLANNER/logs/$(date +%-m-%-d)"

TS=$(date +%H-%M-%S)
CUDA_VISIBLE_DEVICES=0 bash "$REPO_ROOT/scripts/methods/vanilla.sh"
CUDA_VISIBLE_DEVICES=0 bash "$REPO_ROOT/scripts/methods/vanilla.sh"        &> "$LOG_DIR/${TS}_vanilla.log" &
CUDA_VISIBLE_DEVICES=1 bash "$REPO_ROOT/scripts/methods/mpc_cbf.sh"        &> "$LOG_DIR/${TS}_mpc_cbf.log" &
CUDA_VISIBLE_DEVICES=2 bash "$REPO_ROOT/scripts/methods/safe_diffuser.sh"  &> "$LOG_DIR/${TS}_safe_diffuser.log" &
CUDA_VISIBLE_DEVICES=3 bash "$REPO_ROOT/scripts/methods/guidance_demo.sh"  &> "$LOG_DIR/${TS}_classifier_guidance.log" &
CUDA_VISIBLE_DEVICES=4 bash "$REPO_ROOT/scripts/methods/pc_diffuser.sh"    &> "$LOG_DIR/${TS}_pc_diffuser.log" &
wait