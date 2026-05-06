#!/usr/bin/env python3
import json
import statistics
from pathlib import Path
import sys

def aggregate_benchmark(iteration_dir, skill_name):
    iteration_path = Path(iteration_dir)

    # Find all eval directories
    eval_dirs = sorted([d for d in iteration_path.iterdir() if d.is_dir() and d.name.startswith('eval-')])

    with_skill_results = []
    without_skill_results = []

    for eval_dir in eval_dirs:
        # Read metadata
        with open(eval_dir / 'eval_metadata.json') as f:
            metadata = json.load(f)

        # Read grading results for both configurations
        for config_type, results_list in [('with_skill', with_skill_results), ('without_skill', without_skill_results)]:
            grading_file = eval_dir / config_type / 'grading.json'

            if grading_file.exists():
                with open(grading_file) as f:
                    grading = json.load(f)

                # Calculate pass rate (percent of assertions passed)
                total_assertions = len(grading.get('expectations', []))
                passed_assertions = sum(1 for e in grading.get('expectations', []) if e.get('passed', False))
                pass_rate = (passed_assertions / total_assertions * 100) if total_assertions > 0 else 0

                results_list.append({
                    'eval_id': metadata['eval_id'],
                    'eval_name': metadata['eval_name'],
                    'score': grading.get('score', 0),
                    'pass_rate': pass_rate
                })

    # Calculate aggregate statistics
    def calc_stats(results, metric):
        values = [r[metric] for r in results]
        if not values:
            return {'mean': 0, 'stddev': 0, 'min': 0, 'max': 0}
        return {
            'mean': statistics.mean(values),
            'stddev': statistics.stdev(values) if len(values) > 1 else 0,
            'min': min(values),
            'max': max(values)
        }

    benchmark = {
        'skill_name': skill_name,
        'total_evals': len(eval_dirs),
        'configurations': [
            {
                'name': 'with_skill',
                'description': f'Evaluations with the {skill_name} skill loaded',
                'score': calc_stats(with_skill_results, 'score'),
                'pass_rate': calc_stats(with_skill_results, 'pass_rate'),
                'results': with_skill_results
            },
            {
                'name': 'without_skill',
                'description': 'Evaluations without any skill (base model)',
                'score': calc_stats(without_skill_results, 'score'),
                'pass_rate': calc_stats(without_skill_results, 'pass_rate'),
                'results': without_skill_results
            }
        ]
    }

    # Calculate deltas
    if with_skill_results and without_skill_results:
        benchmark['delta'] = {
            'score': benchmark['configurations'][0]['score']['mean'] - benchmark['configurations'][1]['score']['mean'],
            'pass_rate': benchmark['configurations'][0]['pass_rate']['mean'] - benchmark['configurations'][1]['pass_rate']['mean']
        }

    # Write benchmark.json
    benchmark_file = iteration_path / 'benchmark.json'
    with open(benchmark_file, 'w') as f:
        json.dump(benchmark, f, indent=2)

    # Generate markdown summary
    generate_markdown_summary(benchmark, iteration_path / 'benchmark.md')

    print(f"Benchmark written to {benchmark_file}")
    print(f"\nSummary:")
    print(f"  With skill:    Score {benchmark['configurations'][0]['score']['mean']:.1f} ± {benchmark['configurations'][0]['score']['stddev']:.1f}")
    print(f"  Without skill: Score {benchmark['configurations'][1]['score']['mean']:.1f} ± {benchmark['configurations'][1]['score']['stddev']:.1f}")
    print(f"  Delta:         {benchmark.get('delta', {}).get('score', 0):.1f} points")

def generate_markdown_summary(benchmark, output_file):
    """Generate a markdown summary of the benchmark."""
    md = f"""# {benchmark['skill_name']} Evaluation Benchmark

## Summary

Total evaluations: {benchmark['total_evals']}

| Configuration | Score | Pass Rate |
|--------------|-------|-----------|
| With skill   | {benchmark['configurations'][0]['score']['mean']:.1f} ± {benchmark['configurations'][0]['score']['stddev']:.1f} | {benchmark['configurations'][0]['pass_rate']['mean']:.1f}% |
| Without skill | {benchmark['configurations'][1]['score']['mean']:.1f} ± {benchmark['configurations'][1]['score']['stddev']:.1f} | {benchmark['configurations'][1]['pass_rate']['mean']:.1f}% |
| **Delta** | **{benchmark.get('delta', {}).get('score', 0):.1f}** | **{benchmark.get('delta', {}).get('pass_rate', 0):.1f}%** |

## Per-Evaluation Results

"""

    # Add per-eval comparison
    with_skill_results = {r['eval_id']: r for r in benchmark['configurations'][0]['results']}
    without_skill_results = {r['eval_id']: r for r in benchmark['configurations'][1]['results']}

    md += "| Eval | Name | With Skill | Without Skill | Delta |\n"
    md += "|------|------|------------|---------------|-------|\n"

    for eval_id in sorted(with_skill_results.keys()):
        ws = with_skill_results.get(eval_id, {})
        wo = without_skill_results.get(eval_id, {})
        delta = ws.get('score', 0) - wo.get('score', 0)
        md += f"| {eval_id} | {ws.get('eval_name', '')} | {ws.get('score', 0):.0f} | {wo.get('score', 0):.0f} | {delta:+.0f} |\n"

    with open(output_file, 'w') as f:
        f.write(md)

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: aggregate_benchmark.py <iteration_dir> <skill_name>", file=sys.stderr)
        sys.exit(1)

    aggregate_benchmark(sys.argv[1], sys.argv[2])
