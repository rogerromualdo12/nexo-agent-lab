"""Cuantización int8 simétrica de un vector de embedding.

Idea: guardas escala + enteros. Baja memoria y acelera inferencia, con
un error de reconstrucción que hay que medir antes de pasar a producción.
"""


def quantize_int8(values: list[float]) -> tuple[list[int], float]:
    max_abs = max(abs(v) for v in values) or 1.0
    scale = max_abs / 127
    quantized = [max(-127, min(127, round(v / scale))) for v in values]
    return quantized, scale


def dequantize(values: list[int], scale: float) -> list[float]:
    return [v * scale for v in values]


if __name__ == "__main__":
    vector = [0.12, -0.4, 0.0, 0.33, -0.08]
    q, scale = quantize_int8(vector)
    restored = dequantize(q, scale)
    mae = sum(abs(a - b) for a, b in zip(vector, restored)) / len(vector)
    print({"q": q, "scale": round(scale, 6), "mae": round(mae, 6)})
