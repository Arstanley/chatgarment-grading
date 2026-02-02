# ChatGarment Grading

**Automatic size grading for ChatGarment sewing patterns**

Generate XS through XXL+ patterns from a single ChatGarment output using retailer measurement tables.

## Features

✅ **Multi-size grading** - One base pattern → all sizes  
✅ **Zone-based scaling** - Different body parts scale correctly (chest ≠ length)  
✅ **Garment-aware** - Tops, bottoms, and dresses follow proper grading rules  
✅ **Measurement table input** - Standard retailer format (JSON)  
✅ **Flexible base size** - Use any size as reference

## Quick Start

### 1. Install

```bash
git clone https://github.com/YOUR_USERNAME/chatgarment-grading.git
cd chatgarment-grading
```

No dependencies needed - pure Python 3 with NumPy.

### 2. Prepare Size Chart

Copy and edit the template:

```bash
cp size_chart_template.json my_sizes.json
# Edit my_sizes.json with your retailer's measurements
```

### 3. Get Base Pattern from ChatGarment

Run ChatGarment on your garment image to get the base pattern (any size).

### 4. Grade to All Sizes

```bash
python grade_pattern.py \
  --pattern chatgarment_output.json \
  --size-chart my_sizes.json \
  --garment-type top \
  --output-dir graded_patterns/
```

**Output:**
```
graded_patterns/
├── pattern_XS.json
├── pattern_S.json
├── pattern_M.json
├── pattern_L.json
├── pattern_XL.json
└── pattern_XXL.json
```

## How It Works

1. **ChatGarment** generates base sewing pattern (e.g., size M)
2. **You provide** measurement table with target sizes
3. **Grading engine**:
   - Identifies pattern zones (shoulder, chest, waist, sleeve, etc.)
   - Calculates scaling ratios from measurements
   - Applies zone-specific transformations
   - Outputs graded patterns

## Measurement Table Format

```json
{
  "sizes": ["XS", "S", "M", "L", "XL"],
  "base_size": "M",
  "units": "cm",
  "garment_type": "top",
  "measurements": {
    "XS": {
      "chest_width": 42.0,
      "waist_width": 35.0,
      "shoulder_width": 36.0,
      "sleeve_length": 58.0,
      "body_length": 60.0
    },
    "M": {
      "chest_width": 47.0,
      "waist_width": 39.0,
      "shoulder_width": 38.5,
      "sleeve_length": 60.5,
      "body_length": 63.0
    }
    ...
  }
}
```

See `size_chart_template.json` for complete example.

## Supported Measurements

### Tops
- `chest_width` - Half-chest measurement
- `waist_width` - Half-waist  
- `shoulder_width` - Across shoulders
- `sleeve_length` - Shoulder to cuff
- `body_length` - Nape to hem
- `neck_width` - Collar circumference / 2
- `armhole_depth` - Shoulder to underarm

### Bottoms
- `waist_width`, `hip_width`, `inseam`, `outseam`, `front_rise`, `back_rise`

### Dresses
- Combines top + bottom measurements

## Python API

```python
from grading_engine import PatternGrader, MeasurementTable
import json

# Load size chart
with open('my_sizes.json') as f:
    data = json.load(f)

size_chart = MeasurementTable(
    sizes=data['sizes'],
    base_size=data['base_size'],
    measurements=data['measurements']
)

# Grade pattern
grader = PatternGrader(size_chart, garment_type='top')
base_pattern = grader.load_pattern('chatgarment_output.json')

# Single size
pattern_L = grader.grade_pattern(base_pattern, 'L')

# All sizes
all_patterns = grader.grade_to_all_sizes(base_pattern)
```

## CLI Usage

```bash
python grade_pattern.py --help
```

**Options:**
- `--pattern` - ChatGarment output JSON (required)
- `--size-chart` - Measurement table JSON (required)
- `--garment-type` - `top`, `bottom`, or `dress` (default: `top`)
- `--output-dir` - Output directory (default: `graded_patterns`)
- `--sizes` - Specific sizes to grade (default: all in chart)

## Examples

See `USAGE_EXAMPLE.md` for detailed examples.

## How Grading Works

The fashion industry uses **size grading** to scale a base pattern to multiple sizes. This isn't simple uniform scaling - different body parts grow at different rates:

- **Width (chest, waist):** ~2.5cm per size
- **Length (body, sleeve):** ~1.25-1.5cm per size  
- **Shoulder:** ~1.25cm per size
- **Neck:** ~0.5cm per size (grows slower!)

This tool applies these industry-standard rules (customizable) to ChatGarment's 2D sewing patterns.

## Requirements

- Python 3.7+
- NumPy
- ChatGarment (for generating base patterns)

## About ChatGarment

[ChatGarment](https://github.com/your-chatgarment-link) is a vision-language model that generates sewing patterns from garment images.

This grading tool extends ChatGarment by enabling multi-size pattern generation from a single base output.

## License

MIT License - see LICENSE file

## Contributing

PRs welcome! Areas for improvement:
- More sophisticated zone detection
- Support for more garment types
- Integration with pattern visualization
- Batch processing workflows

## Citation

If you use this in research, please cite ChatGarment:

```
@article{chatgarment2024,
  title={ChatGarment: Garment Estimation, Generation and Editing via Large Language Models},
  author={...},
  journal={...},
  year={2024}
}
```

---

**Made for makers, designers, and garment tech enthusiasts** 🧵
