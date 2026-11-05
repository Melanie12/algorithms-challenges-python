#!/usr/bin/env python3
"""
Script pour mettre à jour automatiquement le README.md du repo de challenges.
Utilisation: python3 add_challenge.py <chemin_du_fichier> [--langue]

Exemple:
    python3 add_challenge.py freecodecamp-challenges/2026-11-05-matrix-builder.py
"""

import argparse
import re
import os
import sys
from datetime import datetime
from pathlib import Path


def parse_file_path(file_path: str) -> dict:
    """
    Analyse le chemin du fichier pour extraire les infos du challenge.
    Retourne: {challenge_type, date, name, language}
    """
    path = Path(file_path)
    
    # Déduire le type de challenge du répertoire parent
    parent_dir = path.parent.name.lower() if path.parent.name else ""
    
    if "freecodecamp" in parent_dir or "fcc" in parent_dir:
        challenge_type = "freecodecamp"
        table_key = "FreeCodeCamp - Daily"
    elif "cassidoo" in parent_dir or "weekly" in parent_dir:
        challenge_type = "cassidoo"
        table_key = "Cassidoo - Weekly"
    elif "advent-of-code" in parent_dir or "aoa" in parent_dir or "aoc" in parent_dir:
        challenge_type = "advent_of_code"
        table_key = "Advent of Code - December"
    else:
        # Fallback: essayer de deviner depuis le chemin complet
        full_path = str(path).lower()
        if "freecodecamp" in full_path:
            challenge_type = "freecodecamp"
            table_key = "FreeCodeCamp - Daily"
        elif "cassidoo" in full_path:
            challenge_type = "cassidoo"
            table_key = "Cassidoo - Weekly"
        elif "advent-of-code" in full_path or "aoc" in full_path:
            challenge_type = "advent_of_code"
            table_key = "Advent of Code - December"
        else:
            print(f"❌ Impossible de déterminer le type de challenge pour: {path}")
            print("👉 Assurez-vous que le fichier est dans un dossier nommé:")
            print("   - freecodecamp-challenges/")
            print("   - cassidoo-challenges/")
            print("   - advent-of-code/")
            sys.exit(1)
    
    # Extraire la date et le nom depuis le nom de fichier
    filename = path.stem  # nom sans extension
    
    # Pattern pour YYYY-MM-DD-nom-du-challenge
    date_pattern = r'^(\d{4}-\d{2}-\d{2})-(.+)$'
    match = re.match(date_pattern, filename)
    
    if match:
        date = match.group(1)
        name = match.group(2).replace("-", " ").title()
    else:
        # Pas de date détectée → utiliser aujourd'hui
        date = datetime.now().strftime("%Y-%m-%d")
        name = filename.replace("-", " ").title()
    
    # Langue
    extension = path.suffix.lower()
    if extension == ".py":
        language = "Python"
    elif extension == ".js":
        language = "JavaScript"
    elif extension == ".ts":
        language = "TypeScript"
    elif extension == ".rb":
        language = "Ruby"
    elif extension == ".java":
        language = "Java"
    elif extension == ".go":
        language = "Go"
    else:
        language = extension.lstrip(".").upper() if extension else "Unknown"
    
    # Pour Cassidoo, extraire le numéro de semaine si présent
    week_match = re.search(r'week[-_]?(?:w)?(\d{2})', filename.lower())
    week = f"2024-W{week_match.group(1)}" if week_match else None
    if week:
        name = filename.replace(f"week-{week_match.group(1)}-", "").replace("-", " ").title()
    
    # Pour AoC, extraire le jour
    day_match = re.search(r'day[-_]?(?:d)?(\d{1,2})', filename.lower())
    day = int(day_match.group(1)) if day_match else None
    if day:
        name = filename.replace(f"day-{day:02d}", "").replace("-part", "").replace("-", " ").title()
        # Nettoyer le nom
        name = name.strip() or f"Day {day}"
    
    return {
        "challenge_type": challenge_type,
        "table_key": table_key,
        "date": date,
        "name": name,
        "language": language,
        "week": week,
        "day": day,
        "file_path": file_path
    }


def find_readme(root_dir: str) -> Path:
    """Trouve le README.md dans le dossier racine."""
    readme = Path(root_dir).resolve() / "README.md"
    if not readme.exists():
        print(f"❌ Fichier README.md non trouvé dans {root_dir}")
        sys.exit(1)
    return readme


def extract_link_from_file(relative_path: str, fallback_name: str = "") -> str:
    """Extrait un titre ou premier commentaire du fichier pour créer un lien markdown."""
    try:
        with open(relative_path, 'r', encoding='utf-8') as f:
            content = f.read()[:500]  # Premier bloc
        
        # Cherche un commentaire-titre dans les 3 premières lignes
        lines = content.split('\n')[:3]
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('#') and not stripped.startswith('###'):
                title = stripped.lstrip('#').strip()
                if title:
                    return f"[{title}]({relative_path})"
                break
    except Exception:
        pass
    
    # Fallback : utiliser le nom du challenge déduit depuis parse_file_path
    if fallback_name:
        return f"[{fallback_name}]({relative_path})"
    
    return f"See solution ({relative_path})"


