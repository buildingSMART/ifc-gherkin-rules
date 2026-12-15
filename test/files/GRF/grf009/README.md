# GRF009 test files

Three files are reduced copies of sample models published by NL-DigiGO with the *Praktijkrichtlijn Georefereren GeoBIM*
v1.0.0 (30 October 2026), repository https://github.com/nl-digigo/GeoBIM_Georefereren (commit `5b5faf1`, folder
`data/voorbeeldmodellen_B&U/Kievitsweg`), published under the W3C Software and Document Notice and License
(https://www.w3.org/Consortium/Legal/2015/copyright-software-and-document). Changes: header, units, contexts, the
IfcMapConversion and IfcProjectedCRS, IfcProject/IfcSite/IfcBuilding/one storey and a handful of placed elements are
kept; all geometry, property sets, types and materials are removed; instances are renumbered; the FILE_NAME header
carries the new file name. The other files are synthetic.

| file | expected | what it shows |
|---|---|---|
| fail-grf009-kievitsweg_level20_zero_origin_with_site_reference_point.ifc | fail | Revit export: Eastings = Northings = 0 to EPSG:28992 while the elements are local (36 m) |
| fail-grf009-kievitsweg_level40_zero_origin_wcs_in_map_coordinates.ifc | fail | the same, with the map coordinates written into the WorldCoordinateSystem; the context offset does not count |
| fail-grf009-zero_origin_with_local_placements.ifc | fail | synthetic: zero origin, elements within 25 m |
| fail-grf009-near_zero_origin_with_local_placements.ifc | fail | synthetic: Eastings 4.4e-12 (seen in production) counts as 0 |
| pass-grf009-kievitsweg_level50_real_origin.ifc | pass | the level-50 export of the same building: Eastings/Northings filled in |
| pass-grf009-identity_conversion_with_map_coordinates_in_placements.ifc | pass | zero origin is intended: the placements carry RD coordinates |
| na-grf009-no_map_conversion.ifc | not applicable | no IfcMapConversion |
