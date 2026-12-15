import functools
import math
import warnings

import numpy as np
import ifcopenshell.util.placement
import ifcopenshell.util.unit
from pyproj import CRS
from pyproj.exceptions import CRSError, ProjError
from pyproj.transformer import TransformerGroup

from validation_handling import gherkin_ifc
from steps.crs import get_horizontal_unit_factors, get_projected_crs

from . import ValidationOutcome, OutcomeSeverity


# --- thresholds (measured on production, see the feature descriptions) --------------------------------------
LOCAL_MODEL_MAX_M = 10_000.0            # placements within 10 km of the engineering origin are local coordinates;
                                        # placements 10 km or more away carry map coordinates (identity conversion)
ZERO_ORIGIN_TOLERANCE = 1e-6            # Eastings/Northings within this (in the map unit) count as 0
AREA_OF_USE_TOLERANCE_DEG = 1.0         # GRF012
SITE_REFERENCE_TOLERANCE_M = 50.0       # GRF010 scenario 1
DATUM_DIAGNOSIS_TOLERANCE_M = 5.0       # GRF010: "on the datum of the map CRS" when within 5 m on that datum
MAP_UNIT_REL_TOL = 1e-7                 # GRF011
MAP_UNIT_EFFECT_GATE_M = 0.1            # GRF011: report a unit mismatch only when it moves the model by 0.1 m or more
WGS84 = 4326
HORIZONTAL_EAST_NORTH = frozenset({"east", "north"})
VERTICAL_DIRECTIONS = frozenset({"up", "down"})

# RefLatitude/RefLongitude values that authoring tools write when the user never set a location
KNOWN_DEFAULT_REFERENCE_POINTS = {
    (42.4149, -71.2581): "default location of an authoring tool (Boston, MA)",
    (42.3587, -71.0567): "default location of an authoring tool (Boston, MA)",
    (42.387, -71.242): "default location of an authoring tool (Boston, MA)",
    (37.795, -122.394): "default location of an authoring tool (San Francisco, CA)",
}


# --- CRS resolution ------------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def resolve_crs(name):
    """pyproj CRS for an IfcCoordinateReferenceSystem.Name, or None when pyproj cannot resolve it ('WKT', labels).
    A bound CRS (a definition with a TOWGS84 clause) is unwrapped to the CRS it binds."""
    if not name:
        return None
    try:
        crs = CRS.from_user_input(str(name).strip())
    except (CRSError, TypeError, ValueError):
        return None
    return crs.source_crs if crs.is_bound and crs.source_crs is not None else crs


def horizontal_part(crs):
    """The projected or geographic part of a (compound) CRS."""
    if crs.is_compound:
        return next((sub for sub in crs.sub_crs_list if sub.is_projected or sub.is_geographic), None)
    return crs


def has_vertical_component(crs):
    if crs.is_compound and any(sub.is_vertical for sub in crs.sub_crs_list):
        return True
    return any(axis.direction in VERTICAL_DIRECTIONS for axis in crs.axis_info)


def has_east_north_axes(projected):
    """True when the horizontal axes of the projected CRS are east and north, so that Eastings and Northings have their
    IFC meaning. Krovak (EPSG:2065, axes south and west) and the like give False."""
    directions = {axis.direction for axis in projected.axis_info if axis.direction not in VERTICAL_DIRECTIONS}
    return directions == HORIZONTAL_EAST_NORTH


def single_axis_unit_factor(crs):
    """Metres per unit of the horizontal axes of a projected CRS, or None when it is not a single value."""
    factors = get_horizontal_unit_factors(crs)
    return next(iter(factors)) if len(factors) == 1 else None


def resolved_target(operation):
    """(IfcProjectedCRS, pyproj CRS, projected part) for a coordinate operation whose target is an IfcProjectedCRS with
    a resolvable name that has a projected part; None otherwise."""
    target = getattr(operation, "TargetCRS", None)
    if target is None or not target.is_a("IfcProjectedCRS"):
        return None
    crs = resolve_crs(target.Name)
    projected = get_projected_crs(crs) if crs is not None else None
    if projected is None:
        return None
    return target, crs, projected


def first_transformer(source, destination):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            group = TransformerGroup(source, destination, always_xy=True)
        except (CRSError, ProjError):
            return None
    return group.transformers[0] if group.transformers else None


