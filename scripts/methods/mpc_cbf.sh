#!/bin/bash
# MPC-CBF safety layer. Run via run_all.sh.
METHOD=mpc_cbf

python "$RUN_SIM" \
    +simulation=$CHALLENGE \
    planner=diffusion_planner \
    planner.diffusion_planner.config.args_file=$ARGS_FILE \
    planner.diffusion_planner.ckpt_path=$CKPT_FILE \
    planner.diffusion_planner.vis.dir=reactive/$METHOD \
    planner.diffusion_planner.vis.enabled=$VIZ_ENABLE \
    scenario_builder=$SCENARIO_BUILDER \
    scenario_filter=$SPLIT \
    job_name=${CHALLENGE}_$METHOD \
    verbose=true \
    $DIST_ARG \
    distributed_mode='SINGLE_NODE' \
    enable_simulation_progress_bar=true \
    hydra.searchpath="[pkg://diffusion_planner.config.scenario_filter, pkg://diffusion_planner.config, pkg://nuplan.planning.script.config.common, pkg://nuplan.planning.script.experiments  ]" \
    hydra.run.dir=. hydra.output_subdir=null \
    +hydra.job.chdir=False \
    planner.diffusion_planner.config.cbf.enabled=true \
    planner.diffusion_planner.config.cbf.mpc_cbf=true \
    ego_controller=action_replay_controller

echo; echo "=== METRIC SCORES: $METHOD ==="
python3 "$DIFFUSION_PLANNER/scripts/show_metric_scores.py" "$NUPLAN_EXP_ROOT/exp/simulation/${CHALLENGE}_$METHOD"
