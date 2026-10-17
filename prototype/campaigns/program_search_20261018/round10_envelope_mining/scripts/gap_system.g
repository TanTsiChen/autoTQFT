# The recovered minimal GAP installation has GAPDoc and SmallGrp. None of
# these computations uses the PrimitiveGroups or TransitiveGroups libraries.
GAPInfo.Dependencies := rec(NeededOtherPackages := [["gapdoc", ">= 1.2"], ["smallgrp", ">= 1.0"]]);