@functools.lru_cache(maxsize=None)
def wgs84_transformer(name):
    """(transformer to WGS 84 lon/lat, ballpark?) for a resolvable projected (or compound) CRS name with east/north axes,
    (None, True) otherwise."""
    crs = resolve_crs(name)
    projected = get_projected_crs(crs) if crs is not None else None
    if projected is None or not has_east_north_axes(projected):
        return None, True
    transformer = first_transformer(projected, WGS84)
    if transformer is None:
        return None, True
    return transformer, "ballpark" in (transformer.description or "").lower()


@functools.lru_cache(maxsize=None)
def own_datum_transformer(name):
    """Inverse projection only (no datum shift): projected coordinates -> lon/lat on the CRS's own geodetic datum."""
    crs = resolve_crs(name)
    projected = get_projected_crs(crs) if crs is not None else None
    if projected is None or not has_east_north_axes(projected) or projected.geodetic_crs is None:
        return None
    return first_transformer(projected, projected.geodetic_crs)


# --- units -------------------------------------------------------------------------------------------------------
def length_unit_factor(unit):
    """Metres per unit of an IfcNamedUnit of type LENGTHUNIT (SI with prefix, or conversion based), else None."""
    if unit is None or getattr(unit, "UnitType", None) != "LENGTHUNIT":
        return None
    factor = 1.0
    try:
        while unit.is_a("IfcConversionBasedUnit"):
            conversion = unit.ConversionFactor
            factor *= float(conversion.ValueComponent.wrappedValue)
            unit = conversion.UnitComponent
        if unit.is_a("IfcSIUnit") and unit.Name == "METRE":
            return factor * ifcopenshell.util.unit.get_prefix_multiplier(unit.Prefix)
    except (AttributeError, TypeError, ValueError):
        pass
    return None


def unit_label(unit):
    """'MILLIMETRE', 'US SURVEY FOOT', ... for any IfcNamedUnit, also a malformed one; the entity type as a last resort."""
    name = getattr(unit, "Name", None)
    prefix = getattr(unit, "Prefix", None) or ""
    return f"{prefix}{name}" if name else unit.is_a()


def project_unit_factor(model):
    """Metres per project length unit, or None when the unit assignment cannot be interpreted."""
    try:
        factor = float(ifcopenshell.util.unit.calculate_unit_scale(model, unit_type="LENGTHUNIT"))
    except Exception:  # noqa: BLE001 - ifcopenshell raises assorted errors on malformed unit assignments
        return None
    return factor if math.isfinite(factor) and factor > 0 else None


def map_unit_factor(projected_crs, model):
    """Metres per unit of Eastings/Northings: MapUnit, or the project length unit when MapUnit is omitted (IFC 4.3)."""
    map_unit = getattr(projected_crs, "MapUnit", None)
    if map_unit is not None:
        return length_unit_factor(map_unit)
    return project_unit_factor(model)


def map_unit_omitted_and_ambiguous(projected_crs, model):
    """True when MapUnit is omitted while the project unit differs from the CRS axis unit (GRF011 territory)."""
    if getattr(projected_crs, "MapUnit", None) is not None:
        return False
    crs = resolve_crs(projected_crs.Name)
    axis = single_axis_unit_factor(crs) if crs is not None else None
    project = project_unit_factor(model)
    return axis is not None and project is not None and not math.isclose(project, axis, rel_tol=MAP_UNIT_REL_TOL)


# --- angles and distances --------------------------------------------------------------------------------------
def compound_angle_to_degrees(values):
    """IfcCompoundPlaneAngleMeasure [degrees, minutes, seconds, (millionths)] -> decimal degrees, or None."""
    try:
        parts = [int(v) for v in values]
    except (TypeError, ValueError):
        return None
    if len(parts) not in (3, 4):
        return None
    sign = -1.0 if any(p < 0 for p in parts) else 1.0
    d, m, s = (abs(p) for p in parts[:3])
    millionths = abs(parts[3]) if len(parts) == 4 else 0
    return sign * (d + m / 60.0 + s / 3600.0 + millionths / 3.6e9)


def haversine_m(lat1, lon1, lat2, lon2):
    """Great-circle distance in metres; inf when a coordinate is not finite."""
    if not all(math.isfinite(v) for v in (lat1, lon1, lat2, lon2)):
        return math.inf
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(min(1.0, max(0.0, a))))


def inside_area_of_use(lon, lat, area, tolerance_deg):
    if not (math.isfinite(lon) and math.isfinite(lat)):
        return False
    if not (area.south - tolerance_deg <= lat <= area.north + tolerance_deg):
        return False
    west, east = area.west - tolerance_deg, area.east + tolerance_deg
    if area.west <= area.east:
        return west <= lon <= east
    return lon >= west or lon <= east  # the area crosses the antimeridian


