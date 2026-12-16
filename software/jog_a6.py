"""Pilotage au clavier du variateur StepperOnline A6-200RS (Modbus RTU).

    python jog_a6.py scan                 cherche le variateur (lecture seule)
    python jog_a6.py info  --port COM12   lit mode, position, vitesse, défaut (lecture seule)
    python jog_a6.py jog   --port COM12   pilotage aux flèches

Dans le mode jog :
    flèche gauche / droite   avance tant que la touche est enfoncée
    flèche haut / bas        vitesse + / -
    Espace                   arrêt et moteur hors tension (puis Entrée pour réarmer)
    Échap ou Q               quitter

Le script coupe l'enregistrement en mémoire permanente des écritures faites par
l'USB (C0A.0D = 0) : ses réglages disparaissent à la coupure d'alimentation.

Registres tirés de la table de paramètres du logiciel StepperOnline (adresse = numéro
du paramètre, C03.21 -> 0x0321). Dépendance : pyserial.
"""
import argparse
import ctypes
import struct
import sys
import threading
import time

import serial
import serial.tools.list_ports

# --- registres du variateur A6 (numéro de paramètre lu comme adresse hexadécimale) ---
C00_00_MODE = 0x0000          # 0 = position, 1 = vitesse
C00_02_PPR = 0x0002           # impulsions par tour
C00_05_RIGIDITE = 0x0005      # niveau de rigidité des boucles (12 d'usine ; instable à 24 sur ce banc)
C03_20_SRC_VITESSE = 0x0320   # 0 = consigne numérique C03.21, prise en compte en marche
C03_21_VITESSE = 0x0321       # tr/min, signé
C03_22_ACCEL = 0x0322         # ms, 32 bits
C03_24_DECEL = 0x0324         # ms, 32 bits
C04_11_ENABLE = 0x0411        # logique de l'entrée DI5 (« servo on ») : 1 = moteur sous tension
C0A_0D_STOCKAGE_USB = 0x0A0D  # 1 = chaque écriture par l'USB va en mémoire permanente
MON_VITESSE = 0x4001          # tr/min, 16 bits signé
MON_COUPLE = 0x4003           # 0,1 % du couple nominal, 16 bits signé
MON_POSITION = 0x4016         # impulsions, 2 registres
U41_01_DEFAUT = 0x4101        # code de défaut

PAS_VIS_MM = 10.0             # module LK60-40DL10S3-210 : 10 mm par tour


def crc16(data: bytes) -> bytes:
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return struct.pack("<H", crc)


class ModbusError(Exception):
    pass


class A6:
    def __init__(self, port, baud=115200, esclave=1, timeout=0.2):
        self.ser = serial.Serial(port, baud, bytesize=8, parity="N", stopbits=1, timeout=timeout)
        self.esclave = esclave
        self.verrou = threading.Lock()   # la fermeture de la fenêtre parle au variateur depuis un autre fil

    def close(self):
        self.ser.close()

    def _echange(self, pdu: bytes, n_reponse: int) -> bytes:
        trame = bytes([self.esclave]) + pdu
        with self.verrou:                # une seule trame à la fois sur la ligne
            self.ser.reset_input_buffer()
            self.ser.write(trame + crc16(trame))
            rep = self.ser.read(5)
            if len(rep) < 5:
                raise ModbusError("pas de réponse du variateur")
            if rep[1] & 0x80:
                raise ModbusError(f"le variateur refuse la requête (code {rep[2]})")
            rep += self.ser.read(n_reponse - 5)
        if len(rep) < n_reponse or crc16(rep[:-2]) != rep[-2:]:
            raise ModbusError("réponse incomplète ou CRC faux")
        return rep

    def lire(self, adresse, n=1):
        rep = self._echange(struct.pack(">BHH", 0x03, adresse, n), 5 + 2 * n)
        return list(struct.unpack(f">{n}H", rep[3:3 + 2 * n]))

    def lire32(self, adresse):
        bas, haut = self.lire(adresse, 2)      # mot de poids faible en premier (vérifié sur le variateur)
        v = (haut << 16) | bas
        return v - (1 << 32) if v & 0x80000000 else v

    def lire16s(self, adresse):
        v = self.lire(adresse)[0]
        return v - (1 << 16) if v & 0x8000 else v

    def ecrire(self, adresse, valeur):
        self._echange(struct.pack(">BHH", 0x06, adresse, valeur & 0xFFFF), 8)

    def ecrire32(self, adresse, valeur):
        self._echange(struct.pack(">BHHBHH", 0x10, adresse, 2, 4, valeur & 0xFFFF, (valeur >> 16) & 0xFFFF), 8)


# ---------------------------------------------------------------- scan / info

