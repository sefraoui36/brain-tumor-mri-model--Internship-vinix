from pathlib import Path
from PIL import Image
from collections import Counter

# Chemin vers le dossier Training
DATA_DIR = Path("D:/brain-tumor-project/data/Training")

# Compteurs
class_counts = Counter()
invalid_images = []
image_sizes = Counter()

# Parcourir les dossiers de classes
for class_dir in sorted(DATA_DIR.iterdir()):

    # Ignorer les éléments qui ne sont pas des dossiers
    if not class_dir.is_dir():
        continue

    # Le nom du dossier devient le nom de la classe
    class_name = class_dir.name

    # Parcourir les fichiers contenus dans la classe
    for image_path in sorted(class_dir.iterdir()):

        # Ignorer les éléments qui ne sont pas des fichiers
        if not image_path.is_file():
            continue

        try:
            # Vérifier que le fichier est une image lisible
            with Image.open(image_path) as image:
                image.verify()

            # Rouvrir l'image pour lire ses dimensions
            with Image.open(image_path) as image:
                class_counts[class_name] += 1
                image_sizes[image.size] += 1

        except Exception:
            # Enregistrer le chemin si l'image est invalide
            invalid_images.append(str(image_path))

# Afficher le nombre d'images par classe
print("Nombre d'images par classe :")

for class_name, count in sorted(class_counts.items()):
    print(f"{class_name}: {count}")

# Afficher les résultats généraux
print(f"\nNombre total d'images : {sum(class_counts.values())}")
print(f"Nombre d'images invalides : {len(invalid_images)}")
print(f"Nombre de dimensions différentes : {len(image_sizes)}")

# Afficher les dimensions les plus fréquentes
print("\nDimensions les plus fréquentes :")

for size, count in image_sizes.most_common(10):
    print(f"{size}: {count} images")

# Afficher les images invalides s'il y en a
if invalid_images:
    print("\nImages invalides :")

    for image_path in invalid_images:
        print(image_path)