def fmt_distance(metres):
    return f"{metres:,.0f} m" if metres < 1000 else f"{metres / 1000:,.1f} km"


# --- placements --------------------------------------------------------------------------------------------------
def axis2placement_matrix(placement):
    try:
        return ifcopenshell.util.placement.get_axis2placement(placement)
    except Exception:  # noqa: BLE001 - malformed placements (missing points, wrong dimensions)
        return None


def compute_placement_positions(model):
    """Effective positions (project units, without the context's WorldCoordinateSystem) of every IfcProduct with an
    IfcLocalPlacement. Iterative along PlacementRelTo, so deep chains do not hit the recursion limit and a cycle ends
    the walk; a chain through a non-local or malformed placement yields no position."""
    matrices = {}  # placement id -> 4x4 matrix, or None when the chain cannot be resolved

    def matrix_of(placement):
        chain, seen = [], set()
        current = placement
        while current is not None and current.id() not in matrices and current.id() not in seen:
            seen.add(current.id())
            chain.append(current)
            current = current.PlacementRelTo if current.is_a("IfcLocalPlacement") else None
        if current is None:
            base = np.eye(4)
        elif current.id() in matrices:
            base = matrices[current.id()]
        else:
            base = None  # a cycle in PlacementRelTo
        for item in reversed(chain):
            own = axis2placement_matrix(item.RelativePlacement) if item.is_a("IfcLocalPlacement") else None
            base = base @ own if base is not None and own is not None else None
            matrices[item.id()] = base
        return base

    positions = []
    try:
        products = model.by_type("IfcProduct")
    except RuntimeError:
        products = []
    for product in products:
        placement = product.ObjectPlacement
        if placement is None or not placement.is_a("IfcLocalPlacement"):
            continue
        matrix = matrix_of(placement)
        if matrix is not None and np.all(np.isfinite(matrix[:3, 3])):
            positions.append(matrix[:3, 3].copy())
    return positions


_placement_cache = {}  # id(model) -> (model, positions); the stored model reference keeps the id from being reused


def placement_positions(model):
    """compute_placement_positions, computed once per model (all features of a behave process share the model)."""
    entry = _placement_cache.get(id(model))
    if entry is not None and entry[0] is model:
        return entry[1]
    positions = compute_placement_positions(model)
    _placement_cache.clear()
    _placement_cache[id(model)] = (model, positions)
    return positions


def largest_placement_m(model):
    """Largest distance of a product placement from the engineering origin, in metres: 0.0 without placements, None
    when the project length unit is unknown."""
    unit_m = project_unit_factor(model)
    if unit_m is None:
        return None
    return max((float(np.linalg.norm(p)) for p in placement_positions(model)), default=0.0) * unit_m


def placements_carry_map_coordinates(model):
    """True when at least one placement is 10 km or more from the engineering origin (an identity conversion)."""
    largest = largest_placement_m(model)
    return largest is not None and largest >= LOCAL_MODEL_MAX_M


def context_of(operation):
    source = getattr(operation, "SourceCRS", None)
    return source if source is not None and source.is_a("IfcGeometricRepresentationContext") else None


def inverse_wcs(operation):
    """inv(WorldCoordinateSystem) of the operation's context, as ifcopenshell.util.geolocation applies it; identity when
    absent or singular."""
    ctx = context_of(operation)
    wcs = axis2placement_matrix(ctx.WorldCoordinateSystem) if ctx is not None and ctx.WorldCoordinateSystem is not None else None
    if wcs is None:
        return np.eye(4)
    try:
        return np.linalg.inv(wcs)
    except np.linalg.LinAlgError:
        return np.eye(4)


def to_local(matrix, position):
    return (matrix @ np.array([*position, 1.0]))[:3]


def site_placement_local(model, operation):
    """The first IfcSite's placement origin in engineering coordinates (project units, inverse WorldCoordinateSystem
    applied), or None without a site or a resolvable local placement."""
    try:
        sites = model.by_type("IfcSite")
    except RuntimeError:
        return None
    placement = sites[0].ObjectPlacement if sites else None
    if placement is None or not placement.is_a("IfcLocalPlacement"):
        return None
    try:
        local = inverse_wcs(operation) @ ifcopenshell.util.placement.get_local_placement(placement)
    except Exception:  # noqa: BLE001 - malformed placement chain
        return None
    position = local[:3, 3]
    return position if np.all(np.isfinite(position)) else None


