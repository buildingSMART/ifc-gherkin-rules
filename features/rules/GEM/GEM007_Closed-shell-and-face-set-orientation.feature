@informal-proposition
@GEM
@version1
Feature: GEM007 - Closed shell and face set orientation
The rule verifies that closed geometry has its faces pointing outwards: the outer shell of an IfcFacetedBrep or
IfcFacetedBrepWithVoids, and an IfcTriangulatedFaceSet or IfcPolygonalFaceSet with Closed = TRUE, must enclose a positive
signed volume. Void shells are not checked, nor are advanced breps (curved faces). Shells with an inconsistent face
orientation are left to GEM001.
- https://ifc43-docs.standards.buildingsmart.org/IFC/RELEASE/IFC4x3/HTML/lexical/IfcManifoldSolidBrep.htm
- https://ifc43-docs.standards.buildingsmart.org/IFC/RELEASE/IFC4x3/HTML/lexical/IfcTriangulatedFaceSet.htm
- https://ifc43-docs.standards.buildingsmart.org/IFC/RELEASE/IFC4x3/HTML/lexical/IfcPolygonalFaceSet.htm

  Scenario Outline: Outer shell of a faceted brep
  IfcManifoldSolidBrep (IFC2X3, IFC4, IFC4.3), informal proposition 4: "The shell normals shall agree with the B-rep
  normal and point away from the solid represented by the B-rep." Attribute Outer: "The shell normal shall point away
  from the interior of the solid."

    Given An .<entity>. ^without subtypes^
    Given Its attribute .Outer.

    Then The face normals must point away from the enclosed volume

    # EIfcFacetedBrepWithVoids is a subtype of IfcFacetedBrep in IFC4 and later, not in IFC2X3
    Examples:
      | entity                  |
      | IfcFacetedBrep          |
      | IfcFacetedBrepWithVoids |

  Scenario Outline: Closed tessellated face sets
  IfcTriangulatedFaceSet and IfcPolygonalFaceSet (IFC4.3), informal proposition 1: "the topological normal at each point
  on the boundary of the triangulated [polygonal] face set shall point away from the material of the solid."

    Given An .<entity>.
    Given .Closed. ^is^ True

    Then The face normals must point away from the enclosed volume

    Examples:
      | entity                 |
      | IfcTriangulatedFaceSet |
      | IfcPolygonalFaceSet    |
