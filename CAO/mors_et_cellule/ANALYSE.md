# Mors et support de cellule — état de conception

## État et limites

Version de travail pour une machine de traction de silicone. Les solides STEP sont en millimètres et peuvent être importés dans Fusion. Le modèle d'ensemble inclut le profilé LK60, la cellule et les mors. Le moteur, le variateur, les inserts et la visserie du côté cellule ne sont pas représentés dans cet ensemble.

La capacité de la cellule, son sens de charge utilisable, l'effort maximal de traction et le matériau réel des fixations ne sont pas établis. La résistance et la précision de la machine ne sont pas validées. Le modèle ne constitue pas un dossier de fabrication validé.

## Analyse des pièces

- Le mors mobile accepte un échantillon de 100 mm de large avec 104 mm entre les tiges de serrage M6. Les deux plaques mesurent 130 × 52 × 10 mm. Les arêtes extérieures ont un rayon de 1 mm et les bords des trous exposés de la plaque inférieure un rayon de 0,3 mm. La répartition de pression sur cette largeur avec deux vis et la tenue du silicone sans glissement restent à vérifier.
- Les deux vis M6 × 18 sont prévues pour des inserts chauffants Ruthex RX-M6 × 6,8 dans la plaque inférieure en PLA. Logements nominaux Ø 8 × 9 mm dans le mors mobile et Ø 8 × 8,5 mm dans le mors côté cellule. L'ouverture représentée est de 1 mm. Les inserts et leurs filetages ne sont pas modélisés. Le diamètre imprimé et la longueur de vis sont à vérifier sur la pièce produite.
- La table mobile s'attache au chariot par quatre vis M5 × 20, avec des passages Ø 5,5 mm sur entraxes 30 × 74 mm. Le modèle du chariot présente quatre trous Ø 4,2 mm. Leur taraudage M5 et leur profondeur utilisable doivent être confirmés sur le chariot.
- L'interface entre le mors mobile et la table utilise quatre logements borgnes Ø 6,4 × 7,8 mm pour inserts chauffants Ruthex RX-M5S × 5,8, sur entraxes 36 × 26 mm. Les vis correspondantes sont des M5 × 12, avec 0,8 mm de jeu nominal au fond du logement. Cette interface remplace les filetages directs dans le PLA et les anciennes vis M5 × 15.
- Le support de cellule est fixé au profilé au moyen de quatre trous Ø 3,4 mm. Ces trous correspondent aux axes des vis de capot du modèle fourni. La capacité de ces vis, leur longueur et la possibilité de les remplacer doivent être confirmées sur le matériel. L'effort dans ce support imprimé et la déformation de son bras sont des points faibles potentiels.
- La cellule est en travers du profilé et la direction de sa flèche est parallèle à la traction. Le mors côté cellule reprend les deux trous modélisés de l'extrémité chargée. Les filetages M4 et M5, le sens de chargement opposé à la flèche et la capacité de la cellule doivent être confirmés avant utilisation.
- La surface de serrage du mors côté cellule est alignée à celle du mors mobile à Z = 22 mm. Les deux plans sont espacés de 1 mm dans l'état représenté. La fixation du mors côté cellule est excentrée par rapport au centre de l'échantillon et peut introduire flexion et torsion. Sa rigidité et l'influence sur la mesure restent à évaluer.
- Le PLA peut fluer sous charge prolongée et sa résistance dépend de l'orientation des couches et des paramètres d'impression. Aucun effort admissible, couple de serrage ou facteur de sécurité n'a été calculé. Aucun essai de glissement, d'arrachement des inserts ou de charge n'a été effectué.

## Contrôles effectués

Les six pièces STEP individuelles sont des solides uniques et valides selon OpenCascade. Les quatre logements M5 sont centrés sur les axes prévus. Les quatre trous Ø 3,4 mm du support sont fermés et traversent les 8 mm de sa paroi. Les intersections calculées entre support et cellule, mors et cellule, support et profilé, mors et profilé, support et mors sont nulles dans la position représentée. Le passage d'un échantillon de 100 × 0,8 mm était validé sur le mors précédent, dont les plaques ont été conservées.

Le contrôle indépendant avec FreeCAD a été tenté mais son processus s'est arrêté avant de produire un rapport. Aucun contrôle de mouvement sur toute la course, analyse structurelle, contrôle d'impression ou calibration n'a été réalisé.

## Fichiers et reconstruction

Le dossier STEP contient les pièces individuelles, le sous-ensemble mobile et l'assemblage de positionnement. Les deux scripts CadQuery ont été conservés comme trace de la construction. Ils utilisent les fichiers STEP d'origine fournis localement et des chemins locaux vers les répertoires outputs, work et Downloads. Leur exécution nécessite CadQuery et l'adaptation de ces chemins à l'environnement. Les sources STEP d'origine du fabricant ne sont pas incluses séparément.

L'assemblage de la machine est un assemblage de positionnement, avec des composants STEP importés sans historique paramétrique Fusion. Les pièces peuvent être modifiées directement dans Fusion après import.

Le dossier images contient des rendus des fichiers STEP du dossier STEP, produits par `source/rendu.py`. Ce script lit directement les fichiers du dépôt ; son en-tête indique les paquets Python nécessaires.