def farthest_placement_local(model, operation):
    """The product placement farthest from the engineering origin, inverse WorldCoordinateSystem applied, or None."""
    wcs_inv = inverse_wcs(operation)
    positions = [to_local(wcs_inv, p) for p in placement_positions(model)]
    return max(positions, key=lambda v: float(np.linalg.norm(v)), default=None)


# --- coordinate operations -------------------------------------------------------------------------------------
def finite(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def plan_coordinates(operation):
    """(E, N) of a coordinate operation as floats in the map unit: Eastings/Northings of an IfcMapConversion, or the
    length coordinates of an IfcRigidOperation. None when they are missing, not numeric or not finite."""
    if operation.is_a("IfcMapConversion"):
        e, n = finite(operation.Eastings), finite(operation.Northings)
    elif operation.is_a("IfcRigidOperation"):
        first, second = operation.FirstCoordinate, operation.SecondCoordinate
        if not (hasattr(first, "is_a") and hasattr(second, "is_a")
                and first.is_a("IfcLengthMeasure") and second.is_a("IfcLengthMeasure")):
            return None
        e, n = finite(first.wrappedValue), finite(second.wrappedValue)
    else:
        return None
    return None if e is None or n is None else (e, n)


def is_zero_origin(coords):
    return abs(coords[0]) <= ZERO_ORIGIN_TOLERANCE and abs(coords[1]) <= ZERO_ORIGIN_TOLERANCE


def local_to_map(operation, coords, xyz_project_units):
    """Apply an IfcMapConversion (scale, rotation, translation) to a local point. Result in the map unit."""
    x, y = float(xyz_project_units[0]), float(xyz_project_units[1])
    a, b = finite(operation.XAxisAbscissa), finite(operation.XAxisOrdinate)
    a, b = (1.0, 0.0) if a is None or b is None else (a, b)
    norm = math.hypot(a, b) or 1.0
    a, b = a / norm, b / norm
    scale = finite(operation.Scale) or 1.0
    fx = fy = 1.0
    if operation.is_a("IfcMapConversionScaled"):
        fx, fy = finite(operation.FactorX) or 1.0, finite(operation.FactorY) or 1.0
    e = coords[0] + scale * fx * (a * x - b * y)
    n = coords[1] + scale * fy * (b * x + a * y)
    return e, n


def map_to_lonlat(operation, e, n, model, unit_m=None):
    """Map coordinates (in the map unit) -> (lon, lat) in WGS 84, or None when the CRS or the unit cannot be resolved.
    The result may be non-finite when the coordinates lie outside the domain of the projection. unit_m overrides the map
    unit factor."""
    resolved = resolved_target(operation)
    if resolved is None:
        return None
    target, _, projected = resolved
    transformer, _ = wgs84_transformer(target.Name)
    axis = single_axis_unit_factor(projected)
    unit = unit_m if unit_m is not None else map_unit_factor(target, model)
    if transformer is None or axis is None or not unit:
        return None
    k = unit / axis
    try:
        lon, lat = transformer.transform(e * k, n * k)
    except ProjError:
        return None
    return float(lon), float(lat)


def map_conversions(model):
    try:
        return [op for op in model.by_type("IfcMapConversion") if op.TargetCRS is not None and op.TargetCRS.is_a("IfcProjectedCRS")]
    except RuntimeError:
        return []


def primary_map_conversion(model):
    """The map conversion that places the model: the one on the 'Model' parent context when there are several."""
    def rank(operation):
        ctx = context_of(operation)
        return (ctx is None or ctx.is_a("IfcGeometricRepresentationSubContext"), getattr(ctx, "ContextType", None) != "Model")
    return min(map_conversions(model), key=rank, default=None)


def operations_targeting(model, crs_instance):
    try:
        return [op for op in model.by_type("IfcCoordinateOperation") if op.TargetCRS == crs_instance]
    except RuntimeError:
        return []


def plan_georeferenced(model, operation):
    """True when the model is really georeferenced in plan: placements that carry map coordinates, or a non-zero origin
    that lands inside the CRS area of use (or in a CRS without a published area)."""
    if placements_carry_map_coordinates(model):
        return True
    coords = plan_coordinates(operation)
    if coords is None or is_zero_origin(coords):
        return False
    lonlat = map_to_lonlat(operation, coords[0], coords[1], model)
    if lonlat is None:
        return False
    area = resolved_target(operation)[1].area_of_use
    return area is None or inside_area_of_use(lonlat[0], lonlat[1], area, AREA_OF_USE_TOLERANCE_DEG)



# GRF009 - Map conversion origin placeholder

@gherkin_ifc.step("The map conversion origin must not be the false origin of the target CRS")
def step_impl(context, inst):
    """Error when Eastings and Northings are both 0, the target is a resolvable projected EPSG CRS, and the model is
    in local coordinates: at least one product has a placement, and no product sits more than 10 km from the
    engineering origin (placement chain without the context's WorldCoordinateSystem). Zero Eastings and Northings
    with placements that carry map coordinates (an identity conversion) are not reported."""
    coords = plan_coordinates(inst)
    if resolved_target(inst) is None or coords is None or not is_zero_origin(coords):
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
        return
    largest = largest_placement_m(context.model)
    if not largest or largest > LOCAL_MODEL_MAX_M:
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
        return
    yield ValidationOutcome(
        inst=inst,
        observed=f"Eastings and Northings are both 0 while the model uses local coordinates (largest placement "
                 f"{fmt_distance(largest)} from the origin): the model is placed at the false origin of {inst.TargetCRS.Name}",
        severity=OutcomeSeverity.ERROR,
    )



# GRF010 - Site reference point consistent with the map conversion

def site_reference_point(site):
    lat = compound_angle_to_degrees(site.RefLatitude) if site.RefLatitude else None
    lon = compound_angle_to_degrees(site.RefLongitude) if site.RefLongitude else None
    return lat, lon


def reference_distances(model, operation, lat, lon):
    """Distances (m) between the reference point and the converted site placement, one per unit reading of
    Eastings/Northings (two readings when MapUnit is omitted in a project whose unit differs from the CRS unit).
    For an identity conversion with the site at the local origin, the product placements are used instead and the
    smallest distance counts. Returns a list of (distance_m, lon, lat, e, n, unit_m), or None when nothing can be
    computed."""
    target = operation.TargetCRS
    coords = plan_coordinates(operation)
    local = site_placement_local(model, operation)
    unit_m = project_unit_factor(model)
    if coords is None or local is None or unit_m is None:
        return None
    candidates = [local]
    if is_zero_origin(coords) and float(np.linalg.norm(local[:2])) * unit_m < 1.0:
        wcs_inv = inverse_wcs(operation)
        candidates = [to_local(wcs_inv, p) for p in placement_positions(model)] or candidates
    readings = [map_unit_factor(target, model)]
    if map_unit_omitted_and_ambiguous(target, model):
        readings.append(single_axis_unit_factor(resolve_crs(target.Name)))
    results = []
    for reading in readings:
        if not reading:
            continue
        best = None
        for p in candidates:
            e, n = local_to_map(operation, coords, p)
            lonlat = map_to_lonlat(operation, e, n, model, unit_m=reading)
            if lonlat is None:
                continue
            d = haversine_m(lat, lon, lonlat[1], lonlat[0])
            if math.isfinite(d) and (best is None or d < best[0]):
                best = (d, lonlat[0], lonlat[1], e, n, reading)
        if best is not None:
            results.append(best)
    return results or None


def datum_diagnosis(operation, e, n, unit_m, lat, lon):
    """Name of the map CRS's geodetic datum when the reference point matches the position read on that datum."""
    target = operation.TargetCRS
    transformer = own_datum_transformer(target.Name)
    projected = get_projected_crs(resolve_crs(target.Name))
    axis = single_axis_unit_factor(projected) if projected is not None else None
    if transformer is None or axis is None:
        return None
    try:
        k = unit_m / axis
        own_lon, own_lat = transformer.transform(e * k, n * k)
    except ProjError:
        return None
    if haversine_m(lat, lon, own_lat, own_lon) > DATUM_DIAGNOSIS_TOLERANCE_M:
        return None
    datum = getattr(projected, "datum", None)
    return datum.name if datum is not None else projected.geodetic_crs.name


def reference_point_explanation(model, operation, best, lat, lon):
    """What the mismatching reference point most likely is: swapped latitude and longitude, the position of map
    coordinates (0, 0), or a software default. Empty string when none of these fits."""
    _, conv_lon, conv_lat, _, _, unit_m = best
    if abs(lon) <= 90.0 and haversine_m(lon, lat, conv_lat, conv_lon) <= SITE_REFERENCE_TOLERANCE_M:
        return "; RefLatitude and RefLongitude are swapped"
    false_origin = map_to_lonlat(operation, 0.0, 0.0, model, unit_m=unit_m)
    if false_origin is not None and haversine_m(lat, lon, false_origin[1], false_origin[0]) <= SITE_REFERENCE_TOLERANCE_M:
        return "; the reference point is the position of map coordinates (0, 0), not of the site placement"
    for (dlat, dlon), label in KNOWN_DEFAULT_REFERENCE_POINTS.items():
        if abs(lat - dlat) < 5e-4 and abs(lon - dlon) < 5e-4:
            return f"; the reference point is the {label}"
    return ""


@gherkin_ifc.step("The site reference point must lie within 50 metres of the site placement converted through the map conversion")
def step_impl(context, inst):
    """IfcSite.RefLatitude/RefLongitude locate the site placement origin in WGS 84 (IFC). The site placement is taken
    through the IfcMapConversion of the model (inverse WorldCoordinateSystem, scale, rotation, translation) into the
    map CRS and then to WGS 84 with pyproj; the two positions must agree within 50 m. Not checked without a map
    conversion to a resolvable projected CRS, for a ballpark-only transformation, or for a (0,0,0,0) reference point
    (GRF010 scenario 2). When MapUnit is omitted in a project whose unit differs from the CRS unit, both unit readings
    must exceed the tolerance before an error is reported."""
    lat, lon = site_reference_point(inst)
    operation = primary_map_conversion(context.model)
    if lat is None or lon is None or (lat == 0.0 and lon == 0.0) or operation is None:
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
        return
    transformer, ballpark = wgs84_transformer(operation.TargetCRS.Name)
    results = reference_distances(context.model, operation, lat, lon) if transformer is not None and not ballpark else None
    if not results:
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
        return
    if any(d <= SITE_REFERENCE_TOLERANCE_M for d, *_ in results):
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
        return
    best = min(results, key=lambda r: r[0])
    d, _, _, e, n, unit_m = best
    datum = datum_diagnosis(operation, e, n, unit_m, lat, lon)
    if datum is not None:
        yield ValidationOutcome(
            inst=inst,
            observed=f"RefLatitude and RefLongitude are on {datum} instead of WGS 84: {fmt_distance(d)} from the site "
                     f"placement converted through the map conversion",
            severity=OutcomeSeverity.ERROR,
        )
        return
    yield ValidationOutcome(
        inst=inst,
        observed=f"RefLatitude and RefLongitude ({lat:.4f}, {lon:.4f}) lie {fmt_distance(d)} from the site placement "
                 f"converted through the map conversion to {operation.TargetCRS.Name}"
                 + reference_point_explanation(context.model, operation, best, lat, lon),
        severity=OutcomeSeverity.ERROR,
    )


@gherkin_ifc.step("RefLatitude and RefLongitude must not both be 0 when a map conversion is present")
def step_impl(context, inst):
    """A reference point of (0,0,0,0) is a placeholder ("Null Island"); it is reported when the model is otherwise
    georeferenced with an IfcMapConversion."""
    lat, lon = site_reference_point(inst)
    if lat == 0.0 and lon == 0.0 and map_conversions(context.model):
        yield ValidationOutcome(
            inst=inst,
            observed="RefLatitude and RefLongitude are both 0 (Null Island) while the model has an IfcMapConversion",
            severity=OutcomeSeverity.ERROR,
        )
    else:
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)



