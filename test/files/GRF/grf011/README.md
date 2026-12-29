# GRF011 test files

One file is a reduced copy of an NL-DigiGO sample model (see grf009/README.md for the source, the licence and the
changes). The other files are synthetic.

MapUnit is the unit of Eastings and Northings in IfcProjectedCRS; when it is omitted, the project length unit applies.
RD New (EPSG:28992) is the Dutch national grid, in metres.

| file | expected | what it shows |
|---|---|---|
| fail-grf011-scenario01-millimetre_mapunit_on_metre_crs.ifc | fail | MapUnit millimetre on RD New |
| fail-grf011-scenario01-mapunit_not_a_length_unit.ifc | fail | MapUnit is an area unit (invalid, seen in uploaded files): the rule must not crash |
| fail-grf011-scenario02-mapunit_omitted_in_millimetre_project.ifc | fail | MapUnit omitted in a millimetre project on a metre CRS |
| pass-grf011-scenario01-metre_mapunit_on_metre_crs.ifc | pass | MapUnit metre on RD New |
| pass-grf011-scenario01-metre_mapunit_in_millimetre_project.ifc | pass | NL-DigiGO sample: MapUnit metre given in a millimetre project |
| pass-grf011-scenario01-us_survey_foot_mapunit_on_us_survey_foot_crs.ifc | pass | MapUnit US survey foot on EPSG:2227 (California, in US survey feet) |
| pass-grf011-scenario02-mapunit_omitted_in_metre_project.ifc | pass | MapUnit omitted in a metre project on a metre CRS |
