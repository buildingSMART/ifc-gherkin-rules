@industry-practice
@GRF
@version1
Feature: GRF014 - Rigid operation coordinates match the kind of target CRS
The rule verifies that FirstCoordinate and SecondCoordinate of an IfcRigidOperation are lengths when the target is a projected (map) CRS and plane angles when the target is a geographic CRS, as the attribute definitions specify.
The kind of CRS is taken from the EPSG definition when the name can be resolved, otherwise from the entity type of TargetCRS.

  Scenario: Rigid operation coordinates match the target CRS

    Given A model with Schema 'IFC4.3'
    Given An .IfcRigidOperation.

    Then The coordinate measure types must match the kind of the target CRS