# GRF011 - Map unit of the projected CRS

def model_distance_from_false_origin_m(model, operations, axis_m):
    """How far the model sits from the false origin of the CRS, in metres: Eastings/Northings read in the CRS axis unit,
    or the largest placement for a zero origin (0.0 when that cannot be determined)."""
    distances = []
    for op in operations:
        coords = plan_coordinates(op)
        if coords is not None and not is_zero_origin(coords):
            distances.append(math.hypot(*coords) * axis_m)
    if distances:
        return max(distances)
    return largest_placement_m(model) or 0.0


def map_unit_mismatch(model, crs_instance, declared_m, declared_label):
    """Shared by both GRF011 scenarios: compare a unit factor for Eastings/Northings with the CRS axis unit. Returns the
    error message, or None when the units agree or cannot be compared."""
    crs = resolve_crs(crs_instance.Name)
    axis = single_axis_unit_factor(crs) if crs is not None else None
    operations = operations_targeting(model, crs_instance)
    if axis is None or not operations:
        return None
    if declared_m is None:
        return (f"{declared_label} is not a length unit that can be resolved, so the unit of Eastings and Northings is "
                f"unknown; the axis unit of {crs_instance.Name} is {axis:g} m")
    if math.isclose(declared_m, axis, rel_tol=MAP_UNIT_REL_TOL):
        return None
    effect = abs(declared_m / axis - 1.0) * model_distance_from_false_origin_m(model, operations, axis)
    if effect < MAP_UNIT_EFFECT_GATE_M:
        return None
    return (f"{declared_label} ({declared_m:g} m) differs from the axis unit of {crs_instance.Name} ({axis:g} m), which moves "
            f"the model by about {fmt_distance(effect)}; give MapUnit as the unit of the CRS and Scale as the project length "
            f"unit divided by that unit")


