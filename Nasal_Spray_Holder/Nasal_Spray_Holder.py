# Nasal Spray Holder (for Nezeril and others)
#
# I use my partner’s leftover nasal spray bottles when they’re almost
# empty, as I’m more stubborn about getting those last drops out! I
# need nasal spray to clear my nose so I can use my CPAP machine for
# sleep apnea.
#
# I usually keep 2–5 bottles on the coffee table, and this holder
# makes them easy to grab.
#
# This model is for nasal spray bottles with a 25.6 mm diameter using
# a 26.6 mm opening.
#
# The design try to match a nice holder I printed for LED candles,
# designed by someone else
#
#   https://makerworld.com/en/models/871071-tealight-holder-with-stand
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

edge_thickness   = 4.5
edge_height      = 2

inner_rad        = 78 / 2       # Found by trial and error
outer_rad        = inner_rad + edge_thickness

bottle_count     = 5
bottle_rad       = 26.6 / 2     # Bottle is 25.6
bottle_dist      = 24
bottle_depth     = 30           # The hole depth
bottle_fillet    = 2.6

bottom_thickness = 1.2
bottom_chamfer   = 2.5

# We use cylinders to cut out an outer surface
outside_rad      = 7 / 2
outside_dist     = outer_rad + outside_rad - 1.5
outside_count    = 40

script_path      = os.path.dirname(os.path.realpath(__file__))
basename         = Path(__file__).stem
basepath         = os.path.join(script_path, basename)


# ======================================================================
# Code to enable to change this model
# ======================================================================

# Set to True to debug finding the right 'inner_rad' and 'bottle_dist'
# by trial and error
find_measurements = False

if find_measurements:
    holder_face    = Circle(inner_rad)
    holder_face   -= PolarLocations(bottle_dist, bottle_count) * \
                     Circle(bottle_rad)
    show(holder_face)
    import sys; sys.exit(0)


# ======================================================================
# Build the holder from bottom and up
# ======================================================================

# We cut out the holes and outer surface after creating the base.  It
# is a bit against the philosphy "2D before 3D", but it makes it much
# easier to fillet and chamfer.

outer_face  = Circle(outer_rad)
inner_face  = Circle(inner_rad)
body        = extrude(outer_face, amount=bottom_thickness + bottle_depth)
edge        = extrude(outer_face - inner_face, amount=edge_height)

model       = body + \
              Pos(Z=bottom_thickness + bottle_depth) * edge

model       = chamfer(model.edges().filter_by(GeomType.CIRCLE)[0],
                      length=bottom_chamfer)

inset_face  = Sketch() + \
              PolarLocations(bottle_dist, bottle_count) * \
              Circle(bottle_rad)

# ----------------------------------------------------------------------
# Cut out the holes for the bottles
# ----------------------------------------------------------------------

inset       = extrude(inset_face, amount=bottle_depth)
e           = inset.edges().filter_by(GeomType.CIRCLE).group_by(Axis.Z)[0]
inset       = fillet(e, radius=bottle_fillet)

model      -= Pos(Z=bottom_thickness) * inset

# ----------------------------------------------------------------------
# Cut out the outer surface using cylinders. We do this after the
# chamfer as we got trouble to apply it when we already have a non
# even shape.
# ----------------------------------------------------------------------

cutout_face = Sketch() + \
              PolarLocations(outside_dist, outside_count) * \
              Circle(outside_rad)
model      -= extrude(cutout_face,
                      amount=bottom_thickness + bottle_depth + edge_height)


model       = fillet(model.edges().filter_by(Axis.Z), radius=0.8)

# ======================================================================
# Output the STL and view the model
# ======================================================================

show(model)

export_step(model, os.path.join(script_path, basepath + ".step"))
