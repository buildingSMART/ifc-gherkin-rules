"""Test files for GEM007 - Closed shell and face set orientation. Run from this folder."""
import ifcopenshell
import ifcopenshell.guid
import ifcopenshell.template

TETRA = [(0., 0., 0.), (1., 0., 0.), (0., 1., 0.), (0., 0., 1.)]
TETRA_OUT = [(1, 3, 2), (1, 2, 4), (1, 4, 3), (2, 3, 4)]

CUBE = [(0., 0., 0.), (1., 0., 0.), (1., 1., 0.), (0., 1., 0.), (0., 0., 1.), (1., 0., 1.), (1., 1., 1.), (0., 1., 1.)]
CUBE_OUT = [(1, 4, 3, 2), (5, 6, 7, 8), (1, 2, 6, 5), (2, 3, 7, 6), (3, 4, 8, 7), (4, 1, 5, 8)]


def rev(faces):
    return [tuple(reversed(f)) for f in faces]


def new_file(schema='IFC4'):
    f = ifcopenshell.template.create(schema_identifier=schema)
    ctx = f.by_type('IfcGeometricRepresentationContext')[0]
    body = f.createIfcGeometricRepresentationSubContext('Body', 'Model', None, None, None, None, ctx, None, 'MODEL_VIEW', None)
    return f, body


def add_product(f, body, item, rep_type):
    # IFC2X3 requires OwnerHistory and CompositionType, later schemas leave them optional
    oh = f.by_type('IfcOwnerHistory')[0] if f.schema == 'IFC2X3' else None
    if oh is not None:
        oh.ChangeAction = 'NOCHANGE'  # mandatory in IFC2X3, not set by the template
    composition = {'CompositionType': 'ELEMENT'} if f.schema == 'IFC2X3' else {}
    rep = f.createIfcShapeRepresentation(body, 'Body', rep_type, [item])
    pds = f.createIfcProductDefinitionShape(Representations=[rep])
    proxy = f.createIfcBuildingElementProxy(
        ifcopenshell.guid.new(), oh, Name='Proxy',
        ObjectPlacement=f.createIfcLocalPlacement(
            RelativePlacement=f.createIfcAxis2Placement3D(f.createIfcCartesianPoint((0., 0., 0.)))),
        Representation=pds)
    site = f.createIfcSite(ifcopenshell.guid.new(), oh, Name='Site', **composition)
    f.createIfcRelAggregates(ifcopenshell.guid.new(), oh, None, None, f.by_type('IfcProject')[0], [site])
    f.createIfcRelContainedInSpatialStructure(ifcopenshell.guid.new(), oh, None, None, [proxy], site)


def tfs(faces, closed=True, pn=None, points=TETRA, schema='IFC4'):
    f, body = new_file(schema)
    pl = f.createIfcCartesianPointList3D(points)
    add_product(f, body, f.createIfcTriangulatedFaceSet(pl, None, closed, faces, pn), 'Tessellation')
    return f


def pfs(faces, closed=True):
    f, body = new_file()
    pl = f.createIfcCartesianPointList3D(CUBE)
    item = f.createIfcPolygonalFaceSet(pl, closed, [f.createIfcIndexedPolygonalFace(fc) for fc in faces], None)
    add_product(f, body, item, 'Tessellation')
    return f


def shell(f, faces, orientation=True, points=CUBE):
    pts = [f.createIfcCartesianPoint(p) for p in points]
    return f.createIfcClosedShell([
        f.createIfcFace([f.createIfcFaceOuterBound(f.createIfcPolyLoop([pts[i - 1] for i in fc]), orientation)])
        for fc in faces])


def brep(faces, orientation=True, schema='IFC4'):
    f, body = new_file(schema)
    add_product(f, body, f.createIfcFacetedBrep(shell(f, faces, orientation)), 'Brep')
    return f


# A void shell bounds the material from the inside: its normals point into the void, away from the
# material, so it is oriented opposite to the outer shell. Only the outer shell is checked.
CUBE_3 = [tuple(3. * c for c in p) for p in CUBE]


