"""
Pattern Grading Engine for ChatGarment Outputs
Applies size grading to 2D sewing patterns based on measurement tables.
"""

import json
import numpy as np
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
from pathlib import Path


@dataclass
class MeasurementTable:
    """Size grading chart from retailer"""
    sizes: List[str]  # ['XS', 'S', 'M', 'L', 'XL', 'XXL']
    measurements: Dict[str, Dict[str, float]]  # {size: {measurement_name: value}}
    base_size: str  # Reference size (e.g., 'M')
    units: str = 'cm'  # 'cm' or 'inches'
    
    def get_grading_ratio(self, target_size: str, measurement_name: str) -> float:
        """Calculate grading ratio from base to target size"""
        base_value = self.measurements[self.base_size].get(measurement_name)
        target_value = self.measurements[target_size].get(measurement_name)
        
        if not base_value or not target_value:
            return 1.0
        
        return target_value / base_value


@dataclass
class GradingRules:
    """Grading rules for different garment types"""
    
    # Standard grading increments (in cm) per size step
    STANDARD_INCREMENTS = {
        'chest_width': 2.5,      # Half-chest per size
        'waist_width': 2.0,
        'hip_width': 2.5,
        'shoulder_width': 1.25,
        'sleeve_length': 1.25,
        'body_length': 1.5,
        'neck_width': 0.5,
        'armhole_depth': 0.6,
    }
    
    # Garment-specific zone mappings
    GARMENT_ZONES = {
        'top': {
            'chest': ['chest_width', 'armhole_depth'],
            'waist': ['waist_width'],
            'shoulder': ['shoulder_width'],
            'sleeve': ['sleeve_length'],
            'length': ['body_length'],
        },
        'bottom': {
            'waist': ['waist_width'],
            'hip': ['hip_width'],
            'leg': ['inseam', 'outseam'],
            'rise': ['front_rise', 'back_rise'],
        },
        'dress': {
            'chest': ['chest_width', 'armhole_depth'],
            'waist': ['waist_width'],
            'hip': ['hip_width'],
            'shoulder': ['shoulder_width'],
            'sleeve': ['sleeve_length'],
            'length': ['body_length'],
        }
    }


