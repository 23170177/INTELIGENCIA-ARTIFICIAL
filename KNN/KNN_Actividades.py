from pathlib import Path

import numpy as np
from sklearn.metrics import accuracy_score, classification_report
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


ARCHIVO_DATOS = Path(__file__).parent / "datos" / "actividad_fisica.npz"
ACTIVIDADES = {
    1: "Caminar",
    2: "Subir escaleras",
    3: "Bajar escaleras",
    4: "Estar sentado",
    5: "Estar de pie",
    6: "Estar acostado",
}


def cargar_datos():
    # Cada fila contiene las 561 mediciones derivadas de un intervalo de movimiento.
    with np.load(ARCHIVO_DATOS) as datos:
        return datos["X_train"], datos["X_test"], datos["y_train"], datos["y_test"]


def entrenar_knn(x_train, y_train):
    # El escalador aprende la media y la desviación usando solo el entrenamiento.
    modelo = make_pipeline(
        StandardScaler(),
        KNeighborsClassifier(n_neighbors=5, metric="euclidean"),
    )
    modelo.fit(x_train, y_train)
    return modelo


def mostrar_resultados(y_test, predicciones):
    aciertos = np.count_nonzero(predicciones == y_test)
    print(f"Aciertos: {aciertos} de {len(y_test)}")
    print(f"Exactitud: {accuracy_score(y_test, predicciones):.2%}")
    reporte = classification_report(y_test, predicciones, labels=list(ACTIVIDADES),
                                    target_names=list(ACTIVIDADES.values()), output_dict=True)
    print(f"{'Actividad':<20} {'Precisión':>10} {'Sensibilidad':>13} {'F1':>8} {'Casos':>7}")
    filas = [(nombre, nombre) for nombre in ACTIVIDADES.values()]
    filas.extend([("Promedio simple", "macro avg"), ("Promedio ponderado", "weighted avg")])
    for titulo, clave in filas:
        fila = reporte[clave]
        print(f"{titulo:<20} {fila['precision']:>10.3f} {fila['recall']:>13.3f} "
              f"{fila['f1-score']:>8.3f} {int(fila['support']):>7}")


def main():
    x_train, x_test, y_train, y_test = cargar_datos()
    print(f"Registros: {len(y_train) + len(y_test)} | Características: {x_train.shape[1]}")
    print(f"Entrenamiento: {len(y_train)} | Prueba: {len(y_test)}")
    modelo = entrenar_knn(x_train, y_train)
    mostrar_resultados(y_test, modelo.predict(x_test))


if __name__ == "__main__":
    main()
