
from pathlib import Path
import math

world_file = Path("worlds/hockey_rink_rounded.wbt")

# Preserve the original UTF-8 BOM, if present.
raw = world_file.read_bytes()
has_bom = raw.startswith(b"\xef\xbb\xbf")
content = raw.decode("utf-8-sig")

marker = "# CURVED CORNER BOARDS (generated)"

if marker in content:
    raise SystemExit("Curved boards already exist. No changes made.")

insert_before = "# Center red line"

if content.count(insert_before) != 1:
    raise SystemExit("Could not find the center-line insertion point.")

radius = 8.15
segments_per_corner = 8
board_height = 1.2
board_thickness = 0.3

corners = [
    ("top_right", 22, 7, 90, 0),
    ("bottom_right", 22, -7, 0, -90),
    ("bottom_left", -22, -7, -90, -180),
    ("top_left", -22, 7, 180, 90),
]

blocks = [marker]

for corner_name, cx, cz, start_deg, end_deg in corners:
    step_deg = (end_deg - start_deg) / segments_per_corner
    segment_length = radius * math.radians(abs(step_deg)) + 0.06

    for i in range(segments_per_corner):
        angle_deg = start_deg + (i + 0.5) * step_deg
        angle = math.radians(angle_deg)

        x = cx + radius * math.cos(angle)
        z = cz + radius * math.sin(angle)

        # Orient the box along the circular arc.
        rotation = math.radians(90 - angle_deg)

        name = f"board_curve_{corner_name}_{i + 1}"

        block = f"""
Solid {{
  translation {x:.4f} 0.6 {z:.4f}
  rotation 0 1 0 {rotation:.6f}
  children [
    Shape {{
      appearance PBRAppearance {{
        baseColor 0.92 0.92 0.92
        roughness 0.8
      }}
      geometry Box {{
        size {segment_length:.4f} {board_height} {board_thickness}
      }}
    }}
  ]
  name "{name}"
  boundingObject Box {{
    size {segment_length:.4f} {board_height} {board_thickness}
  }}
}}
"""
        blocks.append(block)

generated = "\n".join(blocks) + "\n\n"

content = content.replace(
    insert_before,
    generated + insert_before,
    1
)

encoded = content.encode("utf-8-sig" if has_bom else "utf-8")
world_file.write_bytes(encoded)

print("Curved boards added successfully.")
print("Corners: 4")
print("Segments per corner:", segments_per_corner)
print("Total curved board segments:", 4 * segments_per_corner)
