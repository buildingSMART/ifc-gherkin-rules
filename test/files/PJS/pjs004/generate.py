"""
PJS004 was originally designed with a single set of unit tests, to cover properties with bounded values.
This script was then developed to generate tests for enumerated, list, reference, single, and table value types.
"""
from os import PathLike
from typing import List, Dict, Optional
from datetime import datetime

import ifcopenshell
from ifcopenshell import entity_instance

from enum import StrEnum, auto


class PassFailEnum(StrEnum):
    PASS = auto()
    FAIL = auto()


class ProjectPropertyEnum(StrEnum):
    PROJECT = auto()
    PROPERTY = auto()


class PropertyTypeEnum(StrEnum):
    COMPLEX = auto()
    ENUMERATED = auto()
    LIST = auto()
    REFERENCE = auto()
    SINGLE = auto()
    TABLE = auto()


FAIL_TEMPLATE = r"""
ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('ViewDefinition [ReferenceView]'),'2;1');
FILE_NAME('fail-pjs004-missing_unit_definitions.ifc','2024-06-12T09:50:55',(''),(''),'redacted','redacted - redacted - 3.14159','');
FILE_SCHEMA(('IFC4X3_ADD2'));
ENDSEC;
DATA;
/* PROJECT CONTEXT  */
#1= IFCPROJECT('2eS$fZmw9QmetNIywDEzSR',#2,'redacted',$,$,$,$,(#10),#15);
#2= IFCOWNERHISTORY(#3,#6,$,.NOCHANGE.,$,$,$,152828);
#3= IFCPERSONANDORGANIZATION(#4,#5,$);
#4= IFCPERSON($,'','redacted',$,$,$,$,$);
#5= IFCORGANIZATION($,'redacted',$,$,$);
#6= IFCAPPLICATION(#5,'redacted','redacted','redacted');
#10= IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.0E-05,#11,$);
#11= IFCAXIS2PLACEMENT3D(#12,$,$);
#12= IFCCARTESIANPOINT((0.,0.,0.));
#15= IFCUNITASSIGNMENT((#16));
#16= IFCSIUNIT(*,.LENGTHUNIT.,.MILLI.,.METRE.);
#20=IFCGEOMETRICREPRESENTATIONSUBCONTEXT('Axis','Model',*,*,*,*,#10,$,.MODEL_VIEW.,$);
/* SITES AGGREGATED TO PROJECT */
#29=IFCRELAGGREGATES('2te7nJfPvJyvPEahDDrZW0',#2,'ProjectContainer',$,#1,(#29990));
#31=IFCLOCALPLACEMENT($,#11);
#2658= IFCBUILDING('1q4MsgfUf4Metm2lRt$BR5',#2,'','',$,#31,$,$,.ELEMENT.,$,$,$);
#2659= IFCRELAGGREGATES('2te7nJfPvHzxPEahDDrZW0',#2,'BuildingToSite',$,#29990,(#2658));
#2660= IFCBUILDINGSTOREY('0xuqbikJfFxhmSCs$dJm45',#2,'','',$,#31,$,$,.ELEMENT.,$);
#2661= IFCRELAGGREGATES('2te8MJfPvJyvPEahDDrZW0',#2,'StoreyToBuilding',$,#2658,(#2660));
#2698= IFCSLAB('3t_W_rZgvCfQ$zs2L2Bu$9',#2,'None',$,$,$,$,$,$);
#2812= IFCRELCONTAINEDINSPATIALSTRUCTURE('1ejyelJ$TEWPzK6IRogGcX', #2, '', 'Slab to Storey', (#2698), #2660);
#29990=IFCSITE('14oxcl5LHMZQ6iCWJKpe5w',#2,'SITE_withCorrectGuid',$,$,#31,$,$,.COMPLEX.,$,$,$,$,$);
ENDSEC;
END-ISO-10303-21;
"""

