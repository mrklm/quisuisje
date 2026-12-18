# <img src="assets/quisuisje.png" alt="" height="40"> Quisuisje

> [!NOTE]
> **Version 1.3.2.** Affichage et installation testés sous Ubuntu 24.04 et macOS Catalina, Big Sur et Sonoma (Mac Intel). L'ouverture et la fermeture de l'accès à distance restent à valider en conditions réelles.

Quand on a plusieurs ordinateurs à la maison, on finit par ne plus savoir lequel est lequel, ni quelle adresse IP il a reçue de la box. **Quisuisje** répond en un clic : une petite fenêtre affiche le nom de l'ordinateur et son adresse sur le réseau local.

En bonus, elle permet d'**ouvrir ou de fermer l'accès à distance (SSH)** de la machine, avec une **fermeture automatique** pour ne jamais laisser un accès ouvert par oubli.

![License](https://img.shields.io/badge/License-GPLv3-blue)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue)

## Fonctionnalités

- **Surnom** de la machine en gros (celui que vous lui donnez à l'installation), puis son **adresse IP** locale.
- Nom de l'ordinateur, nom réseau, système et compte utilisateur.
- Bouton **Copier l'adresse** et bouton **Actualiser** (après un changement de réseau, par exemple).
- Cadre **Accès à distance (SSH)** :
  - la case **Accès ouvert** reflète l'état réel de la machine (serveur SSH à l'écoute ou non) ;
  - la cocher ou la décocher demande le **mot de passe administrateur** du système ;
  - **Fermeture automatique après 1, 2, 4 ou 8 heures**, cochée par défaut (2 h) ;
  - ligne d'état en couleur : fermé (vert), ouvert avec fermeture prévue à telle heure (orange), ouvert sans fermeture automatique (rouge).
- Aucune dépendance : uniquement la bibliothèque standard de Python et Tkinter.

## Compatibilité

| Système | Affichage | Accès à distance |
|---|---|---|
| Linux (Ubuntu, Debian, Fedora…) | ✅ | ✅ si un serveur SSH (`openssh-server`) est installé ; autorisation par `pkexec` |
| macOS 10.15 et plus | ✅ | ✅ « Session à distance » ; autorisation par la fenêtre standard de macOS |
| Windows 10 et 11 | ✅ avec Python | ✅ serveur OpenSSH (installé au besoin) ; autorisation par la demande administrateur (UAC) — à valider |

Python 3.8 ou plus récent, avec Tkinter. Sur Mac, l'application utilise le Python de [python.org](https://www.python.org/downloads/macos/) ou de Homebrew s'il est présent, sinon celui d'Apple (Outils de ligne de commande).

## Installation

Téléchargez le dépôt (bouton **Code → Download ZIP**, ou `git clone https://github.com/mrklm/quisuisje.git`), puis :

**Linux**
```bash
bash installer-linux.sh "mon-surnom"
```
L'application apparaît dans le menu sous le nom « Qui suis-je ? ». Si Tkinter manque : `sudo apt install python3-tk` (Debian, Ubuntu) ou `sudo dnf install python3-tkinter` (Fedora).

**macOS, application prête à l'emploi** (sans Python) : téléchargez `Quisuisje-<version>-macOS-universal2.zip`, décompressez-le et placez **Quisuisje** dans le dossier Applications. L'application n'étant pas signée par Apple, le premier lancement se fait par **clic droit → Ouvrir**, puis **Ouvrir**. Surnom facultatif :
```bash
mkdir -p ~/.config/quisuisje && echo "mon-surnom" > ~/.config/quisuisje/surnom.txt
```

**macOS, depuis les sources** (compte administrateur)
```bash
bash installer-mac.sh "mon-surnom"
```
L'application `Quisuisje` est créée dans le dossier **Applications**.

**Windows** (Python installé, par exemple avec `winget install -e --id Python.Python.3.12`) — dans PowerShell, sans droits administrateur :
```powershell
irm https://github.com/mrklm/quisuisje/archive/refs/heads/main.zip -OutFile $env:TEMP\quisuisje.zip
Expand-Archive $env:TEMP\quisuisje.zip $env:TEMP\quisuisje -Force
powershell -ExecutionPolicy Bypass -File $env:TEMP\quisuisje\quisuisje-main\installer-windows.ps1 "mon-surnom"
```
Des raccourcis « Qui suis-je » sont créés dans le menu Démarrer et sur le Bureau.

**À distance, depuis un Linux** (connexion SSH par clé déjà en place) :
```bash
bash deployer.sh <alias-ssh> ["surnom"]
```
Le script détecte s'il s'agit d'un Mac ou d'un Linux et lance le bon installateur. Sans surnom, c'est l'alias SSH qui est affiché.

Le surnom est facultatif ; il est rangé dans `surnom.txt`, à côté du programme (ou dans `~/.config/quisuisje/surnom.txt`). Pour le changer, relancez l'installation avec un autre surnom.

## Construire l'application Mac

Sur un Mac, avec le Python 3.13 de [python.org](https://www.python.org/downloads/macos/) (installateur universal2 ; celui de Homebrew ne convient pas) :
```bash
bash build-macos.sh
```
Le script crée un environnement isolé, installe PyInstaller, construit `Quisuisje.app` (Intel + Apple Silicon, macOS 10.13 et plus) et le zip `releases/Quisuisje-<version>-macOS-universal2.zip`.

## Construire les livrables Linux

Sur un PC Linux x86_64 (Debian/Ubuntu : `sudo apt install python3-venv python3-tk`) :
```bash
bash build-linux.sh
```
Le script produit dans `releases/` :
- `Quisuisje-<version>-Linux.tar.gz` : les sources et l'installateur, pour toutes les distributions (décompresser, puis `bash installer-linux.sh`) ;
- `Quisuisje-<version>-x86_64.AppImage` : un exécutable autonome, Python et Tk inclus (rendre exécutable, puis double-cliquer). Il fonctionne sur les distributions aussi récentes ou plus que la machine de build.

## Construire l'application Windows

Sur un PC Windows avec Python 3.12 ou 3.13 (python.org ou `winget install -e --id Python.Python.3.12`), dans PowerShell à la racine du dépôt :
```powershell
powershell -ExecutionPolicy Bypass -File build-windows.ps1
```
Le script crée un environnement isolé, installe PyInstaller, construit `Quisuisje.exe` (un seul fichier, Python inclus, sans fenêtre de console) et le zip `releases\Quisuisje-<version>-Windows-x86_64.zip`, avec son empreinte SHA-256.

## Mode texte

```bash
python3 quisuisje.py --texte
```
Affiche les mêmes informations dans le terminal, y compris l'état de l'accès SSH.

## Comment fonctionne l'accès à distance

| | Ouvrir | Fermer | Fermeture automatique |
|---|---|---|---|
| **Linux** | `systemctl enable --now` du service SSH ; avec fermeture automatique, simple `systemctl start` (un redémarrage referme donc aussi) | `systemctl disable --now` du service et de `ssh.socket` | minuteur systemd temporaire `quisuisje-fermeture` |
| **macOS** | `launchctl load -w` de `ssh.plist` | `launchctl unload -w` | processus d'attente `quisuisje-fermeture`, lancé en administrateur |
| **Windows** | service `sshd` en démarrage automatique ; avec fermeture automatique, démarrage manuel (un redémarrage referme donc aussi). Installe le serveur OpenSSH et une règle de pare-feu limitée au réseau local s'ils manquent | `sshd` arrêté et désactivé | tâche planifiée système `quisuisje-fermeture` |

- Fermer à la main annule la fermeture automatique prévue.
- L'heure de fermeture prévue est notée dans `~/.quisuisje-fermeture`.
- **Limite sur Mac** : si le Mac redémarre avant l'heure prévue, l'accès reste ouvert. Quisuisje l'affiche alors en rouge ; décochez « Accès ouvert » pour fermer.
- Quisuisje n'autorise aucune clé SSH : il ne fait qu'allumer ou éteindre le serveur.

## Désinstallation

- **Linux** : `rm -r ~/.local/share/quisuisje ~/.local/share/applications/quisuisje.desktop`
- **macOS** : mettre `Quisuisje` du dossier Applications à la corbeille.
- **Windows** : supprimer `%LOCALAPPDATA%\Quisuisje` et les deux raccourcis « Qui suis-je ».

## Licence

GPLv3 — voir [LICENSE](LICENSE).
