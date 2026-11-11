

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <image width="{width}" height="{height}" href="data:image/png;base64,{data}"/>
</svg>'''

    Path(svg_path).write_text(svg)

png_to_svg_embed("input.png", "output.svg")
This is fast and lossless but the SVG isn't really "vector" — it's still a raster blob, just wrapped.

Option 2: True vectorization with vtracer (recommended)
For actual path-based vector tracing (works well on logos, icons, flat-color art), use vtracer, which has a Python binding:

python
# pip install vtracer
import vtracer

vtracer.convert_image_to_svg_py(
    "input.png",
    "output.svg",
    colormode="color",       # "color" or "binary"
    hierarchical="stacked",  # "stacked" or "cutout"
    mode="spline",           # "spline", "polygon", or "none"
    filter_speckle=4,        # cleans up small artifacts
    color_precision=6,       # color quantization precision
    layer_difference=16,
    corner_threshold=60,
    length_threshold=4.0,
    max_iterations=10,
    splice_threshold=45,
    path_precision=3,
)