@gherkin_ifc.step("The map unit must be equal to the horizontal axis unit of the CRS")
def step_impl(context, inst):
    """IfcProjectedCRS with MapUnit: the unit must equal the horizontal axis unit of the EPSG CRS. Only a CRS that is the
    TargetCRS of a coordinate operation is checked; a mismatch is reported when it moves the model by 0.1 m or more."""
    map_unit = inst.MapUnit
    label = f"MapUnit {unit_label(map_unit)}" if map_unit is not None else "MapUnit"
    message = map_unit_mismatch(context.model, inst, length_unit_factor(map_unit), label)
    if message is None:
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
    else:
        yield ValidationOutcome(
            inst=inst,
            observed=message,
            severity=OutcomeSeverity.ERROR,
        )


@gherkin_ifc.step("The project length unit must be equal to the horizontal axis unit of the CRS")
def step_impl(context, inst):
    """IfcProjectedCRS without MapUnit: Eastings and Northings are then in the project length unit (IFC 4.3), which must
    equal the horizontal axis unit of the EPSG CRS, otherwise MapUnit has to be given. Not checked when the project
    length unit cannot be interpreted."""
    unit_m = project_unit_factor(context.model)
    if unit_m is None:
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
        return
    message = map_unit_mismatch(context.model, inst, unit_m, "MapUnit is omitted, so the project length unit")
    if message is None:
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
    else:
        yield ValidationOutcome(
            inst=inst,
            observed=message,
            severity=OutcomeSeverity.ERROR,
        )



