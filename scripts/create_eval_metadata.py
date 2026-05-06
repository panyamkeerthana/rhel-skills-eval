#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path


def create_metadata_files(iteration_dir: Path):
    """
    Create eval_metadata.json files from evals.json or evals_full.json.

    Args:
        iteration_dir: Path to iteration directory containing evals file
    """
    # Try evals.json first, then evals_full.json
    evals_file = iteration_dir / 'evals.json'
    if not evals_file.exists():
        evals_file = iteration_dir / 'evals_full.json'

    if not evals_file.exists():
        print(f"Error: Neither evals.json nor evals_full.json found in {iteration_dir}", file=sys.stderr)
        sys.exit(1)

    print(f"Reading from: {evals_file}")

    # Read eval definitions
    with open(evals_file) as f:
        evals = json.load(f)

    # Create metadata files for each eval
    created = 0
    for eval_data in evals:
        eval_id = eval_data['eval_id']
        eval_dir = iteration_dir / f'eval-{eval_id}'

        if not eval_dir.exists():
            print(f"Warning: Directory {eval_dir} doesn't exist, skipping")
            continue

        # Support both evals.json (expected_behavior) and evals_full.json (eval_notes)
        criteria = eval_data.get('eval_notes') or eval_data.get('expected_behavior')

        metadata = {
            'eval_id': eval_data['eval_id'],
            'eval_name': eval_data['eval_name'],
            'prompt': eval_data['prompt'],
            'eval_notes': criteria
        }

        metadata_file = eval_dir / 'eval_metadata.json'
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)

        print(f"Created {metadata_file}")
        created += 1

    print(f"\nCreated {created} metadata files from {len(evals)} evaluations")


def main():
    parser = argparse.ArgumentParser(
        description="Create eval_metadata.json files for each evaluation"
    )
    parser.add_argument(
        "iteration_dir",
        type=Path,
        help="Path to the iteration directory containing evals_full.json"
    )

    args = parser.parse_args()

    if not args.iteration_dir.exists():
        print(f"Error: Directory not found: {args.iteration_dir}", file=sys.stderr)
        sys.exit(1)

    create_metadata_files(args.iteration_dir)


if __name__ == "__main__":
    main()
