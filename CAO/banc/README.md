# Banc complet — mors sur chariot et mors sur cellule

<p align="center">
  <img alt="Assemblage du banc : module LK60, moteur, variateur, cellule et les deux mors" width="85%" src="images/vue_ensemble.png">
  <br><sub>En couleur, les pièces conçues pour le banc. En gris, les modèles des fabricants.</sub>
</p>

## État

Version de travail, exportée de SolidWorks 2027 au format STEP AP203 (unités en millimètres). L'assemblage place le module linéaire à plat, le moteur au bout du module et le variateur debout à côté. Il y a deux mors face à face : un mors sur le chariot, et un mors accroché à la cellule de force, elle-même fixée en bout de module par un support.

Aucun matériau, effort admissible ou essai n'est encore défini pour ces pièces.

## Fichiers

| Fichier STEP | Pièce SolidWorks d'origine | Dimensions hors tout (mm) | Rôle dans l'assemblage |
| --- | --- | --- | --- |
| `STEP/Mors_chariot_base.step` | `pcs 2.SLDPRT` | 86 × 54 × 10 | Plaque fixée sur le chariot (2 lamages vers le chariot, 4 trous pour la plaque de serrage) |
| `STEP/Mors_chariot_plaque.step` | `Pièce3.SLDPRT` | 86 × 54 × 10 | Plaque de serrage posée sur la précédente (4 trous lamés) |
| `STEP/Support_cellule.step` | `Pièce4.SLDPRT` | 97 × 65 × 10 | Support fixé en bout de module ; porte la cellule de force |
| `STEP/Mors_cellule_base.step` | `Pièce5.SLDPRT` | 75 × 50 × 18,2 | Partie du mors fixée à l'autre extrémité de la cellule |
| `STEP/Mors_cellule_plaque.step` | `Pièce6.SLDPRT` | 75 × 50 × 10 | Plaque de serrage du mors côté cellule |
| `STEP/Assemblage_banc.step` | `truc.SLDASM` | 478 × 207 × 188 (ensemble) | Assemblage complet, avec les modèles des fabricants |

`Assemblage_banc.step` contient les modèles fournis par les fabricants du module linéaire `LK60-40DL10S3-210`, du servomoteur `A6M40-100L2A1-M17`, du variateur `A6-200RS` et de la cellule de force CK P1. Ces modèles restent soumis aux conditions de leurs fabricants (voir la section *License* du README principal).
