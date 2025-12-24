from __future__ import annotations


def smooth_points(
    points: list[tuple[float, float]], window: int = 3
) -> list[tuple[float, float]]:
    if window <= 1 or len(points) < 3:
        return points
    radius = window // 2
    smoothed: list[tuple[float, float]] = []
    for i in range(len(points)):
        x_sum = 0.0
        y_sum = 0.0
        count = 0
        for j in range(i - radius, i + radius + 1):
            if 0 <= j < len(points):
                x_sum += points[j][0]
                y_sum += points[j][1]
                count += 1
        smoothed.append((x_sum / count, y_sum / count))
    return smoothed
