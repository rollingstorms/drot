from __future__ import annotations

from groggy.builder.decorators import algorithm


@algorithm("drot_smooth")
def drot_smooth(
    sG,
    attr_x: str = "x",
    attr_y: str = "y",
    out_x: str = "x_smooth",
    out_y: str = "y_smooth",
    iterations: int = 3,
    damping: float = 0.2,
):
    """
    Smooth stroke positions using neighbor averaging over temporal edges.
    Writes smoothed attributes back onto nodes.
    NOTE: Using simple unrolled loop due to Groggy IR optimization bug.
    """
    x = sG.builder.attr.load(attr_x, default=0.0)
    y = sG.builder.attr.load(attr_y, default=0.0)
    x0 = x
    y0 = y

    # Use explicit unrolling with manual variable management
    # to work around neighbor_agg mean calculation bug in IR optimizer
    if iterations >= 1:
        x_mean = sG.builder.graph_ops.neighbor_agg(x, agg="sum")
        y_mean = sG.builder.graph_ops.neighbor_agg(y, agg="sum")
        x_count = sG.builder.graph_ops.neighbor_agg(x * 0 + 1, agg="sum")
        y_count = sG.builder.graph_ops.neighbor_agg(y * 0 + 1, agg="sum")
        # Avoid division by zero
        x_mean = x_mean / (x_count + (x_count == 0))
        y_mean = y_mean / (y_count + (y_count == 0))
        # If no neighbors, use original value
        x_mean = (x_count > 0) * x_mean + (x_count == 0) * x
        y_mean = (y_count > 0) * y_mean + (y_count == 0) * y
        x = (1 - damping) * x_mean + damping * x0
        y = (1 - damping) * y_mean + damping * y0
    
    # For multiple iterations, repeat the pattern
    for i in range(1, iterations):
        x_mean = sG.builder.graph_ops.neighbor_agg(x, agg="sum")
        y_mean = sG.builder.graph_ops.neighbor_agg(y, agg="sum")
        x_count = sG.builder.graph_ops.neighbor_agg(x * 0 + 1, agg="sum")
        y_count = sG.builder.graph_ops.neighbor_agg(y * 0 + 1, agg="sum")
        x_mean = x_mean / (x_count + (x_count == 0))
        y_mean = y_mean / (y_count + (y_count == 0))
        x_mean = (x_count > 0) * x_mean + (x_count == 0) * x0
        y_mean = (y_count > 0) * y_mean + (y_count == 0) * y0
        x = (1 - damping) * x_mean + damping * x0
        y = (1 - damping) * y_mean + damping * y0

    sG.builder.attr.save(out_x, x)
    sG.builder.attr.save(out_y, y)