PASS1_TEMPLATE = r"""
ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('ViewDefinition [ReferenceView]'),'2;1');
FILE_NAME('pass1.ifc','2024-06-12T09:50:55',(''),(''),'redacted','redacted - redacted - 3.14159','');
FILE_SCHEMA(('IFC4X3_ADD2'));
ENDSEC;
DATA;
/* PROJECT CONTEXT  */
#1= IFCPROJECT('2eS$fZmw9QmetNIywDEzSR',#2,'redacted',$,$,$,$,(#10),#120);
#2= IFCOWNERHISTORY(#3,#6,$,.NOCHANGE.,$,$,$,152828);
#3= IFCPERSONANDORGANIZATION(#4,#5,$);
#4= IFCPERSON($,'','redacted',$,$,$,$,$);
#5= IFCORGANIZATION($,'redacted',$,$,$);
#6= IFCAPPLICATION(#5,'redacted','redacted','redacted');
#10= IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.0E-05,#11,$);
#11= IFCAXIS2PLACEMENT3D(#12,$,$);
#12= IFCCARTESIANPOINT((0.,0.,0.));
#20=IFCGEOMETRICREPRESENTATIONSUBCONTEXT('Axis','Model',*,*,*,*,#10,$,.MODEL_VIEW.,$);
#29=IFCRELAGGREGATES('2te7nJfPvJyvPEahDDrZW0',#2,'ProjectContainer',$,#1,(#29990));
#31=IFCLOCALPLACEMENT($,#11);
#101= IFCSIUNIT(*,.LENGTHUNIT.,.MILLI.,.METRE.);
#102= IFCSIUNIT(*,.AREAUNIT.,$,.SQUARE_METRE.);
#103= IFCSIUNIT(*,.VOLUMEUNIT.,$,.CUBIC_METRE.);
#104= IFCSIUNIT(*,.MASSUNIT.,.KILO.,.GRAM.);
#105= IFCSIUNIT(*,.TIMEUNIT.,$,.SECOND.);
#106= IFCSIUNIT(*,.PLANEANGLEUNIT.,$,.RADIAN.);
#107= IFCSIUNIT(*,.SOLIDANGLEUNIT.,$,.STERADIAN.);
#108= IFCSIUNIT(*,.POWERUNIT.,$,.WATT.);
#109= IFCSIUNIT(*,.THERMODYNAMICTEMPERATUREUNIT.,$,.KELVIN.);
#110= IFCSIUNIT(*,.ELECTRICCURRENTUNIT.,$,.AMPERE.);
#120= IFCUNITASSIGNMENT((#101,#102,#103,#104,#105,#106,#107,#108,#109,#110));
#2658= IFCBUILDING('1q4MsgfUf4Metm2lRt$BR5',#2,'','',$,#31,$,$,.ELEMENT.,$,$,$);
#2659= IFCRELAGGREGATES('2te7nJfPvHzxPEahDDrZW0',#2,'BuildingToSite',$,#29990,(#2658));
#2660= IFCBUILDINGSTOREY('0xuqbikJfFxhmSCs$dJm45',#2,'','',$,#31,$,$,.ELEMENT.,$);
#2661= IFCRELAGGREGATES('2te8MJfPvJyvPEahDDrZW0',#2,'StoreyToBuilding',$,#2658,(#2660));
#2698= IFCSLAB('3t_W_rZgvCfQ$zs2L2Bu$9',#2,'None',$,$,$,$,$,$);
#2812= IFCRELCONTAINEDINSPATIALSTRUCTURE('1ejyelJ$TEWPzK6IRogGcX', #2, '', 'Slab to Storey', (#2698), #2660);
#29990=IFCSITE('14oxcl5LHMZQ6iCWJKpe5w',#2,'SITE_withCorrectGuid',$,$,#31,$,$,.COMPLEX.,$,$,$,$,$);
ENDSEC;
END-ISO-10303-21;
"""

