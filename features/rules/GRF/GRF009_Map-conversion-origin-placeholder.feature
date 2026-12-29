@industry-practice
@GRF
@version1
Feature: GRF009 - Map conversion origin placeholder
The rule verifies that an IfcMapConversion to a projected CRS identified by an EPSG code does not combine Eastings and Northings that are both 0 with a model in local coordinates.
Such a map conversion places the model at the false origin of the map CRS, which for national grids and UTM zones lies far outside the area where the CRS is used.
It is the typical result of an exporter default that was never replaced; GIS and federation software then place the model at the CRS origin.
Eastings and Northings of 0 are correct when the placements of the model already carry map coordinates; the rule does not report that case.

  Scenario: Map conversion origin is not the false origin of the map CRS

    Given A model with Schema 'IFC4' or 'IFC4.3'
    Given An .IfcMapConversion.

    Then The map conversion origin must not be the false origin of the target CRS
