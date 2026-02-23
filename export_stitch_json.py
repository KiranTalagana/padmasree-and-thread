"""
Export DST stitch data as JavaScript files for browser-based canvas rendering.
Each DST file becomes a .js file that registers data to a global object.
Works with file:// protocol (no server needed).
"""

import os
import sys
import json
import re
from pathlib import Path
import pyembroidery

BASE_DIR = Path(__file__).parent / "designs"
OUTPUT_DIR = Path(__file__).parent / "stitch_data"

# pyembroidery command constants
STITCH = 0
JUMP = 1
TRIM = 2
STOP = 3
END = 4
COLOR_CHANGE = 5


def export_dst_to_js(dst_path, js_path, design_id, part_name):
    """Convert a DST file to a JS file that registers stitch data globally."""
    try:
        pattern = pyembroidery.read(str(dst_path))
        if not pattern or not pattern.stitches:
            return False

        stitches = pattern.stitches

        # Build segments: each segment is a continuous run of stitches
        segments = []
        current_segment = []
        layer_idx = 0

        for s in stitches:
            x, y, cmd = s[0], s[1], s[2]

            if cmd == END:
                if current_segment:
                    segments.append({"l": layer_idx, "p": current_segment})
                    current_segment = []
                break
            elif cmd == COLOR_CHANGE:
                if current_segment:
                    segments.append({"l": layer_idx, "p": current_segment})
                    current_segment = []
                layer_idx += 1
            elif cmd == TRIM:
                if current_segment:
                    segments.append({"l": layer_idx, "p": current_segment})
                    current_segment = []
            elif cmd == JUMP:
                if current_segment:
                    segments.append({"l": layer_idx, "p": current_segment})
                    current_segment = []
                current_segment = [[round(x, 1), round(y, 1)]]
            elif cmd == STITCH:
                current_segment.append([round(x, 1), round(y, 1)])

        if current_segment:
            segments.append({"l": layer_idx, "p": current_segment})

        # Calculate bounds
        all_x = []
        all_y = []
        for seg in segments:
            for pt in seg["p"]:
                all_x.append(pt[0])
                all_y.append(pt[1])

        if not all_x:
            return False

        data = {
            "bounds": {
                "minX": min(all_x),
                "minY": min(all_y),
                "maxX": max(all_x),
                "maxY": max(all_y)
            },
            "numLayers": layer_idx + 1,
            "segments": segments
        }

        # Write as JS file that calls the global registration function
        js_path.parent.mkdir(parents=True, exist_ok=True)
        json_str = json.dumps(data, separators=(',', ':'))
        js_content = f'registerStitchData("{design_id}","{part_name}",{json_str});'
        with open(js_path, 'w', encoding='utf-8') as f:
            f.write(js_content)

        return True

    except Exception as e:
        print(f"  ERROR: {dst_path.name}: {e}")
        return False


def natural_sort_key(s):
    parts = re.split(r'(\d+)', str(s))
    return [int(p) if p.isdigit() else p.lower() for p in parts]


def main():
    if not BASE_DIR.exists():
        print(f"ERROR: Design folder not found at {BASE_DIR}")
        sys.exit(1)

    print(f"Source: {BASE_DIR}")
    print(f"Output: {OUTPUT_DIR}")
    print()

    # Collect all DST files
    dst_files = []
    designs_index = {}

    for root, dirs, files in os.walk(BASE_DIR):
        for f in files:
            if f.upper().endswith('.DST'):
                dst_path = Path(root) / f
                design_id = Path(root).name
                part_name = Path(f).stem
                js_filename = part_name + '.js'

                dst_files.append((dst_path, OUTPUT_DIR / design_id / js_filename, design_id, part_name))

                if design_id not in designs_index:
                    designs_index[design_id] = []
                designs_index[design_id].append(part_name)

    total = len(dst_files)
    print(f"Found {total} DST files\n")

    # Export all
    success = 0
    for i, (dst_path, js_path, design_id, part_name) in enumerate(dst_files, 1):
        pct = int(i / total * 100)
        print(f"  [{pct:3d}%] {design_id}/{part_name} ...", end=" ")
        if export_dst_to_js(dst_path, js_path, design_id, part_name):
            print("OK")
            success += 1
        else:
            print("FAIL")

    print(f"\nExported: {success}/{total}")

    # Write the design index as a JS file too
    sorted_designs = sorted(designs_index.keys(), key=natural_sort_key)
    index = {}
    for d in sorted_designs:
        index[d] = sorted(designs_index[d], key=natural_sort_key)

    index_js_path = OUTPUT_DIR / "index.js"
    index_json = json.dumps(index, separators=(',', ':'))
    with open(index_js_path, 'w', encoding='utf-8') as f:
        f.write(f'registerDesignIndex({index_json});')
    print(f"Index saved to {index_js_path}")

    print("\nDone!")


if __name__ == '__main__':
    main()