def cmd_scan(args):
    ports = list(serial.tools.list_ports.comports())
    if not ports:
        print("Aucun port série. Brancher le câble USB-C (prise CN6 sur le dessus du variateur).")
        return 1
    trouve = False
    for p in ports:
        for baud in (115200, 57600, 38400, 19200, 9600):
            try:
                a6 = A6(p.device, baud, args.esclave)
            except serial.SerialException as e:
                print(f"{p.device} : impossible à ouvrir ({e})")
                break
            try:
                mode = a6.lire(C00_00_MODE)[0]
                print(f"{p.device} à {baud} bauds : variateur trouvé (C00.00 = {mode})  [{p.description}]")
                trouve = True
                break
            except ModbusError:
                pass
            finally:
                a6.close()
        else:
            print(f"{p.device} : aucune réponse Modbus  [{p.description}]")
    return 0 if trouve else 1


def afficher_info(a6):
    for nom, f in (
        ("C00.00 mode (0 position, 1 vitesse)", lambda: a6.lire(C00_00_MODE)[0]),
        ("C00.02 impulsions par tour", lambda: a6.lire32(C00_02_PPR)),
        ("C04.11 moteur sous tension", lambda: a6.lire(C04_11_ENABLE)[0]),
        ("C00.05 rigidité", lambda: a6.lire(C00_05_RIGIDITE)[0]),
        ("C0A.0D écritures USB en mémoire", lambda: a6.lire(C0A_0D_STOCKAGE_USB)[0]),
        ("vitesse (tr/min)", lambda: a6.lire16s(MON_VITESSE)),
        ("position (impulsions)", lambda: a6.lire32(MON_POSITION)),
        ("couple (0,1 %)", lambda: a6.lire16s(MON_COUPLE)),
        ("U41.01 code de défaut", lambda: a6.lire(U41_01_DEFAUT)[0]),
    ):
        try:
            print(f"  {nom:38s} {f()}")
        except ModbusError as e:
            print(f"  {nom:38s} illisible : {e}")


def cmd_info(args):
    a6 = A6(args.port, args.baud, args.esclave)
    try:
        afficher_info(a6)
    finally:
        a6.close()
    return 0


# ------------------------------------------------------------------------ jog

user32 = ctypes.windll.user32 if sys.platform == "win32" else None
VK = {"gauche": 0x25, "haut": 0x26, "droite": 0x27, "bas": 0x28,
      "espace": 0x20, "echap": 0x1B, "q": 0x51, "entree": 0x0D}


def touche(nom):
    return bool(user32.GetAsyncKeyState(VK[nom]) & 0x8000)


