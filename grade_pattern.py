#!/usr/bin/env python3
"""
CLI tool to grade ChatGarment patterns using measurement tables
"""

import argparse
import json
from pathlib import Path
from grading_engine import PatternGrader, MeasurementTable


def load_size_chart(chart_path: str) -> MeasurementTable:
    """Load size chart from JSON file"""
    with open(chart_path, 'r') as f:
        data = json.load(f)
    
    return MeasurementTable(
        sizes=data['sizes'],
        base_size=data['base_size'],
        measurements=data['measurements'],
        units=data.get('units', 'cm')
    )


def main():
    parser = argparse.ArgumentParser(
        description='Grade ChatGarment patterns to multiple sizes'
    )
    parser.add_argument(
        '--pattern',
        required=True,
        help='Path to ChatGarment output JSON (base size pattern)'
    )
    parser.add_argument(
        '--size-chart',
        required=True,
        help='Path to size measurement table JSON'
    )
    parser.add_argument(
        '--garment-type',
        choices=['top', 'bottom', 'dress'],
        default='top',
        help='Type of garment (affects grading rules)'
    )
    parser.add_argument(
        '--output-dir',
        default='graded_patterns',
        help='Output directory for graded patterns'
    )
    parser.add_argument(
        '--sizes',
        nargs='+',
        help='Specific sizes to grade (default: all sizes in chart)'
    )
    
    args = parser.parse_args()
    
    # Load inputs
    print(f"Loading size chart: {args.size_chart}")
    size_chart = load_size_chart(args.size_chart)
    
    print(f"Loading base pattern: {args.pattern}")
    grader = PatternGrader(size_chart, garment_type=args.garment_type)
    base_pattern = grader.load_pattern(args.pattern)
    
    # Determine which sizes to grade
    target_sizes = args.sizes if args.sizes else size_chart.sizes
    
    print(f"\nGrading from base size '{size_chart.base_size}' to sizes: {', '.join(target_sizes)}")
    print(f"Garment type: {args.garment_type}\n")
    
    # Grade patterns
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    for size in target_sizes:
        if size not in size_chart.sizes:
            print(f"⚠ Skipping {size} - not in size chart")
            continue
        
        print(f"  Grading {size}...", end=' ')
        graded = grader.grade_pattern(base_pattern, size)
        
        output_path = output_dir / f"pattern_{size}.json"
        grader.save_graded_pattern(graded, str(output_path))
        print(f"✓ Saved to {output_path}")
    
    print(f"\n✓ Successfully graded {len(target_sizes)} patterns")
    print(f"Output directory: {output_dir.absolute()}")


if __name__ == '__main__':
    main()
