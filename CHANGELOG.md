# Changelog

Toutes les modifications notables de ce projet sont documentées dans ce fichier.  
Le format est inspiré de *Keep a Changelog* et le versionnement suit une logique sémantique pragmatique.

## [1.3.3] – 2026-12-26

### Corrigé

- Linux : la demande de mot de passe pouvait être annulée par le bureau sans
  s'afficher. Elle part maintenant une demi-seconde après le clic, avec trois
  essais au maximum.
- Linux : en cas d'échec, la raison réelle est affichée.

## [1.3.2] – 2026-12-18

### Ajouté

- Script `build-linux.sh` : archive des sources pour Linux et AppImage
  autonome (Python et Tk inclus), livrées dans `releases/`.

## [1.3.1] – 2026-12-18

### Ajouté

- Script `build-windows.ps1` : exécutable Windows autonome (Python inclus),
  livré en zip dans `releases\` avec son empreinte SHA-256.

## [1.3.0] – 2026-12-18

### Ajouté

- Script `build-macos.sh` : application Mac autonome (Python inclus),
  universelle Intel + Apple Silicon, compatible macOS 10.13 et plus,
  livrée en zip dans `releases/`.
- Le surnom peut aussi être lu dans `~/.config/quisuisje/surnom.txt`
  (utile pour l'application autonome).

## [1.2.1] – 2026-12-18

### Corrigé

- Linux : la fenêtre ne saute plus de la hauteur de la barre de titre au
  début d'un glissement.

## [1.2.0] – 2026-12-18

### Ajouté

- Windows : ouverture et fermeture de l'accès à distance depuis Quisuisje,
  avec demande d'autorisation administrateur (UAC). Installe le serveur
  OpenSSH et une règle de pare-feu limitée au réseau local s'ils manquent.
- Windows : fermeture automatique par une tâche planifiée du système ;
  l'ouverture temporaire ne survit pas à un redémarrage.

## [1.1.0] – 2026-12-18

### Ajouté

- Installateur Windows (`installer-windows.ps1`) : raccourcis « Qui suis-je »
  dans le menu Démarrer et sur le Bureau. Sous Windows, la fenêtre affiche
  le nom et l'adresse ; l'accès à distance n'y est pas encore pilotable.

## [1.0.4] – 2026-12-18

### Modifié

- La fenêtre s'ouvre centrée à l'écran.
- Linux (écrans tactiles) : la fenêtre se déplace en la faisant glisser par
  n'importe quelle zone hors boutons, la barre de titre ne réagissant pas au doigt.

## [1.0.3] – 2026-12-18

### Modifié

- Le mode texte (`--texte`) fonctionne même sans Tkinter ; sans Tkinter,
  la fenêtre indique le paquet à installer.

## [1.0.2] – 2026-12-18

### Corrigé

- La 1.0.1 ne s'ouvrait plus (erreur « Fenetre is not defined ») :
  une ligne du programme avait été supprimée par erreur.

## [1.0.1] – 2026-12-18

### Corrigé

- Mode sombre (macOS) : les informations et l'adresse IP étaient illisibles.
  Les couleurs s'adaptent désormais au thème du système.

## [1.0.0] – 2026-12-18

### Ajouté

- Fenêtre affichant le surnom, le nom et l'adresse IP locale de l'ordinateur,
  avec système, nom réseau et compte ; boutons Copier l'adresse et Actualiser.
- Ouverture et fermeture de l'accès à distance (SSH) sous Linux et macOS,
  avec demande du mot de passe administrateur.
- Fermeture automatique de l'accès après 1, 2, 4 ou 8 heures.
- Mode texte (`--texte`).
- Installateurs Linux et macOS, et déploiement à distance par SSH.
