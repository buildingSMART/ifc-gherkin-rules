# GRF010 test files

Three files are reduced copies of sample models published by NL-DigiGO with the *Praktijkrichtlijn Georefereren GeoBIM*
v1.0.0 (30 October 2026), repository https://github.com/nl-digigo/GeoBIM_Georefereren (commit `5b5faf1`, folder
`data/voorbeeldmodellen_B&U`), published under the W3C Software and Document Notice and License
(https://www.w3.org/Consortium/Legal/2015/copyright-software-and-document). Changes: header, units, contexts, the
IfcMapConversion and IfcProjectedCRS, IfcProject/IfcSite/IfcBuilding/one storey and a handful of placed elements are
kept; all geometry, property sets, types and materials are removed; instances are renumbered; the FILE_NAME header
carries the new file name. The other files are synthetic.

| file | expected | what it shows |
|---|---|---|
| fail-grf010-scenario01-kievitsweg_level20_reference_point_far_from_placeholder_origin.ifc | fail | Revit export: real RefLatitude/RefLongitude (Ridderkerk), map conversion at 0/0 |
| fail-grf010-scenario01-reference_point_on_amersfoort_datum.ifc | fail | RefLatitude/RefLongitude computed on the Amersfoort datum instead of WGS 84 (108 m); the message names the datum |
| fail-grf010-scenario01-revit_default_reference_point.ifc | fail | the Revit default reference point (Boston) on a Dutch site; the message names the default |
| fail-grf010-scenario01-swapped_latitude_and_longitude.ifc | fail | RefLatitude and RefLongitude exchanged (seen in production); the message says so |
| fail-grf010-scenario01-reference_point_at_map_origin.ifc | fail | the reference point is the WGS 84 position of map coordinates (0, 0) instead of the site (seen in production); the message says so |
| fail-grf010-scenario02-kievitsweg_level50_null_island_reference_point.ifc | fail | RefLatitude/RefLongitude (0,0,0,0) with a real map conversion |
| fail-grf010-scenario02-null_island_reference_point.ifc | fail | synthetic Null Island |
| pass-grf010-scenario01-reference_point_in_wgs84.ifc | pass | reference point and converted site placement agree |
| pass-grf010-scenario01-identity_conversion_site_at_local_origin.ifc | pass | zero origin, site at the local origin, elements carry map coordinates: the placements are used |
| pass-grf010-reference_point_without_map_conversion.ifc | pass | no map conversion: nothing to compare with |
| pass-grf010-scenario01-eastings_missing_no_verdict.ifc | pass (no verdict) | Eastings written as `$` (a schema violation seen in production): the rule must not raise |
| na-grf010-eiffel_utm31n_no_reference_point.ifc | not applicable | no RefLatitude/RefLongitude |
