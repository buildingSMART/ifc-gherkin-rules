@industry-practice
@GRF
@version1
Feature: GRF010 - Site reference point consistent with the map conversion
The rule verifies that RefLatitude and RefLongitude of IfcSite agree with the position of the site placement origin converted to the map CRS through the IfcMapConversion.
IFC defines RefLatitude and RefLongitude as the geographic position of the site placement origin in WGS 84; IFC 4.3 describes it as approximate and gives precedence to the map conversion.
A difference of more than 50 metres means one of three things: one of the two values was not filled in; it refers to another location, for example the default location of an authoring tool, such as Boston or San Francisco; or RefLatitude and RefLongitude are not in WGS 84 but on the datum of the map CRS, which shifts them by roughly 50 to 200 metres.
When the mismatch has a recognisable cause, the message names it: the reference point is on the datum of the map CRS, RefLatitude and RefLongitude are swapped, the reference point is the position of map coordinates (0, 0), or it is a software default.
A reference point of (0,0,0,0) is reported in a separate scenario.

  Scenario: Site reference point within 50 metres of the converted site placement

    Given A model with Schema 'IFC4' or 'IFC4.3'
    Given An .IfcSite.
    Given .RefLatitude. ^is not^ empty
    Given .RefLongitude. ^is not^ empty

    Then The site reference point must lie within 50 metres of the site placement converted through the map conversion

  Scenario: Site reference point is not Null Island when the model is georeferenced

    Given A model with Schema 'IFC4' or 'IFC4.3'
    Given An .IfcSite.
    Given .RefLatitude. ^is not^ empty

    Then RefLatitude and RefLongitude must not both be 0 when a map conversion is present
