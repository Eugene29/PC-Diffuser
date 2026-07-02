#!/usr/bin/env python3
"""
Script to display the 8 individual metric scores from nuPlan evaluation results.
"""
import argparse
import pandas as pd
import sys
import json
from pathlib import Path
import os

def display_metric_scores(aggregator_parquet_path):
    """
    Display the 8 individual metric scores from the aggregated metrics file.

    Args:
        aggregator_parquet_path: Path to the weighted average aggregator parquet file
    """
    # Read the aggregated metrics
    df = pd.read_parquet(aggregator_parquet_path)

    # The 8 metrics used in scoring
    weighted_metrics = [
        'ego_progress_along_expert_route',
        'time_to_collision_within_bound',
        'speed_limit_compliance',
        'ego_is_comfortable'
    ]

    multiplier_metrics = [
        'no_ego_at_fault_collisions',
        'drivable_area_compliance',
        'ego_is_making_progress',
        'driving_direction_compliance'
    ]

    relevant_metrics = {x for x in weighted_metrics + multiplier_metrics}

    # Get the final score row
    final_row = df[df['scenario_type'] == 'final_score']

    if final_row.empty:
        print("Error: Could not find final_score row in the aggregated metrics")
        return

    print("=" * 80)
    print("DIFFUSION PLANNER - Evaluation Metric Scores")
    print("=" * 80)
    print(f"\nExperiment: {Path(aggregator_parquet_path).parent.parent.name}")
    print(f"Planner: {final_row['planner_name'].values[0]}")
    print(f"Total Scenarios: {int(final_row['num_scenarios'].values[0])}")
    print(f"\n{'='*80}")
    print("WEIGHTED AVERAGE METRICS (with weights)")
    print("=" * 80)

    for i, metric in enumerate(weighted_metrics, 1):
        if metric in df.columns:
            value = final_row[metric].values[0]
            if pd.notna(value):
                # Get weight from config
                weights = {
                    'ego_progress_along_expert_route': 5.0,
                    'time_to_collision_within_bound': 5.0,
                    'speed_limit_compliance': 4.0,
                    'ego_is_comfortable': 2.0
                }
                weight = weights.get(metric, 1.0)
                print(f"{i}. {metric:45s}: {value:.4f} (weight: {weight})")
            else:
                print(f"{i}. {metric:45s}: None")

    print(f"\n{'='*80}")
    print("MULTIPLIER METRICS (binary/categorical)")
    print("=" * 80)

    for i, metric in enumerate(multiplier_metrics, 5):
        if metric in df.columns:
            value = final_row[metric].values[0]
            if pd.notna(value):
                print(f"{i}. {metric:45s}: {value:.4f}")
            else:
                print(f"{i}. {metric:45s}: None")

    print(f"\n{'='*80}")
    print("FINAL COMPOSITE SCORE")
    print("=" * 80)

    final_score = final_row['score'].values[0]
    print(f"\nFinal Score: {final_score:.6f}")

    print(f"\n{'='*80}")
    print("FORMULA:")
    print("  Weighted Avg = (5.0*M1 + 5.0*M2 + 4.0*M3 + 2.0*M4) / 16.0")
    print("  Final Score = Weighted Avg × M5 × M6 × M7 × M8")
    print("=" * 80)

def get_score(parquet_path):
    """Extract final score from a parquet file. Returns None on failure."""
    try:
        df = pd.read_parquet(parquet_path)
        final_row = df[df['scenario_type'] == 'final_score']
        if final_row.empty:
            return None
        return final_row['score'].values[0]
    except Exception:
        return None


def find_best(search_dir):
    """Scan all model_* dirs under search_dir, return the one with highest score."""
    search_dir = Path(search_dir)
    print(f"search_dir: {search_dir}", flush=True)
    if not search_dir.is_dir():
        print(f"Error: '{search_dir}' is not a directory")
        sys.exit(1)

    model_dirs = sorted(search_dir.glob("model_*"))
    if not model_dirs:
        print(f"Error: No model_* directories found in '{search_dir}'")
        sys.exit(1)

    results = []
    for md in model_dirs:
        parquets = list(md.glob("aggregator_metric/*.parquet"))
        if not parquets:
            continue
        score = get_score(parquets[0])
        if score is not None:
            results.append((md.name, score, parquets[0]))

    if not results:
        print("Error: No valid parquet files found in any model_* directory")
        sys.exit(1)

    results.sort(key=lambda x: x[1], reverse=True)

    print(f"{'='*80}")
    print(f"SCORES FOR TOP 5 MODELS IN: {search_dir}")
    print(f"{'='*80}")
    for name, score, _ in results[:5]:
        print(f"  {name:45s}  {score:.6f}")
    if len(results) > 5:
        print(f"  ... and {len(results) - 5} more models")
    print(f"{'='*80}")
    best_name, best_score, best_path = results[0]
    print(f"\nBest: {best_name}  (score: {best_score:.6f})\n")
    return best_path


def find_parquet(arg=None):
    exp_root = Path(os.environ["NUPLAN_EXP_ROOT"]) / "exp" / "simulation"

    if arg is None:
        # No argument: find most recent parquet
        parquet_files = list(exp_root.rglob("aggregator_metric/*.parquet"))
        if not parquet_files:
            print("Error: No aggregator parquet files found!")
            sys.exit(1)
        parquet_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        print(f"Found {len(parquet_files)} experiment(s). Showing most recent:\n")
        print(f"File: {parquet_files[0]}\n")
        return parquet_files[0]

    arg_path = Path(arg)

    # If it's already a parquet file path
    if arg_path.suffix == '.parquet' and arg_path.exists():
        return arg_path

    # If it's an existing directory, look for parquet inside it
    if arg_path.is_dir():
        parquet_files = list(arg_path.rglob("aggregator_metric/*.parquet"))
        if parquet_files:
            parquet_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            print(f"File: {parquet_files[0]}\n")
            return parquet_files[0]

    # If it's a name like "model_2026-03-01-04-24-10", search under exp_root
    if not arg_path.is_absolute() or not arg_path.exists():
        matches = list(exp_root.rglob(arg_path.name))
        dirs = [m for m in matches if m.is_dir()]
        if dirs:
            # Pick the most recently modified match
            dirs.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            parquet_files = list(dirs[0].rglob("aggregator_metric/*.parquet"))
            if parquet_files:
                print(f"Found: {dirs[0]}")
                print(f"File: {parquet_files[0]}\n")
                return parquet_files[0]

    print(f"Error: Could not find parquet file for '{arg}'")
    sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Display nuPlan evaluation metric scores")
    parser.add_argument("path", nargs="?", default=None, help="Model dir, parquet file, or model name")
    parser.add_argument("--best", metavar="DIR", help="Scan all model_* dirs in DIR and show the best")
    args = parser.parse_args()

    if args.best:
        parquet_path = find_best(args.best)
    else:
        parquet_path = find_parquet(args.path)
    display_metric_scores(parquet_path)