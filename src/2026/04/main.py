from __future__ import annotations

from utils.io import read_input_lines

YEAR = 2026
DAY = 4

COLOURS = frozenset("roygbv")
UNKNOWN = "?"


def parse_input(lines: list[str]) -> list[str]:
    """Return the barcodes, one per non-blank line."""

    barcodes = [line.strip() for line in lines if line.strip()]
    if not barcodes:
        raise ValueError("Expected barcodes, got an empty input")
    for number, barcode in enumerate(barcodes, start=1):
        unknown = sorted(set(barcode) - COLOURS - {UNKNOWN})
        if unknown:
            raise ValueError(
                f"Barcode {number} has unknown colours {unknown}; expected roygbv or '?'"
            )
    return barcodes


def _fits_period(barcode: str, period: int) -> bool:
    # Positions that are equal modulo the period are printed by the same instruction.
    for start in range(period):
        known = set(barcode[start::period]) - {UNKNOWN}
        if len(known) > 1:
            return False
    return True


def _fewest_instructions(barcode: str) -> int:
    # A period equal to the length always fits, so the search ends there at the latest.
    return next(p for p in range(1, len(barcode) + 1) if _fits_period(barcode, p))


def part1(barcodes: list[str]) -> int:
    """Sum the fewest instructions that reprint each barcode."""

    return sum(_fewest_instructions(barcode) for barcode in barcodes)


def part2(barcodes: list[str]) -> int:
    """Count the fewest instructions that reprint the lines joined as one barcode."""

    return _fewest_instructions("".join(barcodes))


def run(variant: str | None = None) -> None:
    """Read the input and print both answers."""

    lines = read_input_lines(YEAR, DAY, variant)
    barcodes = parse_input(lines)
    print(f"Part 1: {part1(barcodes)}")
    print(f"Part 2: {part2(barcodes)}")


if __name__ == "__main__":
    run()
