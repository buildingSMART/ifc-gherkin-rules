@industry-practice
@GRF
@version1
Feature: GRF011 - Map unit of the projected CRS
The rule verifies that the unit in which Eastings, Northings and OrthogonalHeight are expressed matches the axis unit of the projected CRS identified by its EPSG code.
When MapUnit is given, it must equal the CRS axis unit.
When MapUnit is omitted, IFC 4.3 specifies that the project length unit applies and IFC4 does not specify a default, so an omitted MapUnit is only unambiguous when the project length unit equals the CRS axis unit.
Exporters often write Eastings and Northings in metres in millimetre projects without MapUnit; under the IFC 4.3 reading that places the model 1000 times too far from the origin.
Provide MapUnit explicitly, as the unit of the CRS, with Scale equal to the project length unit divided by that unit.

  Scenario: Explicit MapUnit equals the CRS axis unit

    Given A model with Schema 'IFC4' or 'IFC4.3'
    Given An .IfcProjectedCRS.
    Given .MapUnit. ^is not^ empty

    Then The map unit must be equal to the horizontal axis unit of the CRS

  Scenario: MapUnit is given when the project length unit differs from the CRS axis unit

    Given A model with Schema 'IFC4' or 'IFC4.3'
    Given An .IfcProjectedCRS.
    Given .MapUnit. ^is^ empty

    Then The project length unit must be equal to the horizontal axis unit of the CRS
