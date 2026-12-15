@industry-practice
@GRF
@version1
Feature: GRF013 - Vertical datum for 3D georeferencing
The rule verifies that a projected CRS used to georeference a 3D representation context defines the reference for heights: either the CRS identified by its EPSG code has a vertical axis (a compound CRS such as EPSG:7415), or VerticalDatum is given.
IFC 4.3 states that for a 3D context the CRS shall be a compound CRS, and that VerticalDatum needs to be provided when the CRS does not define one.
Without it, OrthogonalHeight and all elevations have no defined reference surface.
Only models that are georeferenced in plan are checked; a placeholder origin is reported by GRF009.

  Scenario: Height reference for the projected CRS of a 3D context

    Given A model with Schema 'IFC4.3'
    Given An .IfcCoordinateOperation.

    Then The target CRS of a 3D context must define a vertical datum
