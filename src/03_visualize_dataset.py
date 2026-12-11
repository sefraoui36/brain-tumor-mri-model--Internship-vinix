from pathlib import Path
from collections import Counter

import matplotlib.pyplot as plt
import seaborn as sns
from PIL import Image


# ============================================================
# 1. Définition des chemins et des paramètres
# ============================================================

PROJECT_DIR = Path("D:/brain-tumor-project")

# Nous utilisons la copie nettoyée du dataset
DATA_DIR = PROJECT_DIR / "data" / "cleaned"

# Dossier où seront enregistrées les figures
FIGURES_DIR = PROJECT_DIR / "results" / "figures"


# Les quatre classes du dataset
CLASSES = [
    "glioma",
    "meningioma",
    "notumor",
    "pituitary",
]


# Les deux ensembles de données
SPLITS = [
    "Training",
    "Testing",
]


# Nombre d'images à afficher pour chaque classe
SAMPLES_PER_CLASS = 4


# Créer le dossier des figures s'il n'existe pas
FIGURES_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# 2. Compter les images par classe et par ensemble
# ============================================================

# Créer un compteur pour Training et un compteur pour Testing
class_counts = {
    split: Counter()
    for split in SPLITS
}


# Liste qui contiendra tous les chemins des images
all_image_paths = []


# Parcourir Training et Testing
for split in SPLITS:

    # Exemple :
    # data/cleaned/Training
    # data/cleaned/Testing
    split_dir = DATA_DIR / split

    # Vérifier que le dossier existe
    if not split_dir.exists():
        print(f"Dossier introuvable : {split_dir}")
        continue

    # Parcourir les quatre classes
    for class_name in CLASSES:

        # Exemple :
        # data/cleaned/Training/glioma
        class_dir = split_dir / class_name

        # Vérifier que le dossier de classe existe
        if not class_dir.exists():
            print(f"Classe introuvable : {class_dir}")
            continue

        # Récupérer uniquement les fichiers
        image_paths = sorted(
            path
            for path in class_dir.iterdir()
            if path.is_file()
        )

        # Compter les images de cette classe
        class_counts[split][class_name] = len(image_paths)

        # Ajouter les chemins à la liste générale
        all_image_paths.extend(image_paths)


# ============================================================
# 3. Créer le graphique de distribution des classes
# ============================================================

# Appliquer un style graphique
sns.set_theme(style="whitegrid")


# Créer une figure et un axe
fig, ax = plt.subplots(
    figsize=(10, 6)
)


# Positions horizontales des classes
x_positions = range(len(CLASSES))


# Récupérer les nombres d'images de Training
training_values = [
    class_counts["Training"].get(class_name, 0)
    for class_name in CLASSES
]


# Récupérer les nombres d'images de Testing
testing_values = [
    class_counts["Testing"].get(class_name, 0)
    for class_name in CLASSES
]


# Largeur des barres
bar_width = 0.38


# Position des barres Training
training_positions = [
    position - bar_width / 2
    for position in x_positions
]


# Position des barres Testing
testing_positions = [
    position + bar_width / 2
    for position in x_positions
]


# Créer les barres de Training
training_bars = ax.bar(
    training_positions,
    training_values,
    width=bar_width,
    label="Training"
)


# Créer les barres de Testing
testing_bars = ax.bar(
    testing_positions,
    testing_values,
    width=bar_width,
    label="Testing"
)


# Ajouter le titre et les noms des axes
ax.set_title(
    "Distribution des images par classe"
)

ax.set_xlabel(
    "Classe"
)

ax.set_ylabel(
    "Nombre d'images"
)


# Ajouter les noms des classes sur l'axe horizontal
ax.set_xticks(
    list(x_positions)
)

ax.set_xticklabels(
    CLASSES
)


# Afficher la légende
ax.legend()


# Afficher le nombre au-dessus de chaque barre
for bars in [training_bars, testing_bars]:

    for bar in bars:

        height = bar.get_height()

        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + 5,
            str(int(height)),
            ha="center",
            va="bottom",
            fontsize=9
        )


# Ajuster automatiquement les éléments
fig.tight_layout()


# Enregistrer le graphique
fig.savefig(
    FIGURES_DIR / "class_distribution.png",
    dpi=150
)


# Fermer la figure pour libérer la mémoire
plt.close(fig)


# ============================================================
# 4. Afficher des exemples d'images
# ============================================================

# Créer une grille :
# 4 lignes pour les 4 classes
# 4 colonnes pour les 4 exemples
fig, axes = plt.subplots(
    len(CLASSES),
    SAMPLES_PER_CLASS,
    figsize=(12, 12)
)


