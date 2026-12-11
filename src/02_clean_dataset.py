from pathlib import Path
from PIL import Image
import hashlib
import shutil
import csv


# ============================================================
# 1. Définition des chemins du projet
# ============================================================

PROJECT_DIR = Path("D:/brain-tumor-project")

SOURCE_DIR = PROJECT_DIR / "data"

CLEAN_DIR = SOURCE_DIR / "cleaned"

REPORT_DIR = PROJECT_DIR / "results" / "reports"


# ============================================================
# 2. Règles de nettoyage
# ============================================================

# Extensions d'images acceptées
ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp"
}

# Taille minimale acceptée pour une image
MIN_WIDTH = 32
MIN_HEIGHT = 32


# ============================================================
# 3. Variables pour stocker les résultats
# ============================================================

invalid_files = []

small_images = []

duplicates = []

valid_count = 0

# Dictionnaire qui mémorise les empreintes des fichiers déjà vus
seen_hashes = {}


# ============================================================
# 4. Parcours des dossiers Training et Testing
# ============================================================

for split in ["Training", "Testing"]:

    # Chemin vers le dossier original :
    # data/Training ou data/Testing
    split_dir = SOURCE_DIR / split

    # Chemin vers la copie propre :
    # data/cleaned/Training ou data/cleaned/Testing
    clean_split_dir = CLEAN_DIR / split

    # Vérifier que le dossier existe
    if not split_dir.exists():
        print(f"Dossier introuvable : {split_dir}")
        continue

    # Parcourir les dossiers de classes
    for class_dir in sorted(split_dir.iterdir()):

        # Ignorer les éléments qui ne sont pas des dossiers
        if not class_dir.is_dir():
            continue

        # Nom de la classe :
        # glioma, meningioma, notumor ou pituitary
        class_name = class_dir.name

        # Créer le dossier correspondant dans cleaned
        clean_class_dir = clean_split_dir / class_name
        clean_class_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        # Parcourir chaque fichier de la classe
        for image_path in sorted(class_dir.iterdir()):

            # Ignorer les éléments qui ne sont pas des fichiers
            if not image_path.is_file():
                continue

            # Vérifier l'extension du fichier
            if image_path.suffix.lower() not in ALLOWED_EXTENSIONS:

                invalid_files.append(
                    (
                        str(image_path),
                        "unsupported_extension"
                    )
                )

                continue

            try:
                # Première ouverture :
                # vérifier que le fichier est une vraie image
                with Image.open(image_path) as image:
                    image.verify()

                # Deuxième ouverture :
                # récupérer la largeur et la hauteur
                with Image.open(image_path) as image:
                    width, height = image.size

                # Vérifier si l'image est trop petite
                if width < MIN_WIDTH or height < MIN_HEIGHT:

                    small_images.append(
                        (
                            str(image_path),
                            width,
                            height
                        )
                    )

                    continue

                # Lire le contenu du fichier
                file_bytes = image_path.read_bytes()

                # Créer une empreinte numérique de l'image
                file_hash = hashlib.md5(file_bytes).hexdigest()

                # Vérifier si cette image existe déjà
                if file_hash in seen_hashes:

                    duplicates.append(
                        (
                            str(image_path),
                            seen_hashes[file_hash]
                        )
                    )

                    continue

                # Mémoriser le chemin de cette première image
                seen_hashes[file_hash] = str(image_path)

                # Chemin de destination dans le dossier cleaned
                destination = clean_class_dir / image_path.name

                # Copier l'image valide
                shutil.copy2(image_path, destination)

                # Augmenter le compteur
                valid_count += 1

            except Exception as error:

                # Enregistrer les images illisibles ou corrompues
                invalid_files.append(
                    (
                        str(image_path),
                        str(error)
                    )
                )


# ============================================================
# 5. Création du rapport CSV
# ============================================================

# Créer le dossier results/reports s'il n'existe pas
REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# Chemin du fichier rapport
report_path = REPORT_DIR / "cleaning_report.csv"


# Ouvrir le fichier CSV en écriture
with report_path.open(
    "w",
    newline="",
    encoding="utf-8"
) as file:

    # Créer l'écrivain CSV
    writer = csv.writer(file)

    # Écrire les noms des colonnes
    writer.writerow(
        [
            "category",
            "path",
            "details"
        ]
    )

    # Ajouter les fichiers invalides
    for path, details in invalid_files:

        writer.writerow(
            [
                "invalid",
                path,
                details
            ]
        )

    # Ajouter les images trop petites
    for path, width, height in small_images:

        writer.writerow(
            [
                "too_small",
                path,
                f"{width}x{height}"
            ]
        )

    # Ajouter les doublons
    for path, original_path in duplicates:

        writer.writerow(
            [
                "duplicate",
                path,
                f"same_as:{original_path}"
            ]
        )


# ============================================================
# 6. Affichage du résumé du nettoyage
# ============================================================

print("Nettoyage terminé")

print(f"Images valides copiées : {valid_count}")

print(f"Fichiers invalides : {len(invalid_files)}")

print(f"Images trop petites : {len(small_images)}")

print(f"Doublons détectés : {len(duplicates)}")

print(f"Rapport créé ici : {report_path}")