def get_table_row(info: dict, relative_path: str) -> str:
    """Génère la ligne Markdown pour le tableau approprié."""
    
    # Lien calculé une seule fois, avec le chemin relatif (valide sur GitHub)
    link = extract_link_from_file(relative_path, info["name"])
    
    if info["challenge_type"] == "freecodecamp":
        # Format: | Date | Challenge Name | Language |
        return f"| {info['date']} | {link} | {info['language']} |\n"
    
    elif info["challenge_type"] == "cassidoo":
        # Format: | Week | Challenge Name | Language |
        week = info.get("week")
        if not week:
            # Calculer la semaine ISO si pas donnée
            week_num = datetime.now().isocalendar()[1]
            year = datetime.now().year
            week = f"{year}-W{week_num:02d}"
        
        return f"| {week} | {link} | {info['language']} |\n"
    
    elif info["challenge_type"] == "advent_of_code":
        # Format: | Day | ⭐ | ⭐⭐ | Language |
        day = info.get("day")
        if day:
            return f"| {day:02d} | | | {info['language']} |\n"
        else:
            # Cas général si pas de jour spécifique
            return f"| {info['name']} | | | {info['language']} |\n"
    
    return ""


def update_readme(readme_path: Path, info: dict, relative_path: str) -> bool:
    """
    Ajoute une ligne dans le tableau correspondant du README.
    Retourne True si succès.
    """
    
    try:
        with open(readme_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Trouver le tableau approprié
        table_start_marker = info["table_key"]
        
        # Chercher le début du tableau
        lines = content.split('\n')
        table_line_idx = None
        for i, line in enumerate(lines):
            if table_start_marker in line:
                # Chercher la prochaine ligne de tableau (contenant |---|)
                for j in range(i+1, min(i+5, len(lines))):
                    if '|---' in lines[j]:
                        table_line_idx = j
                        break
                break
        
        if table_line_idx is None:
            print(f"⚠️ Tableau '{info['table_key']}' non trouvé dans README.md")
            print("👉 Le script ne peut pas ajouter la ligne automatiquement.")
            print("\nManuellement, ajoute ceci dans le tableau correspondant:")
            print(get_table_row(info, relative_path))
            return False
        
        # Insérer après la ligne d'en-tête du tableau
        new_row = get_table_row(info, relative_path)
        lines.insert(table_line_idx + 1, new_row.rstrip('\n'))
        
        # Mettre à jour la dernière modif en bas
        updated_content = '\n'.join(lines)
        updated_content = re.sub(
            r'\*Updated: .+\*',
            f'*Updated: {datetime.now().strftime("%B %d, %Y")}*',
            updated_content
        )
        
        # Écrire le README modifié
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(updated_content)
        
        return True
    
    except Exception as e:
        print(f"❌ Erreur lors de la mise à jour du README: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Ajoute automatiquement une entrée dans le README.md"
    )
    parser.add_argument(
        "file_path",
        help="Chemin vers le fichier de challenge (ex: freecodecamp-challenges/2026-11-05-matrix-builder.py)"
    )
    parser.add_argument(
        "--root",
        default=".",
        help="Racine du repo (défaut: .)"
    )
    args = parser.parse_args()
    
    # Résoudre les chemins
    file_path = Path(args.file_path).resolve()
    if not file_path.exists():
        print(f"❌ Fichier introuvable: {file_path}")
        sys.exit(1)
    
    # Analyser le fichier
    print(f"\n📄 Traitement: {file_path.name}")
    info = parse_file_path(str(file_path))
    
    print(f"✓ Type: {info['table_key']}")
    print(f"✓ Date: {info['date']}")
    print(f"✓ Nom: {info['name']}")
    print(f"✓ Langue: {info['language']}")
    
    # Trouver le README
    readme_path = find_readme(args.root)
    
    # Chemin relatif pour le lien markdown (compatible GitHub)
    root_abs = Path(args.root).resolve()
    relative_path = str(file_path.relative_to(root_abs))
    
    # Stocker le chemin relatif dans info (disponible partout)
    info["relative_path"] = relative_path
    
    # Mettre à jour le README
    success = update_readme(readme_path, info, relative_path)
    
    if success:
        print(f"\n✅ Succès! Ligne ajoutée dans README.md")
        print(f"📝 Voici la ligne générée:")
        print(get_table_row(info, relative_path))
    else:
        print("\n⚠️ Mise à jour automatique échouée. Voir instructions ci-dessus.")


if __name__ == "__main__":
    main()
