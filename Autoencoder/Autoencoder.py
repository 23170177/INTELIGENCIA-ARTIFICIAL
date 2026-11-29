from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from tensorflow import keras
from tensorflow.keras import layers


ARCHIVO_DATOS = Path(__file__).resolve().parent / "datos" / "manos_64.npz"
GESTOS = ("Piedra", "Papel", "Tijera")


def cargar_imagenes():
    # Cada píxel tiene tres componentes (rojo, verde, azul), escaladas entre 0 y 1.
    with np.load(ARCHIVO_DATOS) as datos:
        entrenamiento = datos["entrenamiento"].astype("float32") / 255
        prueba = datos["prueba"].astype("float32") / 255
        gestos_prueba = datos["gestos_prueba"]
    return entrenamiento, prueba, gestos_prueba


def construir_autoencoder():
    keras.utils.set_random_seed(42)
    imagen = keras.Input(shape=(64, 64, 3))
    x = imagen
    for filtros in (12, 24, 32):
        x = layers.Conv2D(filtros, 3, strides=2, padding="same", activation="relu")(x)
    resumen = layers.Dense(64, name="resumen")(layers.Flatten()(x))
    encoder = keras.Model(imagen, resumen, name="encoder")

    codigo = keras.Input(shape=(64,))
    x = layers.Dense(8 * 8 * 32, activation="relu")(codigo)
    x = layers.Reshape((8, 8, 32))(x)
    for filtros in (24, 12, 8):
        x = layers.UpSampling2D()(x)
        x = layers.Conv2D(filtros, 3, padding="same", activation="relu")(x)
    salida = layers.Conv2D(3, 3, padding="same", activation="sigmoid")(x)
    decoder = keras.Model(codigo, salida, name="decoder")

    modelo = keras.Model(imagen, decoder(encoder(imagen)), name="autoencoder")
    modelo.compile(optimizer="adam", loss="mse")
    return modelo, encoder


def entrenar(modelo, imagenes, epocas=5):
    # La respuesta esperada es la misma imagen que entra a la red.
    return modelo.fit(imagenes, imagenes, epochs=epocas, batch_size=32, verbose=2)


def evaluar_y_mostrar(modelo, encoder, prueba, gestos):
    error = modelo.evaluate(prueba, prueba, verbose=0)
    print(f"Error cuadrático medio en las {len(prueba)} imágenes de prueba: {error:.5f}")

    # Las etiquetas sirven para mostrar un ejemplo de cada gesto.
    ejemplos = [np.flatnonzero(gestos == i)[0] for i in range(len(GESTOS))]
    originales = prueba[ejemplos]
    resumenes = encoder.predict(originales, verbose=0)
    copias = modelo.predict(originales, verbose=0)

    figura, ejes = plt.subplots(3, 3, figsize=(9, 7), layout="constrained")
    figura.suptitle("Piedra, papel o tijera: reconstrucción de imágenes")
    for columna, gesto in enumerate(GESTOS):
        superior, centro, inferior = ejes[:, columna]
        superior.imshow(originales[columna])
        superior.set_title(f"Original: {gesto}")
        superior.axis("off")
        centro.bar(range(64), resumenes[columna], color="teal")
        centro.set_title("Resumen de 64 valores")
        inferior.imshow(copias[columna])
        inferior.set_title("Reconstrucción")
        inferior.axis("off")
    plt.show()


def main():
    entrenamiento, prueba, gestos = cargar_imagenes()
    print(f"Entrenamiento: {len(entrenamiento)} imágenes | Prueba: {len(prueba)}")
    modelo, encoder = construir_autoencoder()
    entrenar(modelo, entrenamiento)
    evaluar_y_mostrar(modelo, encoder, prueba, gestos)


if __name__ == "__main__":
    main()
