#!/usr/bin/env python3
import json
import sys
from pathlib import Path


def create_grading_input(iteration_dir):
    """
    Create grading_input.json from evaluation results.

    Args:
        iteration_dir: Path to iteration directory containing evals.json
    """
    iteration_path = Path(iteration_dir)
    evals_file = iteration_path / 'evals.json'

    if not evals_file.exists():
        print(f"Error: {evals_file} not found", file=sys.stderr)
        sys.exit(1)

    # Read evals.json
    with open(evals_file) as f:
        evals = json.load(f)

    grading_input = []

    for eval_data in evals:
        eval_id = eval_data['eval_id']
        eval_name = eval_data['eval_name']
        prompt = eval_data['prompt']
        eval_notes = eval_data['eval_notes']

        # Process both configurations
        for config in ['with_skill', 'without_skill']:
            response_file = iteration_path / f'eval-{eval_id}' / config / 'outputs' / 'response.txt'

            if response_file.exists():
                with open(response_file) as f:
                    response = f.read().strip()

                grading_input.append({
                    'id': f'{eval_id}-{config}',
                    'eval_id': eval_id,
                    'eval_name': eval_name,
                    'config': config,
                    'prompt': prompt,
                    'response': response,
                    'eval_notes': eval_notes
                })
            else:
                print(f"Warning: {response_file} not found, skipping", file=sys.stderr)

    # Write grading_input.json
    output_file = iteration_path / 'grading_input.json'
    with open(output_file, 'w') as f:
        json.dump(grading_input, f, indent=2)

    print(f"Created {output_file}")
    print(f"Total entries: {len(grading_input)}")

    # Summary by config
    with_skill_count = len([e for e in grading_input if e['config'] == 'with_skill'])
    without_skill_count = len([e for e in grading_input if e['config'] == 'without_skill'])
    print(f"  with_skill: {with_skill_count}")
    print(f"  without_skill: {without_skill_count}")


def main():
    if len(sys.argv) != 2:
        print("Usage: create_grading_input.py <iteration_dir>", file=sys.stderr)
        sys.exit(1)

    iteration_dir = sys.argv[1]
    create_grading_input(iteration_dir)


if __name__ == '__main__':
    main()
