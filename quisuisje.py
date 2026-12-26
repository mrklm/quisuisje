#!/usr/bin/env python3
"""Quisuisje : affiche le nom de cet ordinateur et son adresse IP sur le réseau local.

Bibliothèque standard uniquement (Python 3.8 et plus, Tk 8.5 et plus) :
fonctionne sous Linux, macOS (y compris Catalina et Big Sur) et Windows.
"""
import base64
import getpass
import os
import platform
import socket
import subprocess
import sys
import time

try:
    import tkinter as tk
except ImportError:  # le mode texte reste utilisable sans Tkinter
    tk = None

VERSION = "1.3.3"
DOSSIER = os.path.dirname(os.path.abspath(__file__))
DELAI_DEMANDE = 500  # millisecondes entre le clic et la demande de mot de passe
ESSAIS_DEMANDE = 3
BOX = "192.168.1.254"  # sert seulement à trouver l'interface utilisée (aucun paquet envoyé)


def lancer(commande):
    try:
        return subprocess.run(commande, capture_output=True, text=True, timeout=3,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip()
    except Exception:
        return ""


def nom_ordinateur():
    systeme = platform.system()
    if systeme == "Darwin":
        nom = lancer(["scutil", "--get", "ComputerName"])
    elif systeme == "Linux":
        nom = lancer(["hostnamectl", "--pretty"])
    else:
        nom = os.environ.get("COMPUTERNAME", "")
    return nom or platform.node() or "inconnu"


def surnom():
    """Surnom choisi à l'installation : surnom.txt à côté du programme, sinon
    ~/.config/quisuisje/surnom.txt (pour l'application Mac autonome, non modifiable)."""
    for chemin in (os.path.join(DOSSIER, "surnom.txt"), os.path.expanduser("~/.config/quisuisje/surnom.txt")):
        try:
            with open(chemin, encoding="utf-8") as f:
                texte = f.read().strip()
            if texte:
                return texte
        except OSError:
            continue
    return ""


def nom_reseau():
    return socket.gethostname().split(".")[0]


def adresse_ip():
    """Adresse IPv4 de l'interface qui mène à la box (pas de connexion réelle en UDP)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect((BOX, 9))
        return s.getsockname()[0]
    except OSError:
        return "aucune (pas de réseau)"
    finally:
        s.close()


def systeme():
    nom = platform.system()
    if nom == "Darwin":
        return "macOS " + platform.mac_ver()[0]
    if nom == "Linux":
        try:
            with open("/etc/os-release", encoding="utf-8") as f:
                for ligne in f:
                    if ligne.startswith("PRETTY_NAME="):
                        return ligne.split("=", 1)[1].strip().strip('"')
        except OSError:
            pass
        return "Linux"
    if nom == "Windows":
        return "Windows " + platform.release()
    return nom


def compte():
    try:
        return getpass.getuser()
    except Exception:
        return "inconnu"


# ---------------------------------------------------------------- Accès à distance (SSH)

ECHEANCE = os.path.expanduser("~/.quisuisje-fermeture")  # heure de fermeture automatique prévue
MARQUE = "quisuisje-fermeture"
DELAIS = ["1 h", "2 h", "4 h", "8 h"]


def ssh_ouvert():
    """Vrai si un serveur SSH écoute sur cette machine (port 22)."""
    for hote in ("127.0.0.1", "::1"):
        try:
            with socket.create_connection((hote, 22), timeout=0.5):
                return True
        except OSError:
            continue
    return False


def unites_linux():
    """Unités systemd du serveur SSH présentes : (service, socket) ou (None, None)."""
    sortie = lancer(["systemctl", "list-unit-files", "--no-legend", "ssh.service", "sshd.service", "ssh.socket"])
    noms = [ligne.split()[0] for ligne in sortie.splitlines() if ligne.strip()]
    service = "ssh.service" if "ssh.service" in noms else ("sshd.service" if "sshd.service" in noms else None)
    return service, ("ssh.socket" if "ssh.socket" in noms else None)


def ssh_pilotable():
    """Renvoie (True, "") si la case peut fonctionner ici, sinon (False, raison)."""
    nom = platform.system()
    if nom == "Darwin":
        return True, ""
    if nom == "Linux":
        if not unites_linux()[0]:
            return False, "Serveur SSH non installé sur cet ordinateur."
        if not lancer(["sh", "-c", "command -v pkexec"]):
            return False, "pkexec introuvable : impossible de demander l'autorisation."
        return True, ""
    if nom == "Windows":
        return True, ""
    return False, "Non disponible sur ce système."


def commande_ssh(ouvrir, secondes):
    """Commande à exécuter en administrateur. secondes = 0 : pas de fermeture automatique."""
    nom = platform.system()
    if nom == "Darwin":
        plist = "/System/Library/LaunchDaemons/ssh.plist"
        fermer = "launchctl unload -w {} 2>/dev/null; launchctl bootout system/com.openssh.sshd 2>/dev/null; true".format(plist)
        # Le motif entre crochets évite que pkill ne tue la commande elle-même.
        annuler = "pkill -f 'quisuisje-ferm[e]ture' 2>/dev/null; "
        if not ouvrir:
            return annuler + fermer
        cmd = annuler + "launchctl load -w {} 2>/dev/null; true".format(plist)
        if secondes:
            # Le nom du processus d'attente est reconstitué (M + eture) pour la même raison.
            cmd += "; M=quisuisje-ferm; nohup /bin/sh -c 'sleep {}; {}' ${{M}}eture >/dev/null 2>&1 &".format(secondes, fermer)
        return cmd
    if nom == "Windows":
        tache = "Unregister-ScheduledTask -TaskName {} -Confirm:$false -ErrorAction SilentlyContinue; ".format(MARQUE)
        fermer = "Stop-Service sshd -ErrorAction SilentlyContinue; Set-Service sshd -StartupType Disabled"
        if not ouvrir:
            return tache + fermer
        cmd = (tache
               # Installe le serveur OpenSSH s'il manque (une à deux minutes).
               + "if (-not (Get-Service sshd -ErrorAction SilentlyContinue)) "
               "{ Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0 | Out-Null }; "
               # Pare-feu : règle limitée au réseau local si aucune règle n'existe.
               "if (-not (Get-NetFirewallRule -Name *OpenSSH-Server* -ErrorAction SilentlyContinue)) "
               "{ New-NetFirewallRule -Name OpenSSH-Server-In-TCP -DisplayName 'OpenSSH Server (sshd)' "
               "-Direction Inbound -Protocol TCP -LocalPort 22 -RemoteAddress LocalSubnet -Action Allow | Out-Null }; ")
        if secondes:
            # Démarrage manuel : un redémarrage referme aussi. Tâche planifiée système pour la fermeture.
            cmd += ("Set-Service sshd -StartupType Manual; Start-Service sshd; "
                    "$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "
                    "'-NoProfile -WindowStyle Hidden -Command \"{0}; Unregister-ScheduledTask -TaskName {1} -Confirm:$false\"'; "
                    "$t = New-ScheduledTaskTrigger -Once -At (Get-Date).AddSeconds({2}); "
                    "$p = New-ScheduledTaskPrincipal -UserId 'S-1-5-18' -LogonType ServiceAccount -RunLevel Highest; "
                    "Register-ScheduledTask -TaskName {1} -Action $a -Trigger $t -Principal $p -Force | Out-Null").format(
                        fermer, MARQUE, secondes)
        else:
            cmd += "Set-Service sshd -StartupType Automatic; Start-Service sshd"
        return cmd
    service, sock = unites_linux()
    unites = " ".join(u for u in (sock, service) if u)
    annuler = "systemctl stop {0}.timer {0}.service 2>/dev/null; systemctl reset-failed {0}.timer {0}.service 2>/dev/null; ".format(MARQUE)
    if not ouvrir:
        return annuler + "systemctl disable --now {}".format(unites)
    if secondes:
        # Ouverture temporaire : pas d'activation au démarrage, donc un redémarrage referme aussi.
        return annuler + "systemctl start {0} && systemd-run --quiet --unit={1} --on-active={2}s systemctl stop {3}".format(
            service, MARQUE, secondes, unites)
    return annuler + "systemctl enable --now {}".format(service)


def lancer_admin(commande):
    """Démarre la commande en administrateur (le système demande le mot de passe). Renvoie un Popen."""
    if platform.system() == "Darwin":
        echappee = commande.replace("\\", "\\\\").replace('"', '\\"')
        script = 'do shell script "{}" with administrator privileges'.format(echappee)
        return subprocess.Popen(["osascript", "-e", script], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if platform.system() == "Windows":
        script = "$ErrorActionPreference = 'Stop'; try { " + commande + " ; exit 0 } catch { exit 1 }"
        encode = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
        # Start-Process -Verb RunAs déclenche la demande d'autorisation (UAC) ; un refus renvoie une erreur.
        externe = ("$p = Start-Process powershell.exe -Verb RunAs -WindowStyle Hidden -Wait -PassThru "
                   "-ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-EncodedCommand','{}'; exit $p.ExitCode").format(encode)
        return subprocess.Popen(["powershell.exe", "-NoProfile", "-WindowStyle", "Hidden", "-Command", externe],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return subprocess.Popen(["pkexec", "/bin/sh", "-c", commande], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def lire_echeance():
    try:
        with open(ECHEANCE, encoding="utf-8") as f:
            return float(f.read().strip())
    except (OSError, ValueError):
        return 0.0


def ecrire_echeance(horodatage):
    try:
        if horodatage:
            with open(ECHEANCE, "w", encoding="utf-8") as f:
                f.write(str(horodatage))
        elif os.path.exists(ECHEANCE):
            os.remove(ECHEANCE)
    except OSError:
        pass


# Couleurs pensées pour un fond clair, et leur équivalent lisible en mode sombre.
COULEURS_SOMBRE = {
    "#666666": "#a0a0a0",  # libellés discrets
    "#333333": "#d8d8d8",  # détails
    "#1f4e79": "#7fb3e6",  # adresse IP
    "#2e7d32": "#7bd88f",  # vert : fermé, message OK
    "#c55a11": "#f0a050",  # orange : ouvert avec fermeture prévue
    "#c00000": "#ff7070",  # rouge : ouvert sans fermeture
}


def theme_sombre(racine):
    """Vrai si la fenêtre s'affiche sur fond sombre (mode sombre du système)."""
    if platform.system() == "Darwin":
        # Le Tk 8.5 d'Apple ignore le mode sombre : il reste toujours clair.
        if tk.TkVersion < 8.6:
            return False
        return lancer(["defaults", "read", "-g", "AppleInterfaceStyle"]) == "Dark"
    try:
        rouge, vert, bleu = (v / 257 for v in racine.winfo_rgb(racine.cget("bg")))
    except tk.TclError:
        return False
    return (0.299 * rouge + 0.587 * vert + 0.114 * bleu) < 128


def fenetre_refusee(code, duree):
    """Vrai si le bureau Linux a annulé la demande de mot de passe sans pouvoir l'afficher.

    pkexec renvoie 126 dans ce cas, comme lors d'une annulation à la main : seule la
    durée les distingue (personne n'annule en moins d'une seconde)."""
    return platform.system() == "Linux" and code == 126 and duree < 1.0


def raison_echec(code, erreurs, refusee):
    """Phrase affichée quand la commande administrateur n'a pas abouti."""
    if refusee:
        return "Le bureau n'a pas pu afficher la demande de mot de passe.\nFermez les menus ouverts, puis réessayez."
    if platform.system() == "Linux" and code != 126:
        lignes = [ligne.strip() for ligne in erreurs.splitlines() if ligne.strip()]
        detail = " ".join(lignes[:2])[:200] or "code {}".format(code)
        return "La commande a échoué : " + detail
    return "Action annulée ou refusée : rien n'a été modifié."


class Fenetre:
    def __init__(self, racine):
        self.racine = racine
        racine.title("Qui suis-je ? – v" + VERSION)
        racine.resizable(False, False)
        self.sombre = theme_sombre(racine)
        self.image = None
        for fichier in ("quisuisje-fenetre.gif", "quisuisje.png"):
            for dossier in (DOSSIER, os.path.join(DOSSIER, "assets")):
                try:
                    self.image = tk.PhotoImage(file=os.path.join(dossier, fichier))
                    break
                except tk.TclError:
                    continue
            if self.image is not None:
                break
        if self.image is not None and platform.system() != "Darwin":
            try:
                racine.iconphoto(True, self.image)
            except tk.TclError:
                pass

        cadre = tk.Frame(racine, padx=18, pady=16)
        cadre.pack()
        if self.image is not None:
            tk.Label(cadre, image=self.image).grid(row=0, column=0, rowspan=7, padx=(0, 18), sticky="n")

        self.nom = tk.Label(cadre, font=("Helvetica", 20, "bold"), anchor="w")
        self.nom.grid(row=0, column=1, columnspan=2, sticky="w")
        tk.Label(cadre, text="Adresse IP", fg=self.coul("#666666"), anchor="w").grid(row=1, column=1, columnspan=2, sticky="w", pady=(10, 0))
        self.ip = tk.Label(cadre, font=("Helvetica", 24, "bold"), fg=self.coul("#1f4e79"), anchor="w")
        self.ip.grid(row=2, column=1, columnspan=2, sticky="w")
        self.details = tk.Label(cadre, justify="left", anchor="w", fg=self.coul("#333333"))
        self.details.grid(row=3, column=1, columnspan=2, sticky="w", pady=(10, 0))

        bloc = tk.LabelFrame(cadre, text=" Accès à distance (SSH) ", padx=8, pady=6)
        bloc.grid(row=4, column=1, columnspan=2, sticky="we", pady=(12, 0))
        self.var_ouvert = tk.BooleanVar(value=False)
        self.case_ouvert = tk.Checkbutton(bloc, text="Accès ouvert", variable=self.var_ouvert, command=self.basculer)
        self.case_ouvert.grid(row=0, column=0, columnspan=2, sticky="w")
        self.var_auto = tk.BooleanVar(value=True)
        self.case_auto = tk.Checkbutton(bloc, text="Fermeture automatique après", variable=self.var_auto)
        self.case_auto.grid(row=1, column=0, sticky="w")
        self.var_delai = tk.StringVar(value="2 h")
        self.menu_delai = tk.OptionMenu(bloc, self.var_delai, *DELAIS)
        self.menu_delai.grid(row=1, column=1, sticky="w")
        self.etat_ssh = tk.Label(bloc, text="", anchor="w", justify="left")
        self.etat_ssh.grid(row=2, column=0, columnspan=2, sticky="w", pady=(4, 0))
        self.action = None

        self.occupe = False

        self.message = tk.Label(cadre, text="", fg=self.coul("#2e7d32"), anchor="w", justify="left", wraplength=380)
        self.message.grid(row=5, column=1, columnspan=2, sticky="w", pady=(6, 0))
        boutons = tk.Frame(cadre)
        boutons.grid(row=6, column=1, columnspan=2, sticky="w", pady=(8, 0))
        tk.Button(boutons, text="Copier l'adresse", command=self.copier).pack(side="left")
        tk.Button(boutons, text="Actualiser", command=self.actualiser).pack(side="left", padx=6)
        tk.Button(boutons, text="Fermer", command=racine.destroy).pack(side="left")
        racine.bind("<Escape>", lambda _e: racine.destroy())
        self.actualiser()
        self.centrer()
        if platform.system() != "Darwin":
            # Sous Linux (tablette tactile), la barre de titre d'une fenêtre Tk ne se
            # déplace pas au doigt : on peut la faire glisser par n'importe quelle zone
            # qui n'est pas un bouton ou une case.
            self.glisser_par(cadre)

    def centrer(self):
        self.racine.update_idletasks()
        largeur, hauteur = self.racine.winfo_reqwidth(), self.racine.winfo_reqheight()
        x = max(0, (self.racine.winfo_screenwidth() - largeur) // 2)
        y = max(0, (self.racine.winfo_screenheight() - hauteur) // 3)
        self.racine.geometry("+{}+{}".format(x, y))

    def glisser_par(self, widget):
        if isinstance(widget, (tk.Button, tk.Checkbutton, tk.Menubutton)):
            return
        widget.bind("<ButtonPress-1>", self.debut_glisser, add="+")
        widget.bind("<B1-Motion>", self.glisser, add="+")
        for enfant in widget.winfo_children():
            self.glisser_par(enfant)

    def debut_glisser(self, evenement):
        # Position lue dans geometry() (cadre compris) : winfo_x/winfo_y donnent l'intérieur,
        # décalé de la hauteur de la barre de titre, ce qui ferait sauter la fenêtre.
        _taille, x, y = self.racine.geometry().replace("-", "+-").split("+", 2)
        self.depart = (evenement.x_root, evenement.y_root, int(x), int(y.replace("+", "")))

    def glisser(self, evenement):
        x0, y0, fx, fy = self.depart
        self.racine.geometry("+{}+{}".format(fx + evenement.x_root - x0, fy + evenement.y_root - y0))

    def coul(self, couleur):
        """Adapte une couleur au thème du système (clair ou sombre)."""
        return COULEURS_SOMBRE.get(couleur, couleur) if self.sombre else couleur

    def actualiser(self):
        self.adresse = adresse_ip()
        self.nom.config(text=surnom() or nom_ordinateur())
        self.ip.config(text=self.adresse)
        self.details.config(text="Nom de l'ordinateur : {}\nNom réseau : {}\nSystème : {}\nCompte : {}".format(
            nom_ordinateur(), nom_reseau(), systeme(), compte()))
        self.message.config(text="")
        self.actualiser_ssh()

    def actualiser_ssh(self):
        pilotable, raison = ssh_pilotable()
        ouvert = ssh_ouvert()
        self.var_ouvert.set(ouvert)
        en_cours = self.occupe
        etat_cases = "normal" if pilotable and not en_cours else "disabled"
        self.case_ouvert.config(state=etat_cases)
        self.case_auto.config(state=etat_cases if not ouvert else "disabled")
        self.menu_delai.config(state=etat_cases if not ouvert else "disabled")
        echeance = lire_echeance()
        if not ouvert and echeance:
            ecrire_echeance(0)
            echeance = 0
        if not pilotable:
            texte, couleur = raison + ("" if not ouvert else "\nAttention : un serveur SSH est pourtant ouvert."), "#666666"
        elif ouvert and echeance and echeance > time.time():
            texte = "Ouvert. Fermeture automatique prévue à {}.".format(time.strftime("%H:%M", time.localtime(echeance)))
            couleur = "#c55a11"
        elif ouvert and echeance:
            texte, couleur = "Ouvert : la fermeture automatique n'a pas eu lieu (redémarrage ?).\nDécochez « Accès ouvert » pour fermer.", "#c00000"
        elif ouvert:
            texte, couleur = "Ouvert, sans fermeture automatique. Pensez à le refermer.", "#c00000"
        else:
            texte, couleur = "Fermé : aucune connexion à distance possible.", "#2e7d32"
        self.etat_ssh.config(text=texte, fg=self.coul(couleur))

    def basculer(self):
        ouvrir = self.var_ouvert.get()
        secondes = 0
        if ouvrir and self.var_auto.get():
            secondes = int(self.var_delai.get().split()[0]) * 3600
        self.secondes = secondes
        self.ouverture = ouvrir
        self.etat_ssh.config(text="Le système vous demande le mot de passe administrateur…", fg=self.coul("#333333"))
        self.message.config(text="")
        self.case_ouvert.config(state="disabled")
        self.occupe = True
        self.essais = 0
        # Court délai : juste après le clic, la souris peut être encore retenue et le
        # bureau (GNOME sous X11) annule alors la demande de mot de passe.
        self.racine.after(DELAI_DEMANDE, self.demander)

    def demander(self):
        self.essais += 1
        self.debut = time.monotonic()
        try:
            self.action = lancer_admin(commande_ssh(self.ouverture, self.secondes))
        except OSError as erreur:
            self.action = None
            self.occupe = False
            self.message.config(text="Impossible de lancer la commande : {}".format(erreur), fg=self.coul("#c00000"))
            self.actualiser_ssh()
            return
        self.racine.after(300, self.suivre_action)

    def suivre_action(self):
        if self.action.poll() is None:
            self.racine.after(300, self.suivre_action)
            return
        code = self.action.returncode
        erreurs = self.action.communicate()[1] or ""
        self.action = None
        refusee = fenetre_refusee(code, time.monotonic() - self.debut)
        if refusee and self.essais < ESSAIS_DEMANDE:
            self.racine.after(DELAI_DEMANDE * 2, self.demander)
            return
        self.occupe = False
        if code == 0:
            ecrire_echeance(time.time() + self.secondes if self.ouverture and self.secondes else 0)
            self.message.config(text="Accès à distance {}.".format("ouvert" if self.ouverture else "fermé"), fg=self.coul("#2e7d32"))
        else:
            self.message.config(text=raison_echec(code, erreurs, refusee), fg=self.coul("#c00000"))
        self.racine.after(1500, self.actualiser_ssh)

    def copier(self):
        self.racine.clipboard_clear()
        self.racine.clipboard_append(self.adresse)
        self.message.config(text="Adresse copiée dans le presse-papiers.", fg=self.coul("#2e7d32"))


def main():
    if "--texte" in sys.argv:
        print("Surnom :", surnom() or "(aucun)")
        print("Nom :", nom_ordinateur())
        print("Adresse IP :", adresse_ip())
        print("Nom réseau :", nom_reseau())
        print("Système :", systeme())
        print("Compte :", compte())
        pilotable, raison = ssh_pilotable()
        print("Accès SSH :", "ouvert" if ssh_ouvert() else "fermé", "" if pilotable else "(" + raison + ")")
        return
    if tk is None:
        print("Tkinter est introuvable. Debian/Ubuntu : sudo apt install python3-tk ; "
              "Fedora : sudo dnf install python3-tkinter. (Le mode --texte fonctionne sans.)")
        sys.exit(1)
    racine = tk.Tk(className="quisuisje")
    Fenetre(racine)
    racine.lift()
    racine.attributes("-topmost", True)
    racine.after(300, lambda: racine.attributes("-topmost", False))
    racine.mainloop()


if __name__ == "__main__":
    main()
