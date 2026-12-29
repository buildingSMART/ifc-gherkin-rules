"""Test files for ASM001 - Element assembly decomposition. Run from this folder."""
import ifcopenshell
import ifcopenshell.guid
import ifcopenshell.template


class Model:
    def __init__(self, schema='IFC4'):
        self.f = f = ifcopenshell.template.create(schema_identifier=schema)
        # IFC2X3 requires OwnerHistory and CompositionType, later schemas leave them optional
        self.oh = f.by_type('IfcOwnerHistory')[0] if schema == 'IFC2X3' else None
        if self.oh is not None:
            self.oh.ChangeAction = 'NOCHANGE'  # mandatory in IFC2X3, not set by the template
        composition = {'CompositionType': 'ELEMENT'} if schema == 'IFC2X3' else {}
        self.site = f.createIfcSite(ifcopenshell.guid.new(), self.oh, Name='Site',
                                    ObjectPlacement=self.placement(None), **composition)
        f.createIfcRelAggregates(ifcopenshell.guid.new(), self.oh, None, None, f.by_type('IfcProject')[0], [self.site])

    def placement(self, relative_to):
        rel = relative_to.ObjectPlacement if relative_to is not None else None
        origin = self.f.createIfcAxis2Placement3D(self.f.createIfcCartesianPoint((0., 0., 0.)))
        return self.f.createIfcLocalPlacement(rel, origin)

    def assembly(self, name, relative_to):
        # PredefinedType is mandatory in IFC2X3, optional later
        return self.f.createIfcElementAssembly(ifcopenshell.guid.new(), self.oh, Name=name,
                                               ObjectPlacement=self.placement(relative_to), PredefinedType='TRUSS')

    def members(self, n, relative_to):
        return [self.f.createIfcMember(ifcopenshell.guid.new(), self.oh, Name=f'Member {i + 1}',
                                       ObjectPlacement=self.placement(relative_to)) for i in range(n)]

    def contain(self, elements):
        self.f.createIfcRelContainedInSpatialStructure(ifcopenshell.guid.new(), self.oh, None, None, elements, self.site)

    def aggregate(self, whole, parts):
        self.f.createIfcRelAggregates(ifcopenshell.guid.new(), self.oh, None, None, whole, parts)

    def nest(self, whole, parts):
        self.f.createIfcRelNests(ifcopenshell.guid.new(), self.oh, None, None, whole, parts)


def with_parts(schema='IFC4'):
    m = Model(schema)
    a = m.assembly('Truss', m.site)
    m.contain([a])
    m.aggregate(a, m.members(2, a))
    return m.f


def without_parts(schema='IFC4'):
    # The members are contained in the site next to the assembly, not aggregated into it
    m = Model(schema)
    a = m.assembly('Truss', m.site)
    m.contain([a] + m.members(2, m.site))
    return m.f


def with_rel_nests_only():
    # IFC4 and later: IsDecomposedBy holds IfcRelAggregates only, nesting is IsNestedBy
    m = Model()
    a = m.assembly('Truss', m.site)
    m.contain([a])
    m.nest(a, m.members(2, a))
    return m.f


def ifc2x3_with_rel_nests_only():
    # IFC2X3: IfcRelNests is a subtype of IfcRelDecomposes, so it is part of IsDecomposedBy.
    # IfcRelNests.WR1 requires the nested objects to have the type of the nesting object,
    # so the outer assembly nests assemblies, and those aggregate the members.
    m = Model('IFC2X3')
    outer = m.assembly('Frame', m.site)
    m.contain([outer])
    inner = [m.assembly(f'Truss {i + 1}', outer) for i in range(2)]
    m.nest(outer, inner)
    for a in inner:
        m.aggregate(a, m.members(2, a))
    return m.f


def nested_assembly(inner_has_parts=True):
    # An assembly aggregated as a part of another assembly; both are checked
    m = Model()
    outer = m.assembly('Frame', m.site)
    m.contain([outer])
    inner = m.assembly('Truss', outer)
    m.aggregate(outer, [inner] + m.members(1, outer))
    if inner_has_parts:
        m.aggregate(inner, m.members(2, inner))
    return m.f


def no_assembly():
    m = Model()
    m.contain(m.members(2, m.site))
    return m.f


cases = {
    'pass-asm001-assembly_with_parts': lambda: with_parts(),
    'fail-asm001-assembly_without_parts': lambda: without_parts(),
    'fail-asm001-assembly_with_rel_nests_only': lambda: with_rel_nests_only(),
    'pass-asm001-assembly_nested_in_assembly': lambda: nested_assembly(),
    'fail-asm001-assembly_nested_in_assembly_without_parts': lambda: nested_assembly(inner_has_parts=False),
    'na-asm001-no_assembly': lambda: no_assembly(),
    'pass-asm001-ifc2x3-assembly_with_parts': lambda: with_parts('IFC2X3'),
    'fail-asm001-ifc2x3-assembly_without_parts': lambda: without_parts('IFC2X3'),
    'pass-asm001-ifc2x3-assembly_with_rel_nests_only': lambda: ifc2x3_with_rel_nests_only(),
    'pass-asm001-ifc4x3-assembly_with_parts': lambda: with_parts('IFC4X3_ADD2'),
    'fail-asm001-ifc4x3-assembly_without_parts': lambda: without_parts('IFC4X3_ADD2'),
}

if __name__ == '__main__':
    for name, make in cases.items():
        make().write(f'{name}.ifc')
