# Quick Usage Example

## Step 1: Prepare Your Size Chart

Copy the template and fill in your retailer's measurements:

```bash
cp size_chart_template.json my_retailer_sizes.json
# Edit my_retailer_sizes.json with your actual measurements
```

## Step 2: Run ChatGarment

Get your base pattern from ChatGarment (e.g., size M):

```bash
# Run ChatGarment on your garment image
python ../ChatGarment/scripts/evaluate_garment_v2_textgen_1float.py \
  --image garment.jpg \
  --output base_pattern_M.json
```

## Step 3: Grade to All Sizes

```bash
python grade_pattern.py \
  --pattern base_pattern_M.json \
  --size-chart my_retailer_sizes.json \
  --garment-type top \
  --output-dir graded_output/
```

**Output:**
```
graded_output/
├── pattern_XS.json
├── pattern_S.json
├── pattern_M.json
├── pattern_L.json
├── pattern_XL.json
└── pattern_XXL.json
```

## Step 4 (Optional): Grade to Specific Sizes Only

```bash
python grade_pattern.py \
  --pattern base_pattern_M.json \
  --size-chart my_retailer_sizes.json \
  --garment-type top \
  --sizes S M L XL
```

---

## Python API Usage

```python
from grading_engine import PatternGrader, MeasurementTable
import json

# Load size chart
with open('my_retailer_sizes.json') as f:
    data = json.load(f)

size_chart = MeasurementTable(
    sizes=data['sizes'],
    base_size=data['base_size'],
    measurements=data['measurements']
)

# Initialize grader
grader = PatternGrader(size_chart, garment_type='top')

# Load base pattern
base_pattern = grader.load_pattern('base_pattern_M.json')

# Grade to specific size
pattern_L = grader.grade_pattern(base_pattern, 'L')
grader.save_graded_pattern(pattern_L, 'pattern_L.json')

# Or grade to all sizes at once
all_patterns = grader.grade_to_all_sizes(base_pattern)
for size, pattern in all_patterns.items():
    grader.save_graded_pattern(pattern, f'output/pattern_{size}.json')
```

---

## What You Need

1. **ChatGarment output** - Base pattern JSON (any size, we'll scale from it)
2. **Size chart JSON** - Your retailer's measurement table
3. **Garment type** - `top`, `bottom`, or `dress`

That's it!
