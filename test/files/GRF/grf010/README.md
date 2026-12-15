# GRF010 test files

Two files are reduced copies of NL-DigiGO sample models (see grf009/README.md for the source, the licence and the
changes). The other files are synthetic.

RefLatitude/RefLongitude of IfcSite should be the WGS 84 position of the site. "Zero origin" means that Eastings and
Northings of the IfcMapConversion are both 0.

| file | expected | what it shows |
|---|---|---|
| fail-grf010-scenario01-reference_point_far_from_zero_origin.ifc | fail | NL-DigiGO sample: a real reference point, but the zero origin puts the site somewhere else |
| fail-grf010-scenario01-reference_point_not_in_wgs84.ifc | fail | reference point on the Dutch Amersfoort datum instead of WGS 84 (108 m off); the message names the datum |
| fail-grf010-scenario01-software_default_reference_point.ifc | fail | the default location of an authoring tool (Boston) on a Dutch site; the message says so |
| fail-grf010-scenario01-swapped_latitude_and_longitude.ifc | fail | RefLatitude and RefLongitude exchanged (seen in uploaded files); the message says so |
| fail-grf010-scenario01-reference_point_at_map_origin.ifc | fail | the reference point is the position of map coordinates (0, 0) instead of the site (seen in uploaded files); the message says so |
| fail-grf010-scenario02-null_island_reference_point.ifc | fail | reference point (0,0,0,0), latitude and longitude 0 ("Null Island"), with a map conversion |
| pass-grf010-scenario01-reference_point_in_wgs84.ifc | pass | reference point and site position agree |
| pass-grf010-scenario01-zero_origin_map_coordinates_in_placements.ifc | pass | zero origin on purpose: the placements carry the map coordinates |
| pass-grf010-reference_point_without_map_conversion.ifc | pass | no map conversion: nothing to compare with |
| pass-grf010-scenario01-eastings_missing_not_checked.ifc | pass (not checked) | Eastings written as `$` (invalid, seen in uploaded files): the rule must not crash |
| na-grf010-no_reference_point.ifc | not applicable | NL-DigiGO sample without RefLatitude/RefLongitude |
