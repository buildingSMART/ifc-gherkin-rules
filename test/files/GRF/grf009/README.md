# GRF009 test files

Three files are reduced copies of a sample model published by NL-DigiGO with the *Praktijkrichtlijn Georefereren GeoBIM*
v1.0.0 (30 October 2026), repository https://github.com/nl-digigo/GeoBIM_Georefereren (commit `5b5faf1`, folder
`data/voorbeeldmodellen_B&U/Kievitsweg`), published under the W3C Software and Document Notice and License
(https://www.w3.org/Consortium/Legal/2015/copyright-software-and-document). Changes: geometry, property sets, types,
materials and extra units are removed; header, names and owner data are replaced by generic values; instances are
renumbered. The other files are synthetic.

"Zero origin" means that Eastings and Northings of the IfcMapConversion are both 0. The map CRS is RD New (EPSG:28992),
the Dutch national grid.

| file | expected | what it shows |
|---|---|---|
| fail-grf009-zero_origin_with_site_reference_point.ifc | fail | NL-DigiGO sample: zero origin while the elements are local (within 36 m) |
| fail-grf009-zero_origin_offset_in_context.ifc | fail | NL-DigiGO sample: zero origin, with the map coordinates in the WorldCoordinateSystem of the context instead; that offset does not count |
| fail-grf009-zero_origin_with_local_placements.ifc | fail | zero origin, elements within 25 m |
| fail-grf009-near_zero_origin_with_local_placements.ifc | fail | Eastings 4.4e-12 (seen in uploaded files) counts as 0 |
| pass-grf009-origin_filled_in.ifc | pass | NL-DigiGO sample: Eastings and Northings filled in |
| pass-grf009-zero_origin_map_coordinates_in_placements.ifc | pass | zero origin on purpose: the placements carry the map coordinates |
| na-grf009-no_map_conversion.ifc | not applicable | no IfcMapConversion |
