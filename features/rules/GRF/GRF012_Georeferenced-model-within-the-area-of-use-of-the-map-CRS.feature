@industry-practice
@GRF
@version1
Feature: GRF012 - Georeferenced model within the area of use of the map CRS
The rule verifies that the model, placed in the map CRS through its IfcMapConversion, lies within the area of use that the EPSG dataset publishes for the target CRS, allowing a margin of 1 degree.
The position tested is the IfcSite placement origin converted through the map conversion; when Eastings and Northings are both 0, the converted product placements are used instead, provided they carry map coordinates.
A model far outside the area indicates wrong values, a wrong unit, swapped axes or a wrong CRS; coordinates so large that they cannot be converted to a position on the earth at all are reported as well.
The rule is not evaluated for a placeholder origin with a local model (GRF009 reports that), when MapUnit is omitted and the project length unit differs from the CRS axis unit (GRF011 reports that), when the CRS cannot be resolved or has no published area of use, or when its axes are not east and north (for example Krovak), because Eastings and Northings are then ambiguous.

  Scenario: Georeferenced model lies within the area of use of the target CRS

    Given A model with Schema 'IFC4' or 'IFC4.3'
    Given An .IfcMapConversion.

    Then The georeferenced model must lie within the area of use of the target CRS
