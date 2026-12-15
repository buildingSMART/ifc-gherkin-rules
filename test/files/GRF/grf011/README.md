# GRF011 test files

All files are synthetic (generated with ifcopenshell).

| file | expected | what it shows |
|---|---|---|
| fail-grf011-scenario01-millimetre_mapunit_on_metre_crs.ifc | fail | MapUnit MILLIMETRE on EPSG:28992 (metres) |
| fail-grf011-scenario01-map_unit_not_a_length_unit.ifc | fail | MapUnit is an area unit (violates the IfcProjectedCRS WHERE rule, seen in production): the unit of Eastings/Northings is unknown; the rule must not raise |
| fail-grf011-scenario02-mapunit_omitted_in_millimetre_project.ifc | fail | MapUnit omitted in a millimetre project on a metre CRS |
| pass-grf011-scenario01-metre_mapunit_on_metre_crs.ifc | pass | MapUnit METRE on EPSG:28992 |
| pass-grf011-scenario01-us_survey_foot_mapunit_on_us_survey_foot_crs.ifc | pass | MapUnit US survey foot on EPSG:2227 |
| pass-grf011-scenario01-kievitsweg_level50_metre_mapunit_on_rd_new.ifc | pass | reduced NL-DigiGO sample (see grf009/README.md for the licence notice and the changes) |
| pass-grf011-scenario02-mapunit_omitted_in_metre_project.ifc | pass | MapUnit omitted in a metre project on a metre CRS |
