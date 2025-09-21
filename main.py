#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de nettoyage et formatage pour fichiers CSS et HTML
Auteur: Assistant Claude
"""

import os
import re
import argparse
from pathlib import Path
import cssutils
import logging
from bs4 import BeautifulSoup, Comment

class CodeCleaner:
    def __init__(self):
        # Désactiver les warnings de cssutils
        cssutils.log.setLevel(logging.CRITICAL)
    
    def clean_css(self, css_content):
        """
        Nettoie et formate le contenu CSS
        """
        try:
            # Parser le CSS
            sheet = cssutils.parseString(css_content)
            
            # Supprimer les règles vides
            rules_to_remove = []
            for rule in sheet:
                if hasattr(rule, 'style') and len(rule.style) == 0:
                    rules_to_remove.append(rule)
            
            for rule in rules_to_remove:
                sheet.deleteRule(rule)
            
            # Retourner le CSS formaté
            return sheet.cssText.decode('utf-8')
            
        except Exception as e:
            print(f"Erreur lors du nettoyage CSS: {e}")
            return self.basic_css_clean(css_content)
    
    def basic_css_clean(self, css_content):
        """
        Nettoyage CSS basique sans cssutils
        """
        # Supprimer les commentaires CSS
        css_content = re.sub(r'/\*.*?\*/', '', css_content, flags=re.DOTALL)
        
        # Supprimer les espaces multiples
        css_content = re.sub(r'\s+', ' ', css_content)
        
        # Nettoyer les accolades
        css_content = re.sub(r'\s*{\s*', ' {\n    ', css_content)
        css_content = re.sub(r'\s*}\s*', '\n}\n', css_content)
        css_content = re.sub(r';\s*', ';\n    ', css_content)
        
        # Supprimer les lignes vides multiples
        css_content = re.sub(r'\n\s*\n', '\n', css_content)
        
        return css_content.strip()
    
    def clean_html(self, html_content):
        """
        Nettoie et formate le contenu HTML
        """
        try:
            # Parser le HTML
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Supprimer les commentaires HTML
            comments = soup.find_all(string=lambda text: isinstance(text, Comment))
            for comment in comments:
                comment.extract()
            
            # Supprimer les attributs vides
            for tag in soup.find_all():
                attrs_to_remove = []
                for attr, value in tag.attrs.items():
                    if not value or (isinstance(value, list) and not any(value)):
                        attrs_to_remove.append(attr)
                
                for attr in attrs_to_remove:
                    del tag.attrs[attr]
            
            # Supprimer les balises vides (sauf self-closing tags)
            self_closing_tags = ['br', 'hr', 'img', 'input', 'meta', 'link', 'area', 'base', 'col', 'embed', 'source', 'track', 'wbr']
            
            for tag in soup.find_all():
                if (tag.name not in self_closing_tags and 
                    not tag.get_text(strip=True) and 
                    not tag.find_all() and 
                    tag.name not in ['script', 'style']):
                    tag.decompose()
            
            # Retourner le HTML formaté
            return soup.prettify()
            
        except Exception as e:
            print(f"Erreur lors du nettoyage HTML: {e}")
            return html_content
    
    def clean_file(self, file_path):
        """
        Nettoie un fichier CSS ou HTML
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            print(f"Le fichier {file_path} n'existe pas.")
            return False
        
        try:
            # Lire le contenu du fichier
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Créer une sauvegarde
            backup_path = file_path.with_suffix(file_path.suffix + '.backup')
            with open(backup_path, 'w', encoding='utf-8') as backup:
                backup.write(content)
            
            print(f"Sauvegarde créée: {backup_path}")
            
            # Nettoyer selon l'extension
            if file_path.suffix.lower() == '.css':
                cleaned_content = self.clean_css(content)
            elif file_path.suffix.lower() in ['.html', '.htm']:
                cleaned_content = self.clean_html(content)
            else:
                print(f"Extension non supportée: {file_path.suffix}")
                return False
            
            # Écrire le contenu nettoyé
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(cleaned_content)
            
            print(f"Fichier nettoyé: {file_path}")
            return True
            
        except Exception as e:
            print(f"Erreur lors du traitement de {file_path}: {e}")
            return False
    
    def clean_directory(self, directory_path, recursive=True):
        """
        Nettoie tous les fichiers CSS et HTML d'un répertoire
        """
        directory = Path(directory_path)
        
        if not directory.exists() or not directory.is_dir():
            print(f"Le répertoire {directory} n'existe pas.")
            return
        
        # Extensions à traiter
        extensions = ['.css', '.html', '.htm']
        
        # Chercher les fichiers
        if recursive:
            files = []
            for ext in extensions:
                files.extend(directory.rglob(f'*{ext}'))
        else:
            files = []
            for ext in extensions:
                files.extend(directory.glob(f'*{ext}'))
        
        print(f"Trouvé {len(files)} fichiers à nettoyer...")
        
        # Nettoyer chaque fichier
        success_count = 0
        for file_path in files:
            if self.clean_file(file_path):
                success_count += 1
        
        print(f"Nettoyage terminé: {success_count}/{len(files)} fichiers traités avec succès.")