def cmd_jog(args):
    if user32 is None:
        print("Le mode jog lit le clavier par Windows : à lancer sous Windows.")
        return 1
    fenetre = user32.GetForegroundWindow()   # les touches ne comptent que dans cette fenêtre
    a6 = A6(args.port, args.baud, args.esclave)
    print("État avant de commencer :")
    afficher_info(a6)

    mode_avant = a6.lire(C00_00_MODE)[0]
    vitesse = args.vitesse
    sens = -1 if args.inverser else 1
    course = 0.0          # mm parcourus depuis le lancement, d'après la position du variateur
    ppr = a6.lire32(C00_02_PPR)
    pos0 = pos = a6.lire32(MON_POSITION)
    reel = 0
    arme = False
    ferme = False
    limite = {1: args.course if args.course_droite is None else args.course_droite,
              -1: args.course if args.course_gauche is None else args.course_gauche}

    def journal(texte):
        with open("jog_a6.log", "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%H:%M:%S')} {texte}\n")

    def consigne(tr_min):
        a6.ecrire(C03_21_VITESSE, int(tr_min))

    def desarmer():
        nonlocal arme
        for _ in range(3):                    # on insiste : c'est l'arrêt
            try:
                a6.ecrire(C04_11_ENABLE, 0)
                a6.ecrire(C03_21_VITESSE, 0)
                arme = False
                journal("moteur coupé")
                return
            except (ModbusError, serial.SerialException) as e:
                journal(f"coupure ratée : {e}")
                time.sleep(0.05)
        print("\n!! Le variateur ne répond plus : COUPER L'ALIMENTATION.")

    def armer():
        nonlocal arme
        a6.ecrire(C04_11_ENABLE, 0)
        a6.ecrire(C0A_0D_STOCKAGE_USB, 0)     # rien en mémoire permanente
        a6.ecrire(C00_00_MODE, 1)             # mode vitesse
        a6.ecrire(C03_20_SRC_VITESSE, 0)      # consigne numérique C03.21
        a6.ecrire32(C03_22_ACCEL, args.rampe)
        a6.ecrire32(C03_24_DECEL, args.rampe)
        a6.ecrire(C00_05_RIGIDITE, args.rigidite)
        consigne(0)
        a6.ecrire(C04_11_ENABLE, 1)
        arme = True
        journal("moteur sous tension")

    print(f"\nVitesse {vitesse} tr/min = {vitesse / 60 * PAS_VIS_MM:.1f} mm/s, "
          + "butées logicielles depuis le point de départ : "
          + ", ".join(f"{nom} {f'{l:g} mm' if l > 0 else 'AUCUNE'}"
                      for nom, l in (("gauche", limite[-1]), ("droite", limite[1]))) + ".")
    print("Flèches gauche/droite : avancer. Haut/bas : vitesse. Espace : arrêt. Échap : quitter.")
    input("Chariot dégagé, main sur l'interrupteur ? Entrée pour mettre le moteur sous tension... ")
    fenetre = user32.GetForegroundWindow()   # la fenêtre où Entrée vient d'être tapé

    # fermer la fenêtre par la croix doit aussi couper le moteur
    @ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_uint)
    def a_la_fermeture(evenement):
        nonlocal ferme
        journal(f"fermeture de la fenêtre (événement {evenement})")
        ferme = True                          # la boucle n'écrit plus rien et sort
        desarmer()
        return 0
    ctypes.windll.kernel32.SetConsoleCtrlHandler(a_la_fermeture, 1)

    try:
        armer()
        en_cours = 0
        t_prec = time.perf_counter()
        ancien = {"haut": False, "bas": False}
        while True:
            time.sleep(0.02)
            t = time.perf_counter()
            dt, t_prec = t - t_prec, t
            try:
                pos = a6.lire32(MON_POSITION)
                reel = a6.lire16s(MON_VITESSE)
            except ModbusError:
                pass
            course = sens * (pos - pos0) / ppr * PAS_VIS_MM
            actif = user32.GetForegroundWindow() == fenetre

            if ferme or (actif and (touche("echap") or touche("q"))):
                break
            if actif and touche("espace") and arme:
                desarmer()
                print("\nArrêt. Entrée pour réarmer, Échap pour quitter.")
            if not arme:
                if actif and touche("entree"):
                    armer()
                continue

            for nom, pas in (("haut", 1), ("bas", -1)):
                appui = actif and touche(nom)
                if appui and not ancien[nom]:
                    vitesse = max(1, min(args.vitesse_max, vitesse + pas * max(1, vitesse // 5)))
                    if en_cours:
                        consigne(sens * en_cours * vitesse)
                ancien[nom] = appui

            voulu = 0
            if actif:
                voulu = touche("droite") - touche("gauche")
            # butée logicielle, propre à chaque sens : une fois atteinte, on ne peut que revenir
            butee = voulu != 0 and limite[voulu] > 0 and voulu * course >= limite[voulu]
            if butee:
                voulu = 0
            if voulu != en_cours:
                consigne(sens * voulu * vitesse)
                en_cours = voulu
                journal(f"consigne {sens * voulu * vitesse} tr/min, course {course:+.1f} mm")

            fleche = {1: "->", -1: "<-", 0: "  "}[en_cours]
            if not actif:
                fleche = "(cliquer dans cette fenêtre)"
            elif butee:
                fleche = "BUTÉE logicielle, repartir dans l'autre sens"
            print(f"\r {fleche} {vitesse:4d} tr/min  {vitesse / 60 * PAS_VIS_MM:6.1f} mm/s  "
                  f"course {course:+7.1f} mm  réel {reel} tr/min  position {pos}        ", end="", flush=True)
    except (ModbusError, serial.SerialException) as e:
        journal(f"communication perdue : {e}")
        print(f"\nCommunication perdue : {e}")
    except KeyboardInterrupt:
        pass
    finally:
        desarmer()
        try:
            a6.ecrire(C00_00_MODE, mode_avant)
        except (ModbusError, serial.SerialException):
            pass
        a6.close()
        print("\nMoteur hors tension.")
    return 0


def main():
    p = argparse.ArgumentParser(description="Pilotage au clavier du variateur A6-200RS")
    p.add_argument("commande", choices=["scan", "info", "jog"])
    p.add_argument("--port", default="COM12")
    p.add_argument("--baud", type=int, default=115200)
    p.add_argument("--esclave", type=int, default=1)
    p.add_argument("--vitesse", type=int, default=30, help="tr/min au départ (30 = 5 mm/s)")
    p.add_argument("--vitesse-max", type=int, default=300, help="plafond en tr/min (300 = 50 mm/s)")
    p.add_argument("--course", type=float, default=20.0, help="course autorisée de chaque côté, en mm ; 0 = sans limite")
    p.add_argument("--course-gauche", type=float, help="course autorisée vers la gauche, en mm (sinon --course)")
    p.add_argument("--course-droite", type=float, help="course autorisée vers la droite, en mm (sinon --course)")
    p.add_argument("--rampe", type=int, default=100, help="accélération et décélération, en ms")
    p.add_argument("--rigidite", type=int, default=20, choices=range(8, 23), metavar="8..22",
                   help="rigidité des boucles : plus haut = plus de couple à basse vitesse, trop haut = vibrations")
    p.add_argument("--inverser", action="store_true", help="inverse gauche et droite")
    args = p.parse_args()
    return {"scan": cmd_scan, "info": cmd_info, "jog": cmd_jog}[args.commande](args)


if __name__ == "__main__":
    sys.exit(main())
