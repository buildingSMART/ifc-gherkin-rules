@informal-proposition
@ASM
@version1
Feature: ASM001 - Element assembly decomposition
The rule verifies that an IfcElementAssembly has an aggregation relationship to its contained parts, through the
inverse attribute IsDecomposedBy. An assembly that is itself a part of another assembly is checked in the same way.
In IFC2X3, IsDecomposedBy also includes IfcRelNests, so there an assembly that only nests other assemblies passes as well.
References:
- https://ifc43-docs.standards.buildingsmart.org/IFC/RELEASE/IFC4x3/HTML/lexical/IfcElementAssembly.htm

  Scenario: An element assembly is decomposed into parts
  IfcElementAssembly (IFC2X3, IFC4, IFC4.3), informal proposition 1: "The IfcElementAssembly shall have an aggregation
  relationship to the contained parts, i.e. the (INV) IsDecomposedBy relationship shall be utilized."

    Given An .IfcElementAssembly.

    Then .IsDecomposedBy. ^is not^ empty
