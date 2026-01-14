#!/usr/bin/env python3
"""
Convert PlankAssembly JSON output to DXF format for AutoCAD

Usage:
    python convert_json_to_dxf.py --input output.json --output model.dxf
"""

import json
import argparse
from pathlib import Path

try:
    import ezdxf
except ImportError:
    print("ERROR: ezdxf not installed!")
    print("Install with: pip install ezdxf")
    exit(1)


def load_shape_program(json_path):
    """Load PlankAssembly JSON shape program"""
    with open(json_path, 'r') as f:
        data = json.load(f)
    return data


def create_box_3dfaces(msp, x_min, y_min, z_min, x_max, y_max, z_max, layer='PLANKS'):
    """Create 3D box using 3DFACE entities"""
    # Define 8 vertices of box
    v1 = (x_min, y_min, z_min)
    v2 = (x_max, y_min, z_min)
    v3 = (x_max, y_max, z_min)
    v4 = (x_min, y_max, z_min)
    v5 = (x_min, y_min, z_max)
    v6 = (x_max, y_min, z_max)
    v7 = (x_max, y_max, z_max)
    v8 = (x_min, y_max, z_max)

    # Create 6 faces
    faces = [
        [v1, v2, v3, v4],  # Bottom
        [v5, v6, v7, v8],  # Top
        [v1, v2, v6, v5],  # Front
        [v4, v3, v7, v8],  # Back
        [v1, v4, v8, v5],  # Left
        [v2, v3, v7, v6],  # Right
    ]

    for face in faces:
        msp.add_3dface(face, dxfattribs={'layer': layer})


def convert_to_dxf(shape_program, output_path, use_3dsolid=False):
    """
    Convert shape program to DXF

    Args:
        shape_program: Dict with 'planks', 'normal', 'attach' keys
        output_path: Output DXF file path
        use_3dsolid: If True, use 3DSOLID (requires full AutoCAD), else use 3DFACE
    """
    # Create new DXF document (R2010 = AutoCAD 2010)
    doc = ezdxf.new('R2010')
    msp = doc.modelspace()

    # Create layers
    doc.layers.add('PLANKS', color=1)  # Red
    doc.layers.add('EDGES', color=7)   # White

    planks = shape_program.get('planks', [])
    print(f"Converting {len(planks)} planks...")

    for i, plank in enumerate(planks):
        x_min, y_min, z_min, x_max, y_max, z_max = plank

        if use_3dsolid:
            # Use 3DSOLID (requires full AutoCAD, not LT)
            # Note: ezdxf can create but rendering depends on AutoCAD
            try:
                # Create box solid
                width = x_max - x_min
                height = y_max - y_min
                depth = z_max - z_min

                # Add as 3D box (simplified, full implementation needs more work)
                msp.add_box(
                    center=(x_min + width/2, y_min + height/2, z_min + depth/2),
                    width=width,
                    height=height,
                    depth=depth,
                    dxfattribs={'layer': 'PLANKS'}
                )
            except Exception as e:
                print(f"Warning: 3DSOLID failed for plank {i}, using 3DFACE: {e}")
                create_box_3dfaces(msp, x_min, y_min, z_min, x_max, y_max, z_max)
        else:
            # Use 3DFACE (compatible với AutoCAD LT)
            create_box_3dfaces(msp, x_min, y_min, z_min, x_max, y_max, z_max)

        # Progress
        if (i + 1) % 10 == 0:
            print(f"  Processed {i + 1}/{len(planks)} planks...")

    # Save DXF file
    doc.saveas(output_path)
    print(f"\n✓ DXF file saved: {output_path}")
    print(f"  Total planks: {len(planks)}")
    print(f"  File size: {Path(output_path).stat().st_size / 1024:.2f} KB")


def main():
    parser = argparse.ArgumentParser(description='Convert PlankAssembly JSON to DXF')
    parser.add_argument('--input', '-i', required=True, help='Input JSON file')
    parser.add_argument('--output', '-o', required=True, help='Output DXF file')
    parser.add_argument('--use-3dsolid', action='store_true',
                       help='Use 3DSOLID instead of 3DFACE (requires full AutoCAD)')

    args = parser.parse_args()

    # Load JSON
    print(f"Loading JSON: {args.input}")
    shape_program = load_shape_program(args.input)

    # Convert to DXF
    convert_to_dxf(shape_program, args.output, use_3dsolid=args.use_3dsolid)

    print("\nNext steps:")
    print(f"  1. Open AutoCAD")
    print(f"  2. File → Open → {args.output}")
    print(f"  3. Type: REGEN (to regenerate display)")
    print(f"  4. Type: 3DORBIT (to view in 3D)")


if __name__ == '__main__':
    main()