# GRF012 - Georeferenced model within the area of use of the map CRS

def model_position_local(model, operation, coords):
    """The engineering-coordinate point that stands for the model: the site placement origin (inverse WCS applied) for
    a conversion with an origin; for an identity conversion (origin 0) the product placement farthest from the origin,
    and only when the placements carry map coordinates. None when the model is not georeferenced in plan (GRF009's
    concern) or nothing can be located."""
    if is_zero_origin(coords):
        return farthest_placement_local(model, operation) if placements_carry_map_coordinates(model) else None
    local = site_placement_local(model, operation)
    return local if local is not None else np.zeros(3)


@gherkin_ifc.step("The georeferenced model must lie within the area of use of the target CRS")
def step_impl(context, inst):
    """The site placement origin (or, for an identity conversion, the product placements) is taken through the
    IfcMapConversion to the map CRS and to WGS 84; it must lie within the EPSG area of use of the CRS, with a margin of
    1 degree. Coordinates that cannot be converted to a position on the earth are an error too. Not checked when the CRS
    cannot be resolved, has no area of use or has axes other than east and north, when MapUnit is omitted in a project
    whose unit differs from the CRS unit (GRF011 reports that), or for a placeholder origin (GRF009 reports that)."""
    resolved = resolved_target(inst)
    coords = plan_coordinates(inst)
    if resolved is None or coords is None:
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
        return
    target, crs, _ = resolved
    area = crs.area_of_use
    local = model_position_local(context.model, inst, coords)
    if area is None or local is None or map_unit_omitted_and_ambiguous(target, context.model):
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
        return
    e, n = local_to_map(inst, coords, local)
    lonlat = map_to_lonlat(inst, e, n, context.model)
    if lonlat is None:
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
        return
    lon, lat = lonlat
    if inside_area_of_use(lon, lat, area, AREA_OF_USE_TOLERANCE_DEG):
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
    elif not (math.isfinite(lon) and math.isfinite(lat)):
        yield ValidationOutcome(
            inst=inst,
            observed=f"the map coordinates of the model ({e:,.0f}, {n:,.0f}) cannot be converted to a position on the earth "
                     f"with {target.Name}; the values, their unit or the CRS are wrong",
            severity=OutcomeSeverity.ERROR,
        )
    else:
        yield ValidationOutcome(
            inst=inst,
            observed=f"the model lands at latitude {lat:.1f}, longitude {lon:.1f}, outside the area of use of {target.Name} "
                     f"({area.name}: longitude {area.west:g} to {area.east:g}, latitude {area.south:g} to {area.north:g}); "
                     f"the values, their unit, the axis order or the CRS are wrong",
            severity=OutcomeSeverity.ERROR,
        )



