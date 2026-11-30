import pygame


def load_image(file_path):
    """Load an image from the specified file path."""
    try:
        image = pygame.image.load(file_path)
        return image
    except pygame.error as e:
        print(f"Unable to load image at {file_path}: {e}")
        return None


def calculate_distance(point1, point2):
    """Calculate the Euclidean distance between two points."""
    return ((point1[0] - point2[0]) ** 2 + (point1[1] - point2[1]) ** 2) ** 0.5


def clamp(value, min_value, max_value):
    """Clamp a value between a minimum and maximum."""
    return max(min_value, min(value, max_value))


def lighten(color, amount):
    """Aclara un color RGB mezclándolo con blanco (amount entre 0 y 1)."""
    return tuple(min(255, int(c + (255 - c) * amount)) for c in color[:3])


def darken(color, amount):
    """Oscurece un color RGB (amount entre 0 y 1)."""
    return tuple(max(0, int(c * (1 - amount))) for c in color[:3])


def blend(color_a, color_b, t):
    """Mezcla dos colores: t=0 devuelve color_a y t=1 devuelve color_b."""
    return tuple(int(a + (b - a) * t) for a, b in zip(color_a[:3], color_b[:3]))


def distance_to_segment(point, seg_start, seg_end):
    """Distancia mínima de un punto a un segmento (se usa para no construir sobre el camino)."""
    px, py = point
    ax, ay = seg_start
    bx, by = seg_end
    abx, aby = bx - ax, by - ay
    length_sq = abx ** 2 + aby ** 2
    if length_sq == 0:
        return calculate_distance(point, seg_start)
    # Proyectamos el punto sobre el segmento y nos quedamos dentro de sus extremos
    t = clamp(((px - ax) * abx + (py - ay) * aby) / length_sq, 0, 1)
    closest = (ax + t * abx, ay + t * aby)
    return calculate_distance(point, closest)


def distance_to_path(point, path):
    """Distancia mínima de un punto a cualquier tramo del camino."""
    return min(
        distance_to_segment(point, path[i], path[i + 1])
        for i in range(len(path) - 1)
    )
