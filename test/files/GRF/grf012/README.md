# GRF012 test files

The Eiffel file is a reduced copy of a sample published by NL-DigiGO (see grf009/README.md for the licence notice and
the list of changes); the other files are synthetic.

| file | expected | what it shows |
|---|---|---|
| fail-grf012-rd_coordinates_outside_the_netherlands.ifc | fail | RD New numbers that land far outside the Netherlands |
| fail-grf012-coordinates_outside_projection_domain.ifc | fail | Eastings/Northings of 1e15 on EPSG:32631: no position on the earth at all (seen in production as `inf`) |
| pass-grf012-rd_site_in_ridderkerk.ifc | pass | RD New position inside the Netherlands |
| pass-grf012-identity_conversion_inside_area_of_use.ifc | pass | zero origin, placements carry RD coordinates inside the area |
| pass-grf012-eiffel_utm31n_inside_area_of_use.ifc | pass | UTM 31N position inside the zone |
| pass-grf012-zero_origin_with_local_placements_no_verdict.ifc | pass (no verdict) | placeholder origin with a local model: GRF009 reports it, GRF012 stays silent |
| pass-grf012-krovak_south_west_axes_no_verdict.ifc | pass (no verdict) | EPSG:2065 has south and west axes: Eastings/Northings are ambiguous |
| pass-grf012-mapunit_omitted_in_millimetre_project_no_verdict.ifc | pass (no verdict) | MapUnit omitted in a millimetre project: GRF011 reports it |
| pass-grf012-eastings_missing_no_verdict.ifc | pass (no verdict) | Eastings written as `$` (a schema violation seen in production): the rule must not raise |
