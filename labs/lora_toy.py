"""LoRA de juguete: W' = W + (alpha/r) * B @ A

Sirve para recordar la idea: no reentrenas toda la matriz, aprendes un
parche de bajo rango. En un banco esto aplica si un modelo base ya habla
español financiero y solo necesitas el estilo de dictámenes internos.
"""

from math import sqrt


def matmul(a, b):
    rows, cols, inner = len(a), len(b[0]), len(b)
    out = [[0.0] * cols for _ in range(rows)]
    for i in range(rows):
        for j in range(cols):
            out[i][j] = sum(a[i][k] * b[k][j] for k in range(inner))
    return out


def lora_update(weight, a, b, alpha=8, rank=2):
    delta = matmul(b, a)
    scale = alpha / rank
    return [
        [weight[i][j] + scale * delta[i][j] for j in range(len(weight[0]))]
        for i in range(len(weight))
    ]


if __name__ == "__main__":
    weight = [[0.2, -0.1, 0.0], [0.05, 0.3, -0.2], [0.1, 0.0, 0.4]]
    a = [[0.1, 0.0, -0.1], [0.0, 0.2, 0.1]]  # r x in
    b = [[0.05, 0.0], [0.0, 0.04], [-0.02, 0.03]]  # out x r
    updated = lora_update(weight, a, b)
    frobenius = sqrt(sum((updated[i][j] - weight[i][j]) ** 2 for i in range(3) for j in range(3)))
    print("delta_frobenius", round(frobenius, 4))
    print(updated)
