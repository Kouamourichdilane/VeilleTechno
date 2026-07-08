"""
==========================================================
Projet : VeilleTechno
Script : download_rss.py

Description :
Télécharge les flux RSS définis dans config/sources.txt
et les enregistre dans data/rss/.

Auteur : Dilane Kouamo
==========================================================
"""

from pathlib import Path
import logging
import time

import requests
import yaml
from tqdm import tqdm


# ==========================================================
# Constantes
# ==========================================================

# Racine du projet (VeilleTechno/)
BASE_DIR = Path(__file__).resolve().parent.parent

# Dossiers
CONFIG_DIR = BASE_DIR / "config"
DATA_DIR = BASE_DIR / "data" / "rss"
LOG_DIR = BASE_DIR / "logs"

# Fichiers
SETTINGS_FILE = CONFIG_DIR / "settings.yaml"
SOURCES_FILE = CONFIG_DIR / "sources.txt"
LOG_FILE = LOG_DIR / "download.log"

# Configuration du système de logs
# ==========================================================

def setup_logging():
    """
    Configure le système de journalisation.
    """

    LOG_DIR.mkdir(exist_ok=True)

    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8"
    )

    logging.info("========== Démarrage VeilleTechno ==========")

# Fonction de lecture du fichier settings.yaml

# ==========================================================
# Chargement de la configuration YAML
# ==========================================================

def load_settings():
    """
    Charge les paramètres depuis le fichier settings.yaml.

    Retour:
        dict : paramètres de configuration
    """

    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            settings = yaml.safe_load(file)

        logging.info("Configuration chargée avec succès")

        return settings

    except FileNotFoundError:
        logging.error(
            f"Fichier de configuration introuvable : {SETTINGS_FILE}"
        )
        raise

    except yaml.YAMLError as error:
        logging.error(
            f"Erreur de lecture YAML : {error}"
        )
        raise
# ==========================================================
# Lecture des sources RSS
# ==========================================================

def read_sources():
    """
    Lit le fichier sources.txt et retourne
    la liste des flux RSS.

    Format attendu :
    Nom|URL

    Retour:
        list : liste des sources RSS
    """

    sources = []

    try:
        with open(SOURCES_FILE, "r", encoding="utf-8") as file:

            for line in file:

                # Supprimer espaces et retours ligne
                line = line.strip()

                # Ignorer lignes vides
                if not line:
                    continue

                # Séparer nom et URL
                try:
                    name, url = line.split("|")

                    sources.append(
                        {
                            "name": name.strip(),
                            "url": url.strip()
                        }
                    )

                except ValueError:
                    logging.warning(
                        f"Ligne invalide ignorée : {line}"
                    )

        logging.info(
            f"{len(sources)} sources RSS chargées"
        )

        return sources


    except FileNotFoundError:

        logging.error(
            f"Fichier sources introuvable : {SOURCES_FILE}"
        )

        raise

# ==========================================================
# Téléchargement d'un flux RSS
# ==========================================================

def download_feed(source, settings):
    """
    Télécharge un flux RSS.

    Paramètres:
        source (dict) : nom et URL du flux
        settings (dict) : configuration

    Retour:
        str : contenu XML du flux
    """

    name = source["name"]
    url = source["url"]

    headers = {
        "User-Agent": settings["user_agent"]
    }

    retries = settings["retry_attempts"]
    timeout = settings["rss_timeout"]
    verify_ssl = settings.get("verify_ssl", True)


    for attempt in range(1, retries + 1):

        try:

            logging.info(
                f"Téléchargement de {name} - Tentative {attempt}"
            )

            response = requests.get(
                url,
                headers=headers,
                timeout=timeout,
                verify=verify_ssl
            )


            response.raise_for_status()


            logging.info(
                f"{name} téléchargé avec succès"
            )


            return response.text


        except requests.exceptions.RequestException as error:


            logging.warning(
                f"Erreur téléchargement {name} : {error}"
            )


            if attempt < retries:

                time.sleep(
                    settings["delay_between_requests"]
                )


            else:

                logging.error(
                    f"Échec définitif pour {name}"
                )


    return None

 # ==========================================================
# Sauvegarde d'un flux RSS
# ==========================================================

def save_feed(source, content, settings):
    """
    Sauvegarde le contenu RSS dans un fichier XML.

    Paramètres:
        source (dict) : informations du flux
        content (str) : contenu XML
        settings (dict) : configuration
    """

    name = source["name"]

    filename = f"{name}.xml"

    file_path = DATA_DIR / filename


    # Vérifier si le fichier existe déjà

    if file_path.exists() and not settings["overwrite_existing"]:

        logging.info(
            f"Fichier existant ignoré : {filename}"
        )

        return False


    try:

        DATA_DIR.mkdir(
            exist_ok=True
        )


        with open(
            file_path,
            "w",
            encoding="utf-8"
        ) as file:

            file.write(content)


        logging.info(
            f"Flux sauvegardé : {filename}"
        )


        return True


    except Exception as error:

        logging.error(
            f"Erreur sauvegarde {filename} : {error}"
        )

        return False   

# Bloc de test (main)

if __name__ == "__main__":

    setup_logging()

    settings = load_settings()

    sources = read_sources()


    print("\nTéléchargement des flux RSS\n")


    success = 0
    errors = 0


    for source in sources:


        xml = download_feed(
            source,
            settings
        )


        if xml:

            saved = save_feed(
                source,
                xml,
                settings
            )


            if saved:

                print(
                    f"✔ {source['name']}.xml"
                )

                success += 1


        else:

            print(
                f"❌ {source['name']}"
            )

            errors += 1



        time.sleep(
            settings["delay_between_requests"]
        )



    print("\n==============================")
    print("Téléchargement terminé")
    print("==============================")

    print(f"Succès : {success}")
    print(f"Erreurs : {errors}")

    # ==========================================================
