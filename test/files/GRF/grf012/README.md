# GRF012 test files

One file is a reduced copy of an NL-DigiGO sample model (see grf009/README.md for the source, the licence and the
changes). The other files are synthetic.

The rule checks that the model lies inside the area of use of its map CRS. RD New (EPSG:28992) is the Dutch national
grid; "zero origin" means that Eastings and Northings of the IfcMapConversion are both 0.

| file | expected | what it shows |
|---|---|---|
| fail-grf012-rd_coordinates_outside_the_netherlands.ifc | fail | RD New coordinates that land far outside the Netherlands |
| fail-grf012-coordinates_outside_projection_domain.ifc | fail | Eastings/Northings of 1e15: no position on the earth at all (seen in uploaded files) |
| pass-grf012-rd_coordinates_inside_the_netherlands.ifc | pass | RD New coordinates inside the Netherlands |
| pass-grf012-zero_origin_map_coordinates_in_placements.ifc | pass | zero origin on purpose: the placements carry RD coordinates inside the area |
| pass-grf012-utm_coordinates_inside_the_zone.ifc | pass | NL-DigiGO sample: a position in Paris on UTM zone 31N (EPSG:32631) |
| pass-grf012-zero_origin_with_local_placements_not_checked.ifc | pass (not checked) | zero origin with a local model: GRF009 reports it, GRF012 stays silent |
| pass-grf012-south_west_axes_not_checked.ifc | pass (not checked) | Krovak (EPSG:2065, the Czech grid) has south and west axes: Eastings/Northings are ambiguous |
| pass-grf012-mapunit_omitted_in_millimetre_project_not_checked.ifc | pass (not checked) | MapUnit omitted in a millimetre project: GRF011 reports it |
| pass-grf012-eastings_missing_not_checked.ifc | pass (not checked) | Eastings written as `$` (invalid, seen in uploaded files): the rule must not crash |
