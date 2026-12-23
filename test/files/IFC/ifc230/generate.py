"""
Generate unit test files for IFC230 - Entities in scope of IFC2X3 Coordination View MVD
"""
import ifcopenshell.api.root
import ifcopenshell.api.unit
import ifcopenshell.api.context
import ifcopenshell.api.project
import ifcopenshell.api.spatial
import ifcopenshell.api.geometry
import ifcopenshell.api.aggregate
import ifcopenshell.api.sequence
import ifcopenshell.api.owner


def generate_starter_content() -> ifcopenshell.file:
    file = ifcopenshell.api.project.create_file(version="IFC2X3")

    app = ifcopenshell.api.owner.add_application(file)
    person = ifcopenshell.api.owner.add_person(file, identification="fwhalbanger", family_name="Whalbanger", given_name="Frank")
    org = file.by_type("IfcOrganization")[0]
    user = ifcopenshell.api.owner.add_person_and_organisation(file, person=person, organisation=org)

    project = ifcopenshell.api.root.create_entity(file, ifc_class="IfcProject", name="IFC230 unit test")

    length = ifcopenshell.api.unit.add_si_unit(file, unit_type="LENGTHUNIT", prefix="MILLI")
    area = ifcopenshell.api.unit.add_si_unit(file, unit_type="AREAUNIT")
    ifcopenshell.api.unit.assign_unit(file, units=[length, area])

    context = ifcopenshell.api.context.add_context(file, context_type="Model")
    body = ifcopenshell.api.context.add_context(file, context_type="Model", context_identifier="Body",
                                                target_view="MODEL_VIEW", parent=context)

    site = ifcopenshell.api.root.create_entity(file, ifc_class="IfcSite", name="Default Site")
    building = ifcopenshell.api.root.create_entity(file, ifc_class="IfcBuilding", name="My building")
    storey = ifcopenshell.api.root.create_entity(file, ifc_class="IfcBuildingStorey", name="Level 0")
    storey2 = ifcopenshell.api.root.create_entity(file, ifc_class="IfcBuildingStorey", name="Level 1")

    ifcopenshell.api.aggregate.assign_object(file, relating_object=project, products=[site])
    ifcopenshell.api.aggregate.assign_object(file, relating_object=site, products=[building])
    ifcopenshell.api.aggregate.assign_object(file, relating_object=building, products=[storey, storey2])

    return file


def add_extruded_wall(file: ifcopenshell.file) -> ifcopenshell.file:
    wall = ifcopenshell.api.root.create_entity(file, ifc_class="IfcWall", name="A wonderful wall")
    ifcopenshell.api.geometry.edit_object_placement(file, product=wall)
    representation = ifcopenshell.api.geometry.add_wall_representation(
        file,
        context=file.by_type("IfcGeometricRepresentationContext")[1],
        length=5.,
        height=3.,
        thickness=0.2,
    )
    ifcopenshell.api.geometry.assign_representation(file, product=wall, representation=representation)
    level_0 = file.by_type("IfcBuildingStorey")[0]
    ifcopenshell.api.spatial.assign_container(file, relating_structure=level_0, products=[wall])
    return file


def add_construction_schedule(file: ifcopenshell.file) -> ifcopenshell.file:
    default_history = file.by_type("IfcOwnerHistory")[0]
    default_date = file.create_entity(
        type="IfcCalendarDate",
        DayComponent=1,
        MonthComponent=1,
        YearComponent=1995,
    )
    schedule = file.create_entity(
        type="IfcWorkSchedule",
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=default_history,
        Identifier="Construction Schedule",
        CreationDate=default_date,
        StartTime=default_date,
    )

    construction = file.create_entity(
        type="IfcTask",
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=default_history,
        Name="Construction",
        TaskId="C",
        IsMilestone=False,
    )

    task_to_schedule = file.create_entity(
        type="IfcRelAssignsTasks",
        GlobalId=ifcopenshell.guid.new(),
        OwnerHistory=default_history,
        RelatedObjects=[construction],
        RelatingControl=schedule,
    )

    return file


def serialize(file: ifcopenshell.file, out_file: str, cv_mvd: bool = True) -> None:
    """
    Save the model

    :param file: ifc model to be saved
    :param out_file: filename to save
    :param cv_mvd: declare ReferenceView_V1.2 MVD?
    :return: None
    """

    if cv_mvd:
        file.header.file_description.description = ('ViewDefinition[CoordinationView_V2.0]',)
    else:
        file.header.file_description.description = ('ViewDefinition[Not Assigned]',)
    file.header.file_name.name = out_file
    file.header.file_name.originating_system = "redacted - redacted - 3.14159"
    print(f"[INFO] writing {out_file}")
    file.write(out_file)


if __name__ == "__main__":
    model0 = generate_starter_content()
    serialize(file=model0, out_file="na-ifc230-mvd_not_defined.ifc", cv_mvd=False)

    model1 = generate_starter_content()
    add_extruded_wall(file=model1)
    serialize(file=model1, out_file="pass-ifc230-extruded_area_solid.ifc")

    model2 = generate_starter_content()
    add_construction_schedule(model2)
    serialize(file=model2, out_file="fail-ifc230-construction_schedule_including_ifctask.ifc")

    print("\n[INFO] Done generating ifc230 unit test files!")
