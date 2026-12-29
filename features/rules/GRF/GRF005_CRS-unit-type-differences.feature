@industry-practice
@GRF
@version3
Feature: GRF005 - CRS unit type differences
The rule verifies that the Scale attribute of IfcMapConversion is used when the units of the CRS are not identical to the units of the engineering coordinate system.
If omitted, the value of 1.0 is assumed.
If the units of the referenced source location engineering coordinate system are different from the units of the referenced target coordinate system,
then this attribute must be included and must have the value of the scale from the project units to the target of the map coordinate units.
The unit of the target CRS is taken from the EPSG dataset by its name, or from the IfcWellKnownText attached to it when the name is 'WKT'; when neither can be resolved, the unit of the CRS is unknown and the rule does not check it.
A target CRS that does not resolve to a projected CRS (a geographic or an engineering CRS) is reported as such: a map conversion needs a projected CRS.


  Scenario: IfcMapConversion Scale attribute

    Given A model with Schema 'IFC4' or 'IFC4.3'
    Given An .IfcMapConversion.

    Then The map conversion scale must be the quotient of the project length units and the target CRS length units

