import ezdxf
import math


def measure_layer(path, layer):
    """Return the total length of all LINE and LWPOLYLINE entities on a layer."""
    # Open the DXF file and get the modelspace (where the actual drawing lives)
    doc = ezdxf.readfile(path)
    msp = doc.modelspace()

    total = 0
    for entity in msp:
        # A LINE has two points: its length is the distance between them
        if entity.dxf.layer == layer and entity.dxftype() == "LINE":
            total += (entity.dxf.end - entity.dxf.start).magnitude
        # A LWPOLYLINE is a chain of points: add up each segment
        elif entity.dxf.layer == layer and entity.dxftype() == "LWPOLYLINE":
            points = list(entity.vertices())
            for i in range(len(points) - 1):
                total += math.dist(points[i], points[i + 1])
            # A closed polyline also has a segment from the last point back to the first
            if entity.closed:
                total += math.dist(points[-1], points[0])

    return total


def list_layers(path):
    # Open the DXF file and get the modelspace (where the drawing lives)
    doc = ezdxf.readfile(path)
    msp = doc.modelspace()

    # A set keeps each layer name only once, even if it appears many times
    layers = set()
    for entity in msp:
        layers.add(entity.dxf.layer)

    # Return the names as an alphabetically sorted list
    return sorted(layers)


def describe_layers(path):
    """Count entity types on each layer, e.g. {"DUVAR": {"LINE": 12}}."""
    doc = ezdxf.readfile(path)  # open the DXF file
    msp = doc.modelspace()  # the drawing area with all entities
    result = {}  # layer -> {entity type -> count}

    for e in msp:  # go through every entity
        layer = e.dxf.layer  # which layer it is on
        etype = e.dxftype()  # what it is: LINE, TEXT, ...
        if layer not in result:  # first time we see this layer
            result[layer] = {}
        result[layer][etype] = result[layer].get(etype, 0) + 1  # add 1 to the count

    return result


# Run these tests only when this file is run directly, not when imported
if __name__ == "__main__":
    print(measure_layer("sample_plan.dxf", "DUVAR"))
    print(measure_layer("sample_plan.dxf", "KAPI"))
    print(list_layers("sample_plan.dxf"))
    print(describe_layers("sample_plan.dxf"))