PASS2_TEMPLATE = r"""
ISO-10303-21;
HEADER;
FILE_DESCRIPTION(('ViewDefinition [ReferenceView]'),'2;1');
FILE_NAME('pass2.ifc','2024-06-12T09:50:55',(''),(''),'redacted','redacted - redacted - 3.14159','');
FILE_SCHEMA(('IFC4X3_ADD2'));
ENDSEC;
DATA;
/* PROJECT CONTEXT  */
#1= IFCPROJECT('2eS$fZmw9QmetNIywDEzSR',#2,'redacted',$,$,$,$,(#10),#120);
#2= IFCOWNERHISTORY(#3,#6,$,.NOCHANGE.,$,$,$,152828);
#3= IFCPERSONANDORGANIZATION(#4,#5,$);
#4= IFCPERSON($,'','redacted',$,$,$,$,$);
#5= IFCORGANIZATION($,'redacted',$,$,$);
#6= IFCAPPLICATION(#5,'redacted','redacted','redacted');
#10= IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.0E-05,#11,$);
#11= IFCAXIS2PLACEMENT3D(#12,$,$);
#12= IFCCARTESIANPOINT((0.,0.,0.));
#20=IFCGEOMETRICREPRESENTATIONSUBCONTEXT('Axis','Model',*,*,*,*,#10,$,.MODEL_VIEW.,$);
#29=IFCRELAGGREGATES('2te7nJfPvJyvPEahDDrZW0',#2,'ProjectContainer',$,#1,(#29990));
#31=IFCLOCALPLACEMENT($,#11);
#101= IFCSIUNIT(*,.LENGTHUNIT.,.MILLI.,.METRE.);
#102= IFCSIUNIT(*,.AREAUNIT.,$,.SQUARE_METRE.);
#103= IFCSIUNIT(*,.VOLUMEUNIT.,$,.CUBIC_METRE.);
#104= IFCSIUNIT(*,.MASSUNIT.,.KILO.,.GRAM.);
#105= IFCSIUNIT(*,.TIMEUNIT.,$,.SECOND.);
#106= IFCSIUNIT(*,.PLANEANGLEUNIT.,$,.RADIAN.);
#107= IFCSIUNIT(*,.SOLIDANGLEUNIT.,$,.STERADIAN.);
#109= IFCSIUNIT(*,.THERMODYNAMICTEMPERATUREUNIT.,$,.KELVIN.);
#120= IFCUNITASSIGNMENT((#101,#102,#103,#104,#105,#106,#107,#109));
#2658= IFCBUILDING('1q4MsgfUf4Metm2lRt$BR5',#2,'','',$,#31,$,$,.ELEMENT.,$,$,$);
#2659= IFCRELAGGREGATES('2te7nJfPvHzxPEahDDrZW0',#2,'BuildingToSite',$,#29990,(#2658));
#2660= IFCBUILDINGSTOREY('0xuqbikJfFxhmSCs$dJm45',#2,'','',$,#31,$,$,.ELEMENT.,$);
#2661= IFCRELAGGREGATES('2te8MJfPvJyvPEahDDrZW0',#2,'StoreyToBuilding',$,#2658,(#2660));
#2698= IFCSLAB('3t_W_rZgvCfQ$zs2L2Bu$9',#2,'None',$,$,$,$,$,$);
#2812= IFCRELCONTAINEDINSPATIALSTRUCTURE('1ejyelJ$TEWPzK6IRogGcX', #2, '', 'Slab to Storey', (#2698), #2660);
#29990=IFCSITE('14oxcl5LHMZQ6iCWJKpe5w',#2,'SITE_withCorrectGuid',$,$,#31,$,$,.COMPLEX.,$,$,$,$,$);
ENDSEC;
END-ISO-10303-21;
"""