# GRF013 - Vertical datum for 3D georeferencing (IFC 4.3)

@gherkin_ifc.step("The target CRS of a 3D context must define a vertical datum")
def step_impl(context, inst):
    """For an IfcCoordinateOperation whose SourceCRS is a 3D IfcGeometricRepresentationContext and whose TargetCRS is an
    IfcProjectedCRS identified by a resolvable EPSG name: the CRS must have a vertical component (a compound CRS such
    as EPSG:7415) or VerticalDatum must be given. Only models that are georeferenced in plan are checked; placeholder
    georeferencing is GRF009's concern. The validity of a datum that is given stays with GRF007."""
    ctx = context_of(inst)
    target = getattr(inst, "TargetCRS", None)
    crs = resolve_crs(target.Name) if target is not None and target.is_a("IfcProjectedCRS") else None
    if crs is None or ctx is None or ctx.CoordinateSpaceDimension != 3 or has_vertical_component(crs) or target.VerticalDatum:
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
        return
    if not plan_georeferenced(context.model, inst):
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
        return
    yield ValidationOutcome(
        inst=inst,
        observed=f"{target.Name} ({crs.name}) defines no height reference and VerticalDatum is empty while the context is "
                 f"3D; use a compound CRS (for example EPSG:7415 for RD New with NAP heights) or give VerticalDatum",
        severity=OutcomeSeverity.ERROR,
    )



# GRF014 - Rigid operation coordinates match the kind of target CRS (IFC 4.3)

LENGTH_MEASURES = frozenset({"IfcLengthMeasure", "IfcPositiveLengthMeasure", "IfcNonNegativeLengthMeasure"})
ANGLE_MEASURES = frozenset({"IfcPlaneAngleMeasure", "IfcPositivePlaneAngleMeasure"})


def crs_kind(target):
    """'projected' or 'geographic' from the EPSG definition when the name resolves, else from the entity type; None otherwise."""
    if target is None:
        return None
    crs = resolve_crs(getattr(target, "Name", None))
    horizontal = horizontal_part(crs) if crs is not None else None
    if horizontal is not None and horizontal.is_projected:
        return "projected"
    if horizontal is not None and horizontal.is_geographic:
        return "geographic"
    if target.is_a("IfcProjectedCRS"):
        return "projected"
    if target.is_a("IfcGeographicCRS"):
        return "geographic"
    return None


@gherkin_ifc.step("The coordinate measure types must match the kind of the target CRS")
def step_impl(context, inst):
    """IfcRigidOperation: FirstCoordinate and SecondCoordinate are lengths for a projected (map) CRS and plane angles for
    a geographic CRS. The kind of CRS comes from the EPSG definition when the name resolves (the IFC 4.3 documentation
    uses EPSG:9286, geographic plus vertical, as an IfcProjectedCRS example), otherwise from the entity type."""
    first, second = inst.FirstCoordinate, inst.SecondCoordinate
    if not (hasattr(first, "is_a") and hasattr(second, "is_a")):
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
        return
    kinds = {first.is_a(), second.is_a()}
    kind = crs_kind(inst.TargetCRS)
    lengths, angles = kinds <= LENGTH_MEASURES, kinds <= ANGLE_MEASURES
    if kind is None or not (lengths or angles):
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)  # mixed or other measure types are GRF008's concern
        return
    if (lengths and kind == "geographic") or (angles and kind == "projected"):
        zero = finite(first.wrappedValue) == 0.0 and finite(second.wrappedValue) == 0.0
        what = "lengths" if lengths else "plane angles"
        yield ValidationOutcome(
            inst=inst,
            observed=f"FirstCoordinate and SecondCoordinate are {what} while the target CRS {inst.TargetCRS.Name} is {kind}"
                     + ("; the coordinates are the placeholder 0/0" if zero else ""),
            severity=OutcomeSeverity.ERROR,
        )
    else:
        yield ValidationOutcome(inst=inst, severity=OutcomeSeverity.PASSED)
