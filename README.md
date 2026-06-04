# FSW tool-tilt schematic

This repository contains an original redrawn scientific schematic for panels
(d)-(g), based on the described friction stir welding (FSW) tool-tilt concepts.

Generated assets:

- `figures/fsw_tool_tilt_d_g.svg` - editable vector source for manuscript use.
- `figures/fsw_tool_tilt_d_g.png` - raster preview exported from the SVG.

Preview:

![FSW tool-tilt schematic panels d-g](figures/fsw_tool_tilt_d_g.png)

Regenerate the figure:

```bash
python3 scripts/draw_fsw_tilt_diagrams.py --outdir figures
```

The four panels show:

1. conventional axial tilt angle `β` between the spindle axis and workpiece
   normal;
2. side-view explanation of the `β` tilt in the WD-ND plane;
3. a modified configuration where the tool is additionally tilted toward the
   advancing side (AS) while retaining `β`;
4. TD-ND view of transverse tilt `α` and composite tilt `φ`.