class PatternGrader:
    """Grade 2D sewing patterns based on measurement tables"""
    
    def __init__(self, measurement_table: MeasurementTable, garment_type: str = 'top'):
        self.measurements = measurement_table
        self.garment_type = garment_type
        self.rules = GradingRules()
        
    def load_pattern(self, pattern_path: str) -> Dict:
        """Load ChatGarment output pattern (GarmentCode JSON)"""
        with open(pattern_path, 'r') as f:
            return json.load(f)
    
    def identify_pattern_zones(self, pattern: Dict) -> Dict[str, List[int]]:
        """
        Identify which pattern points belong to which body zones.
        Uses heuristics based on point positions and panel names.
        """
        zones = {}
        
        # Extract panel info from ChatGarment output
        panels = pattern.get('panels', [])
        
        for panel_idx, panel in enumerate(panels):
            panel_name = panel.get('name', '').lower()
            vertices = panel.get('vertices', [])
            
            # Classify panel by name keywords
            if 'sleeve' in panel_name:
                zone = 'sleeve'
            elif 'collar' in panel_name or 'neck' in panel_name:
                zone = 'neck'
            elif 'shoulder' in panel_name:
                zone = 'shoulder'
            elif 'chest' in panel_name or 'bust' in panel_name:
                zone = 'chest'
            elif 'waist' in panel_name:
                zone = 'waist'
            elif 'hip' in panel_name:
                zone = 'hip'
            else:
                # Use Y-coordinate to guess zone (top = shoulder, bottom = hem)
                y_coords = [v[1] for v in vertices]
                avg_y = np.mean(y_coords)
                
                if avg_y < 0.3:  # Top third
                    zone = 'shoulder'
                elif avg_y < 0.6:  # Middle third
                    zone = 'chest'
                else:  # Bottom third
                    zone = 'waist'
            
            if zone not in zones:
                zones[zone] = []
            zones[zone].append(panel_idx)
        
        return zones
    
    def calculate_grading_vectors(self, target_size: str) -> Dict[str, Tuple[float, float]]:
        """
        Calculate X and Y grading factors for each zone.
        Returns: {zone_name: (x_scale, y_scale)}
        """
        grading_vectors = {}
        base_size = self.measurements.base_size
        
        zone_map = self.rules.GARMENT_ZONES.get(self.garment_type, {})
        
        for zone, measurement_names in zone_map.items():
            # Separate width and length measurements
            width_measurements = [m for m in measurement_names if 'width' in m or 'chest' in m or 'waist' in m or 'hip' in m]
            length_measurements = [m for m in measurement_names if 'length' in m or 'depth' in m]
            
            # Calculate average grading ratios
            x_scale = 1.0
            y_scale = 1.0
            
            if width_measurements:
                width_ratios = [self.measurements.get_grading_ratio(target_size, m) 
                               for m in width_measurements]
                x_scale = np.mean([r for r in width_ratios if r > 0])
            
            if length_measurements:
                length_ratios = [self.measurements.get_grading_ratio(target_size, m) 
                                for m in length_measurements]
                y_scale = np.mean([r for r in length_ratios if r > 0])
            
            grading_vectors[zone] = (x_scale, y_scale)
        
        return grading_vectors
    
    def grade_pattern(self, pattern: Dict, target_size: str) -> Dict:
        """
        Apply grading to pattern and return graded version.
        """
        graded_pattern = json.loads(json.dumps(pattern))  # Deep copy
        
        # Get zone classifications
        zones = self.identify_pattern_zones(pattern)
        
        # Get grading vectors
        grading_vectors = self.calculate_grading_vectors(target_size)
        
        # Apply grading to each panel
        panels = graded_pattern.get('panels', [])
        
        for zone_name, panel_indices in zones.items():
            x_scale, y_scale = grading_vectors.get(zone_name, (1.0, 1.0))
            
            for panel_idx in panel_indices:
                if panel_idx >= len(panels):
                    continue
                    
                panel = panels[panel_idx]
                vertices = panel.get('vertices', [])
                
                # Calculate panel centroid for origin
                if not vertices:
                    continue
                
                centroid_x = np.mean([v[0] for v in vertices])
                centroid_y = np.mean([v[1] for v in vertices])
                
                # Scale vertices relative to centroid
                graded_vertices = []
                for vx, vy in vertices:
                    new_x = centroid_x + (vx - centroid_x) * x_scale
                    new_y = centroid_y + (vy - centroid_y) * y_scale
                    graded_vertices.append([new_x, new_y])
                
                panel['vertices'] = graded_vertices
        
        # Update metadata
        if 'metadata' not in graded_pattern:
            graded_pattern['metadata'] = {}
        
        graded_pattern['metadata']['graded_size'] = target_size
        graded_pattern['metadata']['base_size'] = self.measurements.base_size
        graded_pattern['metadata']['garment_type'] = self.garment_type
        
        return graded_pattern
    
    def grade_to_all_sizes(self, pattern: Dict) -> Dict[str, Dict]:
        """Grade pattern to all sizes in measurement table"""
        graded_patterns = {}
        
        for size in self.measurements.sizes:
            graded_patterns[size] = self.grade_pattern(pattern, size)
        
        return graded_patterns
    
    def save_graded_pattern(self, pattern: Dict, output_path: str):
        """Save graded pattern to JSON"""
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(pattern, f, indent=2)


# Example usage
def example_usage():
    """Example of how to use the grading engine"""
    
    # 1. Define size chart (example for women's tops)
    size_chart = MeasurementTable(
        sizes=['XS', 'S', 'M', 'L', 'XL', 'XXL'],
        base_size='M',
        measurements={
            'XS': {
                'chest_width': 42.0,
                'waist_width': 35.0,
                'shoulder_width': 36.0,
                'sleeve_length': 58.0,
                'body_length': 60.0,
            },
            'S': {
                'chest_width': 44.5,
                'waist_width': 37.0,
                'shoulder_width': 37.25,
                'sleeve_length': 59.25,
                'body_length': 61.5,
            },
            'M': {  # Base size
                'chest_width': 47.0,
                'waist_width': 39.0,
                'shoulder_width': 38.5,
                'sleeve_length': 60.5,
                'body_length': 63.0,
            },
            'L': {
                'chest_width': 49.5,
                'waist_width': 41.0,
                'shoulder_width': 39.75,
                'sleeve_length': 61.75,
                'body_length': 64.5,
            },
            'XL': {
                'chest_width': 52.0,
                'waist_width': 43.0,
                'shoulder_width': 41.0,
                'sleeve_length': 63.0,
                'body_length': 66.0,
            },
            'XXL': {
                'chest_width': 54.5,
                'waist_width': 45.0,
                'shoulder_width': 42.25,
                'sleeve_length': 64.25,
                'body_length': 67.5,
            },
        },
        units='cm'
    )
    
    # 2. Initialize grader
    grader = PatternGrader(size_chart, garment_type='top')
    
    # 3. Load base pattern from ChatGarment
    base_pattern = grader.load_pattern('chatgarment_output_M.json')
    
    # 4. Grade to all sizes
    all_sizes = grader.grade_to_all_sizes(base_pattern)
    
    # 5. Save graded patterns
    for size, pattern in all_sizes.items():
        grader.save_graded_pattern(pattern, f'graded_output/pattern_{size}.json')
    
    print(f"✓ Generated {len(all_sizes)} graded patterns")


if __name__ == '__main__':
    example_usage()