def brep_with_void(outer_faces, schema='IFC4'):
    f, body = new_file(schema)
    void = shell(f, rev(CUBE_OUT), points=[tuple(c + 1. for c in p) for p in CUBE])
    add_product(f, body, f.createIfcFacetedBrepWithVoids(shell(f, outer_faces, points=CUBE_3), [void]), 'Brep')
    return f


# PnIndex: the face indices point into PnIndex, which points into the coordinate list. The first two
# points are swapped in the list and swapped back by PnIndex; ignoring PnIndex would flip the orientation.
PN = (2, 1, 3, 4)
TETRA_REVERSED_POINTS = [TETRA[1], TETRA[0], TETRA[2], TETRA[3]]

# One triangle flipped: orientation inconsistent, left to GEM001
INCONSISTENT = [TETRA_OUT[0], TETRA_OUT[1], TETRA_OUT[2], (2, 4, 3)]

cases = {
    'pass-gem007-triangulated_face_set_outwards': lambda: tfs(TETRA_OUT),
    'fail-gem007-triangulated_face_set_inwards': lambda: tfs(rev(TETRA_OUT)),
    'pass-gem007-triangulated_face_set_pnindex_outwards': lambda: tfs(TETRA_OUT, pn=PN, points=TETRA_REVERSED_POINTS),
    'fail-gem007-triangulated_face_set_pnindex_inwards': lambda: tfs(rev(TETRA_OUT), pn=PN, points=TETRA_REVERSED_POINTS),
    'pass-gem007-triangulated_face_set_inconsistent_orientation_skipped': lambda: tfs(INCONSISTENT),
    'na-gem007-open_triangulated_face_set_inwards': lambda: tfs(rev(TETRA_OUT), closed=False),
    'pass-gem007-polygonal_face_set_outwards': lambda: pfs(CUBE_OUT),
    'fail-gem007-polygonal_face_set_inwards': lambda: pfs(rev(CUBE_OUT)),
    'pass-gem007-faceted_brep_outwards': lambda: brep(CUBE_OUT),
    'fail-gem007-faceted_brep_inwards': lambda: brep(rev(CUBE_OUT)),
    'pass-gem007-faceted_brep_inward_loops_reversed_by_bound_orientation': lambda: brep(rev(CUBE_OUT), orientation=False),
    'fail-gem007-faceted_brep_outward_loops_reversed_by_bound_orientation': lambda: brep(CUBE_OUT, orientation=False),
    'pass-gem007-faceted_brep_with_voids_void_shell_reversed': lambda: brep_with_void(CUBE_OUT),
    'fail-gem007-faceted_brep_with_voids_outer_shell_inwards': lambda: brep_with_void(rev(CUBE_OUT)),
    'pass-gem007-ifc2x3-faceted_brep_outwards': lambda: brep(CUBE_OUT, schema='IFC2X3'),
    'fail-gem007-ifc2x3-faceted_brep_inwards': lambda: brep(rev(CUBE_OUT), schema='IFC2X3'),
    # In IFC2X3 IfcFacetedBrepWithVoids is not a subtype of IfcFacetedBrep but of IfcManifoldSolidBrep
    'pass-gem007-ifc2x3-faceted_brep_with_voids_void_shell_reversed': lambda: brep_with_void(CUBE_OUT, schema='IFC2X3'),
    'fail-gem007-ifc2x3-faceted_brep_with_voids_outer_shell_inwards': lambda: brep_with_void(rev(CUBE_OUT), schema='IFC2X3'),
    'pass-gem007-ifc4x3-triangulated_face_set_outwards': lambda: tfs(TETRA_OUT, schema='IFC4X3_ADD2'),
    'fail-gem007-ifc4x3-triangulated_face_set_inwards': lambda: tfs(rev(TETRA_OUT), schema='IFC4X3_ADD2'),
}

if __name__ == '__main__':
    for name, make in cases.items():
        make().write(f'{name}.ifc')
