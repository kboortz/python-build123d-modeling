# Remote Control Stand
#
# I want my remotes on the living room table standing up in a stand,
# to make them easy to grab and making them take less space.
#
# The design try to match a nice holder I printed for LED candles,
# designed by someone else, and to my own designed Nasal Spray Holder
#
#   https://makerworld.com/en/models/871071-tealight-holder-with-stand
#   https://makerworld.com/en/models/3764934-nasal-spray-holder
#
# This model likely doesn't require that much infill, but using 5%
# rectliniar to give the top layer support and avoid it feel hollow.
#
# Author  : Kent Boortz
# License : Public Domain
#
# pylint: disable=consider-using-f-string
# pylint: disable=invalid-name
# pylint: disable=missing-function-docstring
# pylint: disable=missing-module-docstring
# pylint: disable=unused-wildcard-import
# pylint: disable=wildcard-import

import sys
import os.path
from math import pi
from pathlib import Path
from time import sleep

from build123d import *
from ocp_viewer import show

# ======================================================================
# Data
# ======================================================================

stand_rad         = 120 / 2
stand_depth       = 85
stand_outer_wall  = 4
stand_inner_rad   = stand_rad - stand_outer_wall
stand_edge        = 3.5

bottom_thickness  = 1.6
bottom_chamfer    = 5

divider_thickness = 3
divider_fillet    = 12
bottom_fillet     = 4

# We use cylinders to cut out an outer surface.
#
# Found out the count to use by taking the Nasal Spray diameter and
# count, and transform to the one we have here. I.e. each cutout being
# 78 * 3.14 / 40 = 6.1 mm.

outside_rad       = 6 / 2
outside_dist      = stand_rad + outside_rad - 1.2
outside_count     = int(stand_rad * 2 * 3.14 / 6.1)
outside_fillet    = 1.0

script_path       = os.path.dirname(os.path.realpath(__file__))
basename          = Path(__file__).stem
basepath          = os.path.join(script_path, basename)


# ======================================================================
# Build the holder from bottom and up
# ======================================================================

# We cut out the holes and outer surface after creating the base.  It
# is a bit against the philosphy "2D before 3D", but it makes it much
# easier to fillet and chamfer.

outer_face  = Circle(stand_rad)
inner_face  = Circle(stand_inner_rad)
body        = extrude(outer_face, amount=bottom_thickness)
edge        = extrude(outer_face - inner_face, amount=stand_depth)

model       = body + \
              Pos(Z=bottom_thickness) * edge

model       = chamfer(model.edges().filter_by(GeomType.CIRCLE)[0],
                      length=bottom_chamfer)


# ----------------------------------------------------------------------
# Divide the open area into four parts
# ----------------------------------------------------------------------

divider_face  = Sketch() + \
                PolarLocations(0, 4) * \
                Rectangle(stand_inner_rad, divider_thickness,
                          align=(Align.MIN, Align.CENTER))

divider       = extrude(divider_face, amount=stand_depth - stand_edge)

model        += Pos(Z=bottom_thickness) * divider
#show(model); import sys; sys.exit(0)

e             = model.edges().filter_by(Axis.Z)
model         = fillet(e, radius=divider_fillet)
e             = model.edges().group_by(Axis.Z)[1]
model         = fillet(e, radius=bottom_fillet)


# ----------------------------------------------------------------------
# Cut out the outer surface using cylinders. We do this after the
# chamfer as we got trouble to apply it when we already have a non
# even shape.
# ----------------------------------------------------------------------

cutout_face = Sketch() + \
              PolarLocations(outside_dist, outside_count) * \
              Circle(outside_rad)
model      -= extrude(cutout_face,
                      amount=bottom_thickness + stand_depth)

model       = fillet(model.edges().filter_by(Axis.Z),
                     radius=outside_fillet)


# ======================================================================
# Output the STL and view the model
# ======================================================================

show(model)

export_step(model, os.path.join(script_path, basepath + ".step"))
