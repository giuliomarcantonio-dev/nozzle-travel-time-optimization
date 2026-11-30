import numpy as np
import matplotlib.pyplot as plt

from field_generator import generate_valid_fields
from io_utils import load_system_by_name


def extract_vectors(fields):
    """
    Prende i field nel formato [V, T] e restituisce
    solo i vettori V.
    """
    vectors = [field[0] for field in fields]
    return np.array(vectors)


def plot_vectors_3d(vectors):
    """
    Scatter 3D dei vettori sulla sfera unitaria.
    """
    x = vectors[:, 0]
    y = vectors[:, 1]
    z = vectors[:, 2]

    fig = plt.figure()
    ax = fig.add_subplot(111, projection="3d")
    ax.scatter(x, y, z, s=10)

    ax.set_title("Distribuzione dei vettori V sulla sfera")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_zlabel("z")

    plt.show()


def plot_z_histogram(vectors):
    """
    Per una distribuzione uniforme sulla sfera,
    la coordinata z deve essere uniforme in [-1, 1].
    """
    z = vectors[:, 2]

    plt.figure()
    plt.hist(z, bins=20)
    plt.title("Istogramma della coordinata z")
    plt.xlabel("z")
    plt.ylabel("frequenza")
    plt.show()


if __name__ == "__main__":
    system_path = "data/systems/system.json"
    P = load_system_by_name(system_path, "PSF1")

    n = 500

    fields = generate_valid_fields(P, n, verbose=False)
    vectors = extract_vectors(fields)

    print("Numero di vettori generati:", len(vectors))

    plot_vectors_3d(vectors)
    plot_z_histogram(vectors)