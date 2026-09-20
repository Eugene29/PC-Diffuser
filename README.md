<h1 align="center">PC-Diffuser: Path-Consistent Capsule CBF Safety Filtering for Diffusion-Based Trajectory Planner</h1>

<p align="center">
  Eugene Ku, <a href="https://yiweilyu-tamu.github.io/homepage/">Yiwei Lyu</a>
</p>

<p align="center">
  IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), 2026
</p>

<p align="center">
  <a href="https://arxiv.org/abs/2603.10330"><img src="https://img.shields.io/badge/arXiv-2603.10330-b31b1b.svg" alt="arXiv"></a>
  <a href="https://eugene29.github.io/PC-Diffuser_website/"><img src="https://img.shields.io/badge/Project-Page-blue" alt="Project Page"></a>
</p>

PC-Diffuser is a context-aware safeguarding mechanism that evaluates collision risk using a  capsule-distance barrier function that better reflects vehicle geometry. Based on this collision risk score, a path-consistent safety filter is applied which prevents geometric distortion from the nominal trajectory, minmizing invasive distribution shift from the learned model. PC-diffuser injects these safety-consistent corrections at every denoising step, enabling iterative, context-aware safeguarding instead of post-hoc repair.

<p align="center">
    <video src="https://eugene29.github.io/PC-Diffuser_website/static/videos/main_video.mp4" controls width="600"></video>
</p>

## Getting Started
### 1. Download data

Sign up at https://www.nuscenes.org/nuplan and download **nuPlan Val Split**.

Then set the data path appropriately in `run_all.sh` and `run_vis_examples.sh`. 

You may need to change the name of the data dir to trainval.

### 2. Set-up repo and environment
```
git clone --recursive https://github.com/Eugene29/PC-Diffuser.git

conda create -n pc-diffuser python=3.9 -y
conda activate pc-diffuser

# Install appropriate torch for your GPU
pip install torch==2.0.0+cu118 --extra-index-url https://download.pytorch.org/whl/cu118
pip install torchvision==0.15.1+cu118 --extra-index-url https://download.pytorch.org/whl/cu118

pip install "pip<24.1"
pip install --no-build-isolation grpcio==1.43.0
pip install -r requirements.txt

pip install -e nuplan-devkit
pip install -e diffusion-planner-cbf 

# download weights
mkdir -p diffusion-planner-cbf/checkpoints
wget -P diffusion-planner-cbf/checkpoints https://huggingface.co/ZhengYinan2001/Diffusion-Planner/resolve/main/args.json
wget -P diffusion-planner-cbf/checkpoints https://huggingface.co/ZhengYinan2001/Diffusion-Planner/resolve/main/model.pth
```

### 3. Run reproducers 
#### To reproduce the table 1 of our paper
`bash scripts/run_all.sh`

<img src="assets/table1.png" alt="Table 1 results" width="500">

#### To reproduce the figure 1 and supplementary visualizations
`bash scripts/run_vis_examples.sh`

Figure 1:
![alt text](assets/figure1.png)
Check out the video demo for other two comparison scenarios.

### 4. Key folders and files ###
1. Bulk of the safety related code lives in [Diffusion_Planner_CBF/diffusion_planner/safety](https://github.com/Eugene29/Diffusion_Planner_CBF/tree/986e675ed582783948b4d86364ffee021bbcf17f/diffusion_planner/safety) and [Diffusion_Planner_CBF/diffusion_planner/model/diffusion_utils/dpm_solver_pytorch.py](https://github.com/Eugene29/Diffusion_Planner_CBF/blob/986e675ed582783948b4d86364ffee021bbcf17f/diffusion_planner/model/diffusion_utils/dpm_solver_pytorch.py#L469)
2. For mpc-cbf and pc-diffuser, we implemented a custom action replay tracker so that CBF's action output is not overriden by nuplan's controller. Check out [nuplan-devkit/nuplan/planning/simulation/controller/tracker/action_replay_tracker.py](https://github.com/Eugene29/nuplan-devkit/blob/335637002af3230067d3e63a16a6bbe99a5eb903/nuplan/planning/simulation/controller/tracker/action_replay_tracker.py)

## Bibtex
If you find our paper and code useful, please cite our paper as:

```
@inproceedings{ku2026pc,
  title={PC-Diffuser: Path-Consistent Capsule CBF Safety Filtering for Diffusion-Based Trajectory Planner},
  author={Ku, Eugene and Lyu, Yiwei},
  booktitle={2026 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)},
  year={2026}
}
```

## Acknowledgement
PC-Diffuser is greatly inspired by the following outstanding contributions to the open-source community: nuplan-devkit, Diffusion-Planner, tuplan_garage, pluto, DiT, dpm-solver.

## Questions?
Feel free to open an issue for any requests or issues you are experiencing.
