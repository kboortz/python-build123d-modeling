# IKEA ALFTA Ceiling and Window Hook
#
# DESCRIPTION
#
# A hook holder for window decorations and other lightweight hanging
# objects. Designed to be attached using IKEA ALFTA or similar
# double-sided adhesive tape.
#
# The model consists of an adhesive mounting plate with a hole for a
# screw hook, such as Biltema 89-842 (3 × 38 mm) or 89-844 (4.8 × 70 mm).
#
# **IMPORTANT:** The thread dimensions of these types of screw hooks
# don't follow an exact standard. Therefore, I've included a printable
# gauge to help you find the right hole diameter for your particular hook.
# The goal is to get a snug fit with enough grip for the screw to cut its
# own threads, without splitting the plastic.
#
# For reference, I found that a 5.8 mm hole worked well with a 5.95 mm
# screw in PLA+.
#
# DESIGN CONSIDERATIONS
#
# My original idea was to make this as a 3 mm plate with a tube
# surrounding the hole. However, since 3D prints are weakest along
# layer lines, this construction would make the holder prone to
# breaking apart.
#
# Instead, I've designed it more like a solid block with a hole
# through the middle, providing better strength and resistance to
# splitting.
#
# PRINT SETTINGS
#
# I recommend gyroid infill together with the Bambu Studio **0.20 mm
# Strength** preset. This provides 6 wall loops, which are important
# for giving the screw threads enough material to bite into.
#
# HOW TO CHOOSE THE RIGHT SIZE
#
#  1. Print the gauge first.
#  2. Try screwing your particular hook into the different holes until
#     you find a diameter that provides a good fit without damaging
#     the plastic.
#  3. Print the corresponding holder plate, identified by its hole diameter.
#
# Author  : Kent Boortz <kent.boortz@gmail.com>
# License : Public Domain

# pylint: disable=consider-using-f-string
# pylint: disable=consider-using-generator
# pylint: disable=global-statement
# pylint: disable=invalid-name
# pylint: disable=missing-function-docstring
# pylint: disable=missing-module-docstring
# pylint: disable=too-many-arguments
# pylint: disable=too-many-locals
# pylint: disable=too-many-positional-arguments
# pylint: disable=too-many-statements
# pylint: disable=unused-wildcard-import
# pylint: disable=wildcard-import

# ======================================================================
# Imports
# ======================================================================

import os.path
from time import sleep
from pathlib import Path

from build123d import *
from ocp_viewer import *


# ======================================================================
# Data
# ======================================================================

alfta_width         = 20
alfta_length        = 62        # Adhesive part, full length is 80
alfta_thickness     = 1.4       # About 1.4 mm thick
alfta_indent        = 0.6       # Depth if not flat with surface

hole_diameters      = [6.0, 5.8, 5.6, 5.4, 5.2, 5.0, 4.8, 4.6, 4.4, 4.2, 4.0,
                       3.8, 3.6, 3.4, 3.2, 3.0, 2.8, 2.6, 2.4, 2.2, 2.0]
small_medium_cutoff = 4.0
medium_large_cutoff = 5.0

hole_depth_large    = 23
hole_depth_medium   = 18
hole_depth_small    = 11
hole_margin_large   = 1.6       # We don't punch through all the way
hole_margin_medium  = 1.4
hole_margin_small   = 1.2

plate_width         = alfta_width + 3
plate_length        = alfta_length + 2

face_top_rad        = plate_width / 2 * 0.6
fillet_top_face     = 1.8

script_dir          = os.path.dirname(os.path.realpath(__file__))
basename            = Path(__file__).stem


# ======================================================================
# Create the screw diameter gauge
# ======================================================================

gauge_height = 12
gauge_width  = 16
gauge_length = 141
model = Box(gauge_length, gauge_width, gauge_height,
            align=(Align.MIN, Align.CENTER, Align.MIN))
model = fillet(model.edges().filter_by(Axis.Z), radius=5)

i   = 0
pos = 5
for hole_diameter in hole_diameters:
    hole_rad = hole_diameter / 2
    model -= Pos(pos, 3) * \
             Cylinder(hole_rad, gauge_height,
                      align=(Align.CENTER, Align.CENTER, Align.MIN))
    label  = Text(str(hole_diameter), font_size=5, rotation=90)
    model -= Pos(pos, -3.6, gauge_height) * extrude(label, amount=-1)
    pos += hole_diameter * 1.4 + i * 0.09
    i += 1

show(model)
export_step(model, os.path.join(script_dir,
                                "%s_Screw_Hole_Gauge.step" % (basename)))
sleep(4)


# ======================================================================
# Create the model and output STEP files
# ======================================================================

for hole_diameter in hole_diameters:

    if hole_diameter < small_medium_cutoff:
        hole_depth  = hole_depth_small
        hole_margin = hole_margin_small
    elif hole_diameter < medium_large_cutoff:
        hole_depth  = hole_depth_medium
        hole_margin = hole_margin_medium
    else:
        hole_depth  = hole_depth_large
        hole_margin = hole_margin_large

    plate_height      = hole_depth + hole_margin

    for double in "", "_double":

        if double:
            if hole_diameter < small_medium_cutoff:
                continue
            plate_wi = plate_width * 2
        else:
            plate_wi = plate_width
        face_bot = RectangleRounded(plate_length, plate_wi, radius=4)
        face_top = Pos(Z=plate_height) * Circle(face_top_rad)
        base     = loft([face_bot, face_top])

        e        = base.edges().filter_by(GeomType.CIRCLE).group_by(Axis.Z)[-1]
        base     = fillet(e, radius=fillet_top_face)


        face  = Pos(Z=hole_margin) * Circle(hole_diameter / 2)
        model = base - extrude(face, amount=hole_depth)
        e     = model.edges().filter_by(GeomType.CIRCLE).group_by(Axis.Z)[1]
        model = fillet(e, radius=hole_diameter / 2)
        show(model)
        export_step(model, os.path.join(script_dir,
                                        "%s_%smm%s.step" % (basename,
                                                            hole_diameter,
                                                            double)))
        sleep(1)
