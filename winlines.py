from itertools import product

SIZE = 4

def generate_winning_lines(size: int = SIZE):
    """
    Genera todas las líneas ganadoras de longitud 'size' en un cubo size x size x size.
    Incluye rectas, diagonales de planos y diagonales del cubo (cruzadas).
    """
    dirs = []
    for dx, dy, dz in product([-1, 0, 1], repeat=3):
        if (dx, dy, dz) == (0, 0, 0):
            continue

        # Dirección canónica: el primer componente no-cero debe ser positivo
        cdx, cdy, cdz = dx, dy, dz
        for v in (cdx, cdy, cdz):
            if v != 0:
                if v < 0:
                    cdx, cdy, cdz = -cdx, -cdy, -cdz
                break

        if (cdx, cdy, cdz) not in dirs:
            dirs.append((cdx, cdy, cdz))

    lines = set()
    for x in range(size):
        for y in range(size):
            for z in range(size):
                for dx, dy, dz in dirs:
                    coords = []
                    cx, cy, cz = x, y, z
                    for _ in range(size):
                        if 0 <= cx < size and 0 <= cy < size and 0 <= cz < size:
                            coords.append((cx, cy, cz))
                        cx += dx
                        cy += dy
                        cz += dz

                    if len(coords) == size:
                        lines.add(tuple(sorted(coords)))

    return [list(line) for line in lines]
