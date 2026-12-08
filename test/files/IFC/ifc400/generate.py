"""
Generate unit test files for IFC400 - Entities in scope of IFC4 Reference View MVD
"""
import ifcopenshell.api.root
import ifcopenshell.api.unit
import ifcopenshell.api.context
import ifcopenshell.api.project
import ifcopenshell.api.spatial
import ifcopenshell.api.geometry
import ifcopenshell.api.aggregate
import ifcopenshell.api.sequence


def generate_starter_content() -> ifcopenshell.file:
    file = ifcopenshell.api.project.create_file(version="IFC4")
    project = ifcopenshell.api.root.create_entity(file, ifc_class="IfcProject", name="IFC400 unit test")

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
        length=5000.,
        height=3000.,
        thickness=200.,
    )
    ifcopenshell.api.geometry.assign_representation(file, product=wall, representation=representation)
    level_0 = file.by_type("IfcBuildingStorey")[0]
    ifcopenshell.api.spatial.assign_container(file, relating_structure=level_0, products=[wall])
    return file


def add_construction_schedule(file: ifcopenshell.file) -> ifcopenshell.file:
    schedule = ifcopenshell.api.sequence.add_work_schedule(file, name="Construction Schedule")
    construction = ifcopenshell.api.sequence.add_task(file, work_schedule=schedule, name="Construction", identification="C")
    superstructure = ifcopenshell.api.sequence.add_task(file, parent_task=construction, name="Superstructure", identification="C3")
    task = ifcopenshell.api.sequence.add_task(file, parent_task=superstructure, name="Ground Floor FPS", identification="C3.1")

    time = ifcopenshell.api.sequence.add_task_time(file, task=task)
    ifcopenshell.api.sequence.edit_task_time(
        file,
        task_time=time,
        attributes= {
            "ScheduleStart": "2026-03-15",
            "ScheduleDuration": "P2D",

        }
    )
    return file


def serialize(file: ifcopenshell.file, out_file: str, rv_mvd: bool = True) -> None:
    """
    Save the model

    :param file: ifc model to be saved
    :param out_file: filename to save
    :param rv_mvd: declare ReferenceView_V1.2 MVD?
    :return: None
    """

    if rv_mvd:
        file.header.file_description.description = ('ViewDefinition[ReferenceView_V1.2]',)
    else:
        file.header.file_description.description = ('ViewDefinition[Not Assigned]',)
    file.header.file_name.name = out_file
    file.header.file_name.originating_system = "redacted - redacted - 3.14159"
    print(f"[INFO] writing {out_file}")
    file.write(out_file)


if __name__ == "__main__":
    model0 = generate_starter_content()
    serialize(file=model0, out_file="na-ifc400-mvd_not_defined.ifc", rv_mvd=False)

    model1 = generate_starter_content()
    add_extruded_wall(file=model1)
    serialize(file=model1, out_file="pass-ifc400-extruded_area_solid.ifc")

    model2 = generate_starter_content()
    add_construction_schedule(model2)
    serialize(file=model2, out_file="fail-ifc400-construction_schedule_including_ifctask.ifc")

    print("\n[INFO] Done generating IFC400 unit test files!")