def interactive_mode():
    """
    Mode interactif pour demander les informations à l'utilisateur
    """
    print("=== NETTOYEUR DE CODE CSS/HTML ===\n")
    
    # Demander le chemin
    while True:
        path_input = input("Entrez le chemin du fichier ou répertoire à nettoyer: ").strip()
        if not path_input:
            print("Veuillez entrer un chemin valide.")
            continue
        
        path = Path(path_input)
        if not path.exists():
            print(f"Le chemin '{path}' n'existe pas. Veuillez réessayer.")
            continue
        
        break
    
    cleaner = CodeCleaner()
    
    # Si c'est un fichier
    if path.is_file():
        if path.suffix.lower() not in ['.css', '.html', '.htm']:
            print(f"Extension non supportée: {path.suffix}")
            print("Extensions supportées: .css, .html, .htm")
            return
        
        print(f"\nFichier détecté: {path}")
        confirm = input("Voulez-vous nettoyer ce fichier? (o/n): ").lower()
        
        if confirm in ['o', 'oui', 'y', 'yes']:
            cleaner.clean_file(path)
        else:
            print("Opération annulée.")
    
    # Si c'est un répertoire
    elif path.is_dir():
        print(f"\nRépertoire détecté: {path}")
        
        # Compter les fichiers
        extensions = ['.css', '.html', '.htm']
        files_recursive = []
        files_non_recursive = []
        
        for ext in extensions:
            files_recursive.extend(path.rglob(f'*{ext}'))
            files_non_recursive.extend(path.glob(f'*{ext}'))
        
        print(f"Fichiers trouvés:")
        print(f"  - Dans ce répertoire seulement: {len(files_non_recursive)} fichiers")
        print(f"  - Incluant les sous-répertoires: {len(files_recursive)} fichiers")
        
        if len(files_recursive) == 0:
            print("Aucun fichier CSS/HTML trouvé.")
            return
        
        # Demander le mode de traitement
        while True:
            mode = input("\nComment voulez-vous procéder?\n"
                        "1. Traiter seulement ce répertoire\n"
                        "2. Traiter ce répertoire et tous les sous-répertoires\n"
                        "3. Annuler\n"
                        "Votre choix (1/2/3): ").strip()
            
            if mode == '1':
                recursive = False
                files_count = len(files_non_recursive)
                break
            elif mode == '2':
                recursive = True
                files_count = len(files_recursive)
                break
            elif mode == '3':
                print("Opération annulée.")
                return
            else:
                print("Choix invalide. Veuillez entrer 1, 2 ou 3.")
        
        # Confirmation finale
        print(f"\n{files_count} fichiers seront traités.")
        confirm = input("Continuer? (o/n): ").lower()
        
        if confirm in ['o', 'oui', 'y', 'yes']:
            cleaner.clean_directory(path, recursive=recursive)
        else:
            print("Opération annulée.")
    
    else:
        print(f"Le chemin {path} n'est ni un fichier ni un répertoire valide.")

def command_line_mode():
    """
    Mode ligne de commande avec arguments
    """
    parser = argparse.ArgumentParser(description='Nettoyeur de code CSS et HTML')
    parser.add_argument('path', nargs='?', help='Chemin vers le fichier ou répertoire à nettoyer')
    parser.add_argument('--no-recursive', action='store_true', 
                       help='Ne pas traiter les sous-répertoires (par défaut: récursif)')
    parser.add_argument('--interactive', '-i', action='store_true',
                       help='Mode interactif')
    
    args = parser.parse_args()
    
    # Si mode interactif ou aucun chemin fourni
    if args.interactive or args.path is None:
        interactive_mode()
        return
    
    # Mode ligne de commande classique
    cleaner = CodeCleaner()
    path = Path(args.path)
    
    if path.is_file():
        cleaner.clean_file(path)
    elif path.is_dir():
        cleaner.clean_directory(path, recursive=not args.no_recursive)
    else:
        print(f"Le chemin {path} n'est ni un fichier ni un répertoire valide.")

if __name__ == "__main__":
    try:
        command_line_mode()
    except KeyboardInterrupt:
        print("\nNettoyage interrompu par l'utilisateur.")
    except Exception as e:
        print(f"Erreur: {e}")
        
    # Exemple d'utilisation programmatique
    """
    # Pour utiliser dans un autre script:
    cleaner = CodeCleaner()
    
    # Nettoyer un fichier spécifique
    cleaner.clean_file("mon_style.css")
    
    # Nettoyer un répertoire
    cleaner.clean_directory("./mon_projet", recursive=True)
    """