def generate_unit_test_properties(file: ifcopenshell.file, property_type: PropertyTypeEnum) -> ifcopenshell.file:
    if "pass" in file.header.file_name.name:
        template_type = int(file.header.file_name.name[4])
    else:
        template_type = -999
    if template_type == 2:
        amp_unit = file.create_entity(
            type="IfcSIUnit",
            UnitType="ELECTRICCURRENTUNIT",
            Name="AMPERE",
        )
        power_unit = file.create_entity(
            type="IfcSIUnit",
            UnitType="POWERUNIT",
            Name="WATT",
        )

    example_prop = None

    match property_type:
        case PropertyTypeEnum.COMPLEX:
            raise NotImplementedError

        case PropertyTypeEnum.ENUMERATED:
            enum_ref = file.create_entity(
                type="IfcPropertyEnumeration",
                Name="Fuse Ratings",
                EnumerationValues=[
                    file.create_entity("IfcElectricCurrentMeasure", 5.),
                    file.create_entity("IfcElectricCurrentMeasure", 10.),
                    file.create_entity("IfcElectricCurrentMeasure", 15.),
                    file.create_entity("IfcElectricCurrentMeasure", 20.),
                ]

            )
            example_prop = file.create_entity(
                type="IfcPropertyEnumeratedValue",
                Name="Example enumerated value",
                EnumerationValues=[file.create_entity("IfcElectricCurrentMeasure", 15.)],
                EnumerationReference=enum_ref,
            )
            if template_type == 2:
                enum_ref.Unit = amp_unit

        case PropertyTypeEnum.LIST:
            example_prop = file.create_entity(
                type="IfcPropertyListValue",
                Name="FuseLoads",
                ListValues=[
                    file.create_entity("IfcElectricCurrentMeasure", 5.),
                    file.create_entity("IfcElectricCurrentMeasure", 10.),
                    file.create_entity("IfcElectricCurrentMeasure", 15.),
                    file.create_entity("IfcElectricCurrentMeasure", 20.),
                ]
            )
            if template_type == 2:
                example_prop.Unit = amp_unit

        case PropertyTypeEnum.REFERENCE:
            usd_unit = file.create_entity(
                type="IfcMonetaryUnit",
                Currency="USD"
            )
            unit_basis = file.create_entity(
                type="IfcMeasureWithUnit",
                ValueComponent=file.create_entity("IfcMonetaryMeasure", 40000.),
            )
            if template_type != -999:
                unit_basis.UnitComponent = usd_unit

            cost_val = file.create_entity(
                type="IfcCostValue",
                Name="Hiring Cost",
                AppliedValue=file.create_entity("IfcCountMeasure", 1),
                UnitBasis=unit_basis,
                Category="Hire",
            )
            example_prop = file.create_entity(
                type="IfcPropertyReferenceValue",
                Name="Hiring Cost",
                PropertyReference=cost_val,
            )


        case PropertyTypeEnum.SINGLE:
            example_prop = file.create_entity(
                type="IfcPropertySingleValue",
                Name="FuseLoad",
                NominalValue=file.create_entity("IfcElectricCurrentMeasure", 15.)
            )
            if template_type == 2:
                example_prop.Unit = amp_unit

        case PropertyTypeEnum.TABLE:
            defining_vals = [
                file.create_entity("IfcElectricCurrentMeasure", 5.),
                file.create_entity("IfcElectricCurrentMeasure", 10.),
                file.create_entity("IfcElectricCurrentMeasure", 15.),
                file.create_entity("IfcElectricCurrentMeasure", 20.),
            ]
            defined_vals = [
                file.create_entity("IfcPowerMeasure", 10.),
                file.create_entity("IfcPowerMeasure", 30.),
                file.create_entity("IfcPowerMeasure", 40.),
                file.create_entity("IfcPowerMeasure", 50.),
            ]
            example_prop = file.create_entity(
                type="IfcPropertyTableValue",
                Name="FusesAndPower",
                DefiningValues=defining_vals,
                DefinedValues=defined_vals,
            )
            if template_type == 2:
                example_prop.DefiningUnit = amp_unit
                example_prop.DefinedUnit = power_unit


    if example_prop:
        file.create_entity(
            type="IfcPropertySet",
            GlobalId=ifcopenshell.guid.new(),
            Name=f"Example {property_type.value} propertyset",
            HasProperties=[example_prop]
        )

    return file


def generate_unit_test_files(property_type: PropertyTypeEnum) -> ifcopenshell.file:
    fail = ifcopenshell.file.from_string(FAIL_TEMPLATE)
    fail = generate_unit_test_properties(fail, property_type)

    pass1 = ifcopenshell.file.from_string(PASS1_TEMPLATE)
    pass2 = ifcopenshell.file.from_string(PASS2_TEMPLATE)

    pass1 = generate_unit_test_properties(pass1, property_type)
    pass2 = generate_unit_test_properties(pass2, property_type)

    return fail, pass1, pass2


def serialize(file: ifcopenshell.file, out_file: str) -> None:
    """
    Save the model

    :param file: ifc model to be saved
    :param out_file: filename to save
    :return: None
    """

    file.header.file_name.name = out_file
    now = datetime.now()
    file.header.file_name.time_stamp = datetime.isoformat(now)
    file.header.file_name.originating_system = "redacted - redacted - 3.14159"
    print(f"[INFO] writing {out_file}")
    file.write(out_file)


if __name__ == "__main__":
    prop_type_values = [
        "single",
        "enumerated",
        "list",
        "reference",
        "table",
    ]

    for ptv in prop_type_values:
        prop_type = PropertyTypeEnum(ptv)
        models = generate_unit_test_files(prop_type)
        fail_model, pass_model_1, pass_model_2 = models

        serialize(fail_model, f"fail-pjs004-{ptv}_missing_unit_definitions.ifc")
        serialize(pass_model_1, f"pass-pjs004-{ptv}_unit_defined_on_project.ifc")
        serialize(pass_model_2, f"pass-pjs004-{ptv}_unit_defined_on_property.ifc")