# Parcourir les classes
for row, class_name in enumerate(CLASSES):

    # Chemin vers la classe dans Training
    class_dir = DATA_DIR / "Training" / class_name

    # Liste vide par défaut
    image_paths = []

    # Vérifier que le dossier existe
    if class_dir.exists():

        # Récupérer les premières images
        image_paths = sorted(
            path
            for path in class_dir.iterdir()
            if path.is_file()
        )[:SAMPLES_PER_CLASS]


    # Parcourir les colonnes de la grille
    for column in range(SAMPLES_PER_CLASS):

        # Récupérer la cellule actuelle
        axis = axes[row, column]

        # Cacher les axes
        axis.axis("off")


        # S'il n'y a pas assez d'images
        if column >= len(image_paths):

            axis.set_title(
                "Aucune image"
            )

            continue


        # Chemin de l'image actuelle
        image_path = image_paths[column]


        try:

            # Ouvrir l'image
            with Image.open(image_path) as image:

                # Afficher l'image
                axis.imshow(image)


            # Ajouter le nom de la classe
            axis.set_title(
                class_name
            )


        except Exception as error:

            # Afficher une erreur dans la cellule
            axis.set_title(
                "Erreur"
            )

            print(
                f"Impossible d'afficher {image_path} : {error}"
            )


# Ajouter le titre général
fig.suptitle(
    "Exemples d'images par classe",
    fontsize=16
)


# Ajuster la disposition
fig.tight_layout()


# Enregistrer la grille d'images
fig.savefig(
    FIGURES_DIR / "sample_images.png",
    dpi=150
)


# Fermer la figure
plt.close(fig)


# ============================================================
# 5. Analyser les dimensions et les modes de couleur
# ============================================================

# Compteur des dimensions
dimension_counts = Counter()


# Compteur des modes de couleur
mode_counts = Counter()


# Parcourir toutes les images
for image_path in all_image_paths:

    try:

        # Ouvrir l'image
        with Image.open(image_path) as image:

            # Compter les dimensions
            # Exemple : (512, 512)
            dimension_counts[image.size] += 1

            # Compter le mode de couleur
            # Exemple : RGB ou L
            mode_counts[image.mode] += 1


    except Exception as error:

        print(
            f"Impossible de lire {image_path} : {error}"
        )


# Récupérer les dix dimensions les plus fréquentes
most_common_dimensions = (
    dimension_counts.most_common(10)
)


# Transformer les dimensions en texte
# Exemple : (512, 512) devient "512x512"
dimension_labels = [
    f"{width}x{height}"
    for (width, height), count
    in most_common_dimensions
]


# Récupérer les nombres d'images
dimension_values = [
    count
    for dimension, count
    in most_common_dimensions
]


# ============================================================
# 6. Créer le graphique des dimensions
# ============================================================

fig, ax = plt.subplots(
    figsize=(11, 6)
)


# Créer les barres
ax.bar(
    dimension_labels,
    dimension_values
)


# Ajouter le titre et les axes
ax.set_title(
    "Dix dimensions d'images les plus fréquentes"
)

ax.set_xlabel(
    "Dimensions : largeur x hauteur"
)

ax.set_ylabel(
    "Nombre d'images"
)


# Incliner les labels pour les rendre lisibles
ax.tick_params(
    axis="x",
    rotation=45
)


# Ajuster la figure
fig.tight_layout()


# Enregistrer le graphique
fig.savefig(
    FIGURES_DIR / "image_dimensions.png",
    dpi=150
)


# Fermer la figure
plt.close(fig)


# ============================================================
# 7. Créer le graphique des modes de couleur
# ============================================================

# Récupérer les noms des modes
mode_labels = list(
    mode_counts.keys()
)


# Récupérer les nombres d'images
mode_values = list(
    mode_counts.values()
)


# Créer la figure
fig, ax = plt.subplots(
    figsize=(8, 5)
)


# Créer les barres
ax.bar(
    mode_labels,
    mode_values
)


# Ajouter le titre et les axes
ax.set_title(
    "Modes de couleur des images"
)

ax.set_xlabel(
    "Mode Pillow"
)

ax.set_ylabel(
    "Nombre d'images"
)


# Ajuster la figure
fig.tight_layout()


# Enregistrer le graphique
fig.savefig(
    FIGURES_DIR / "image_modes.png",
    dpi=150
)


# Fermer la figure
plt.close(fig)


# ============================================================
# 8. Afficher le résumé dans PowerShell
# ============================================================

print("Visualisation terminée")

print(
    "\nNombre d'images par ensemble et par classe :"
)


# Afficher les nombres de chaque ensemble
for split in SPLITS:

    print(f"\n{split} :")

    for class_name in CLASSES:

        count = class_counts[split].get(
            class_name,
            0
        )

        print(
            f"  {class_name}: {count}"
        )


print(
    f"\nNombre total d'images analysées : "
    f"{len(all_image_paths)}"
)


print(
    f"Nombre de dimensions différentes : "
    f"{len(dimension_counts)}"
)


print(
    f"Modes de couleur : "
    f"{dict(mode_counts)}"
)


print(
    f"Figures enregistrées dans : "
    f"{FIGURES_DIR}"
)