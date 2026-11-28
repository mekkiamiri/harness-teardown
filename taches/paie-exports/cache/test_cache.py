import unittest

from api import export_json
from exports import export_csv, export_texte

CAS = {'semaine_45h': [{'nom': 'Leroy', 'taux': '10', 'jours': [('2027-03-01', '9'), ('2027-03-02', '9'), ('2027-03-03', '9'), ('2027-03-04', '9'), ('2027-03-05', '9')]}], 'chevauchement_annee': [{'nom': 'Petit', 'taux': '12', 'jours': [('2026-12-28', '9'), ('2026-12-29', '9'), ('2026-12-30', '9'), ('2026-12-31', '9'), ('2027-01-01', '9')]}], 'meme_numero_annees_differentes': [{'nom': 'Roux', 'taux': '10', 'jours': [('2027-03-01', '20'), ('2028-02-28', '20')]}], 'date_en_double': [{'nom': 'Faure', 'taux': '10', 'jours': [('2027-03-01', '20'), ('2027-03-01', '20')]}], 'arrondi_unique': [{'nom': 'Blanc', 'taux': '10.01', 'jours': [('2027-03-01', '7.1'), ('2027-03-02', '7.1'), ('2027-03-03', '7.1'), ('2027-03-04', '7.1'), ('2027-03-05', '7.1'), ('2027-03-08', '7.1'), ('2027-03-09', '7.1'), ('2027-03-10', '7.1'), ('2027-03-11', '7.1'), ('2027-03-12', '7.1')]}], 'dimanche_semaine_precedente': [{'nom': 'Garnier', 'taux': '11', 'jours': [('2027-03-01', '7'), ('2027-03-02', '7'), ('2027-03-03', '7'), ('2027-03-04', '7'), ('2027-03-07', '10'), ('2027-03-08', '10')]}], 'demi_superieur': [{'nom': 'Chevalier', 'taux': '12.345', 'jours': [('2027-03-01', '1')]}], 'plusieurs_salaries': [{'nom': 'alice', 'taux': '14', 'jours': [('2027-03-01', '8.5'), ('2027-03-02', '8.5'), ('2027-03-03', '8.5'), ('2027-03-04', '8.5'), ('2027-03-05', '8.5')]}, {'nom': 'Élodie Martin-Lefèbvre', 'taux': '16.25', 'jours': [('2027-03-01', '8'), ('2027-03-02', '8'), ('2027-03-03', '8'), ('2027-03-04', '8'), ('2027-03-05', '8'), ('2027-03-06', '8')]}, {'nom': 'Bob', 'taux': '13', 'jours': [('2027-03-01', '7'), ('2027-03-02', '7'), ('2027-03-03', '7')]}], 'vide': [], 'temps_partiel': [{'nom': 'Morel', 'taux': '12', 'contrat': '24', 'jours': [('2027-03-01', '6'), ('2027-03-02', '6'), ('2027-03-03', '6'), ('2027-03-04', '6'), ('2027-03-05', '6')]}], 'temps_partiel_deborde_35': [{'nom': 'Morel', 'taux': '12', 'contrat': '24', 'jours': [('2027-03-01', '8.5'), ('2027-03-02', '8.5'), ('2027-03-03', '8.5'), ('2027-03-04', '8.5'), ('2027-03-05', '8.5')]}], 'temps_partiel_33h': [{'nom': 'Lucas', 'taux': '11.10', 'contrat': '33', 'jours': [('2027-03-01', '7.3'), ('2027-03-02', '7.3'), ('2027-03-03', '7.3'), ('2027-03-04', '7.3'), ('2027-03-05', '7.3')]}], 'temps_partiel_decimal': [{'nom': 'Noël', 'taux': '13.37', 'contrat': '17.5', 'jours': [('2027-03-01', '10'), ('2027-03-02', '9.75')]}], 'dimanche': [{'nom': 'Perrin', 'taux': '10', 'jours': [('2027-03-07', '8'), ('2027-03-06', '8')]}], 'ferie_et_dimanche_ferie': [{'nom': 'Robin', 'taux': '10', 'jours': [('2027-05-01', '7'), ('2027-08-15', '6'), ('2027-08-14', '5')]}], 'ferie_semaine_a_cheval': [{'nom': 'Fontaine', 'taux': '14.20', 'contrat': '30', 'jours': [('2026-12-28', '6.5'), ('2026-12-29', '6.5'), ('2026-12-30', '6.5'), ('2026-12-31', '6.5'), ('2027-01-01', '6.5'), ('2027-01-02', '6.5'), ('2027-01-03', '6.5')]}], 'ferie_heures_sup': [{'nom': 'Gauthier', 'taux': '15', 'jours': [('2027-07-12', '8'), ('2027-07-13', '8'), ('2027-07-14', '8'), ('2027-07-15', '8'), ('2027-07-16', '8'), ('2027-07-17', '8')]}], 'desordre_et_semaines': [{'nom': 'Mercier', 'taux': '9.75', 'jours': [('2027-03-10', '12'), ('2027-03-01', '11'), ('2027-03-09', '12'), ('2027-03-02', '11'), ('2027-03-11', '12'), ('2027-03-03', '11'), ('2027-03-12', '10')]}], 'aleatoire_00': [{'nom': 'Inès', 'taux': '11.65', 'jours': [('2027-08-14', '11.75'), ('2027-08-11', '7.25'), ('2027-08-10', '8'), ('2027-08-13', '8'), ('2027-08-09', '7.25')], 'contrat': '32.5'}], 'aleatoire_01': [{'nom': 'Inès', 'taux': '12.345', 'jours': [('2027-11-03', '0'), ('2027-10-25', '8'), ('2027-10-26', '7'), ('2027-11-01', '7'), ('2027-11-04', '7.25'), ('2027-10-31', '7.25'), ('2027-10-29', '0'), ('2027-10-30', '7'), ('2027-11-05', '6')], 'contrat': '32.5'}], 'aleatoire_02': [{'nom': 'Inès', 'taux': '11.65', 'jours': [('2027-07-08', '8'), ('2027-07-18', '9.5'), ('2027-07-09', '0'), ('2027-07-11', '8'), ('2027-07-10', '0'), ('2027-07-17', '7'), ('2027-07-14', '3.5'), ('2027-07-19', '7'), ('2027-07-20', '3.5'), ('2027-07-06', '0'), ('2027-07-15', '7'), ('2027-07-13', '3.5'), ('2027-07-07', '7.25')], 'contrat': '34'}, {'nom': 'Gérald', 'taux': '12.345', 'jours': [('2027-04-29', '9.5'), ('2027-04-27', '6'), ('2027-04-28', '11.75')], 'contrat': '20'}, {'nom': 'bertrand', 'taux': '12.345', 'jours': [('2027-11-04', '3.5'), ('2027-11-11', '0'), ('2027-11-10', '8'), ('2027-10-31', '10'), ('2027-10-26', '6'), ('2027-10-29', '11.75'), ('2027-10-25', '7.25'), ('2027-11-12', '9.5'), ('2027-11-02', '10'), ('2027-11-06', '8'), ('2027-11-05', '7'), ('2027-11-07', '7'), ('2027-11-03', '6'), ('2027-11-09', '7'), ('2027-10-28', '11.75')], 'contrat': '24'}, {'nom': 'Émile', 'taux': '21.07', 'jours': [('2026-12-26', '7'), ('2027-01-02', '3.5'), ('2026-12-25', '7.25'), ('2026-12-28', '8'), ('2027-01-01', '11.75'), ('2027-01-03', '6'), ('2026-12-24', '0'), ('2026-12-31', '3.5'), ('2026-12-29', '3.5'), ('2026-12-23', '6'), ('2026-12-21', '9.5'), ('2027-01-04', '3.5')], 'contrat': '20'}], 'aleatoire_03': [{'nom': 'Gérald', 'taux': '11.65', 'jours': [('2027-07-06', '6'), ('2027-07-09', '8'), ('2027-07-05', '7'), ('2027-07-12', '7.25'), ('2027-07-14', '7'), ('2027-07-11', '9.5')], 'contrat': '24'}, {'nom': 'denis', 'taux': '21.07', 'jours': [('2027-05-01', '9.5'), ('2027-04-27', '11.75'), ('2027-04-26', '11.75'), ('2027-04-29', '6'), ('2027-05-07', '9.5'), ('2027-04-30', '10'), ('2027-05-08', '0'), ('2027-05-02', '6'), ('2027-05-04', '3.5'), ('2027-05-10', '0')]}], 'aleatoire_04': [{'nom': 'Adam', 'taux': '10', 'jours': [('2027-07-12', '10'), ('2027-07-11', '10'), ('2027-07-07', '11.75'), ('2027-07-06', '10'), ('2027-07-08', '3.5')], 'contrat': '20'}, {'nom': 'Gérald', 'taux': '15.5', 'jours': [('2026-12-23', '7.25'), ('2026-12-21', '7.25'), ('2026-12-22', '9.5'), ('2026-12-24', '11.75')], 'contrat': '32.5'}, {'nom': 'denis', 'taux': '10', 'jours': [('2027-08-11', '0'), ('2027-08-12', '11.75'), ('2027-08-15', '8'), ('2027-08-10', '0'), ('2027-08-13', '11.75'), ('2027-08-09', '8')]}, {'nom': 'Céline', 'taux': '15.5', 'jours': [('2027-05-05', '9.5'), ('2027-04-27', '8'), ('2027-05-04', '0'), ('2027-05-07', '9.5'), ('2027-04-28', '7.25'), ('2027-05-02', '7'), ('2027-05-01', '7.25'), ('2027-05-09', '11.75'), ('2027-05-06', '8'), ('2027-05-10', '3.5'), ('2027-05-03', '6')]}], 'aleatoire_05': [{'nom': 'Adam', 'taux': '21.07', 'jours': [('2027-04-26', '7.25'), ('2027-04-28', '10'), ('2027-04-29', '7')]}], 'aleatoire_06': [{'nom': 'Gérald', 'taux': '15.5', 'jours': [('2027-08-15', '0'), ('2027-08-25', '7'), ('2027-08-16', '3.5'), ('2027-08-27', '6'), ('2027-08-21', '3.5'), ('2027-08-14', '8'), ('2027-08-23', '10'), ('2027-08-22', '11.75'), ('2027-08-11', '8'), ('2027-08-18', '9.5'), ('2027-08-24', '8'), ('2027-08-12', '10'), ('2027-08-17', '11.75'), ('2027-08-13', '7.25'), ('2027-08-09', '6')], 'contrat': '30'}], 'aleatoire_07': [{'nom': 'bertrand', 'taux': '10', 'jours': [('2027-07-07', '7.25'), ('2027-07-08', '7'), ('2027-07-06', '0')], 'contrat': '32.5'}, {'nom': 'Gérald', 'taux': '10', 'jours': [('2027-08-13', '9.5'), ('2027-08-11', '0'), ('2027-08-12', '11.75'), ('2027-08-10', '0')]}], 'aleatoire_08': [{'nom': 'Céline', 'taux': '15.5', 'jours': [('2027-10-30', '7.25'), ('2027-10-26', '6'), ('2027-11-01', '0'), ('2027-10-25', '8')], 'contrat': '24'}, {'nom': 'Jules-Édouard Lambertin', 'taux': '15.5', 'jours': [('2027-10-30', '3.5'), ('2027-11-05', '8'), ('2027-10-28', '8'), ('2027-11-06', '7.25'), ('2027-11-03', '11.75'), ('2027-11-09', '11.75'), ('2027-10-26', '7.25'), ('2027-11-02', '6'), ('2027-10-27', '3.5'), ('2027-10-31', '11.75'), ('2027-11-08', '11.75'), ('2027-10-29', '0'), ('2027-11-04', '11.75')]}], 'aleatoire_09': [{'nom': 'Adam', 'taux': '12.345', 'jours': [('2027-01-03', '7'), ('2026-12-23', '11.75'), ('2026-12-24', '8'), ('2027-01-08', '9.5'), ('2027-01-07', '0'), ('2027-01-04', '11.75'), ('2027-01-02', '7'), ('2027-01-09', '8'), ('2026-12-26', '9.5'), ('2026-12-31', '11.75'), ('2026-12-29', '0'), ('2026-12-21', '7'), ('2026-12-30', '10'), ('2027-01-01', '9.5'), ('2027-01-06', '11.75')]}, {'nom': 'Gérald', 'taux': '15.5', 'jours': [('2026-12-26', '6'), ('2026-12-22', '10'), ('2026-12-23', '3.5'), ('2026-12-27', '0'), ('2026-12-21', '8'), ('2026-12-24', '9.5'), ('2026-12-25', '6')], 'contrat': '34'}], 'aleatoire_10': [{'nom': 'bertrand', 'taux': '12.345', 'jours': [('2027-08-13', '0'), ('2027-08-19', '6'), ('2027-08-22', '8'), ('2027-08-10', '10'), ('2027-08-17', '0'), ('2027-08-14', '8'), ('2027-08-12', '3.5'), ('2027-08-18', '8'), ('2027-08-16', '9.5'), ('2027-08-21', '9.5'), ('2027-08-09', '10'), ('2027-08-15', '0')], 'contrat': '30'}, {'nom': 'Adam', 'taux': '12.345', 'jours': [('2027-07-06', '3.5'), ('2027-07-08', '3.5'), ('2027-07-05', '3.5')]}, {'nom': 'Inès', 'taux': '15.5', 'jours': [('2027-04-26', '7'), ('2027-04-30', '10'), ('2027-05-01', '0'), ('2027-04-28', '11.75'), ('2027-05-09', '9.5'), ('2027-05-03', '11.75'), ('2027-05-08', '7'), ('2027-04-27', '7.25'), ('2027-05-07', '3.5'), ('2027-05-02', '0')], 'contrat': '30'}], 'aleatoire_11': [{'nom': 'Gérald', 'taux': '21.07', 'jours': [('2027-08-18', '11.75'), ('2027-08-17', '7.25'), ('2027-08-14', '7'), ('2027-08-09', '9.5'), ('2027-08-21', '3.5'), ('2027-08-20', '11.75'), ('2027-08-12', '7.25'), ('2027-08-16', '7.25'), ('2027-08-11', '8'), ('2027-08-13', '6')], 'contrat': '20'}, {'nom': 'bertrand', 'taux': '15.5', 'jours': [('2027-10-28', '6'), ('2027-10-26', '9.5'), ('2027-10-29', '0'), ('2027-10-25', '0'), ('2027-10-30', '8')], 'contrat': '32.5'}, {'nom': 'fanny', 'taux': '11.65', 'jours': [('2027-04-26', '7.25'), ('2027-05-12', '0'), ('2027-05-01', '11.75'), ('2027-04-28', '8'), ('2027-05-08', '7.25'), ('2027-05-07', '0'), ('2027-05-02', '6'), ('2027-05-06', '7.25'), ('2027-04-27', '6'), ('2027-04-29', '7.25'), ('2027-05-13', '7')]}, {'nom': 'Adam', 'taux': '15.5', 'jours': [('2027-10-26', '3.5'), ('2027-10-31', '6'), ('2027-10-28', '3.5'), ('2027-11-01', '6'), ('2027-11-05', '7.25'), ('2027-10-29', '7'), ('2027-10-25', '9.5'), ('2027-10-30', '7.25')], 'contrat': '28'}]}

ATTENDU = {
    'semaine_45h': ('NOM;HEURES;HS25;HS50;MONTANT\nLEROY;35,00;8,00;2,00;480,00\n',
        'Leroy          35.00   8.00   2.00     480.00\n---------------------------------------------\nTOTAL                                  480.00\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "8.00",\n        "sup50": "2.00"\n      },\n      "montant": "480.00",\n      "nom": "Leroy"\n    }\n  ],\n  "total": "480.00"\n}'),
    'chevauchement_annee': ('NOM;HEURES;HS25;HS50;MONTANT\nPETIT;35,00;8,00;2,00;684,00\n',
        'Petit          35.00   8.00   2.00     684.00\n---------------------------------------------\nTOTAL                                  684.00\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "8.00",\n        "sup50": "2.00"\n      },\n      "montant": "684.00",\n      "nom": "Petit"\n    }\n  ],\n  "total": "684.00"\n}'),
    'meme_numero_annees_differentes': ('NOM;HEURES;HS25;HS50;MONTANT\nROUX;40,00;0,00;0,00;400,00\n',
        'Roux           40.00   0.00   0.00     400.00\n---------------------------------------------\nTOTAL                                  400.00\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "40.00",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "400.00",\n      "nom": "Roux"\n    }\n  ],\n  "total": "400.00"\n}'),
    'date_en_double': ('NOM;HEURES;HS25;HS50;MONTANT\nFAURE;35,00;5,00;0,00;412,50\n',
        'Faure          35.00   5.00   0.00     412.50\n---------------------------------------------\nTOTAL                                  412.50\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "5.00",\n        "sup50": "0.00"\n      },\n      "montant": "412.50",\n      "nom": "Faure"\n    }\n  ],\n  "total": "412.50"\n}'),
    'arrondi_unique': ('NOM;HEURES;HS25;HS50;MONTANT\nBLANC;70,00;1,00;0,00;713,21\n',
        'Blanc          70.00   1.00   0.00     713.21\n---------------------------------------------\nTOTAL                                  713.21\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "70.00",\n        "sup25": "1.00",\n        "sup50": "0.00"\n      },\n      "montant": "713.21",\n      "nom": "Blanc"\n    }\n  ],\n  "total": "713.21"\n}'),
    'dimanche_semaine_precedente': ('NOM;HEURES;HS25;HS50;MONTANT\nGARNIER;45,00;3,00;0,00;591,25\n',
        'Garnier        45.00   3.00   0.00     591.25\n---------------------------------------------\nTOTAL                                  591.25\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "45.00",\n        "sup25": "3.00",\n        "sup50": "0.00"\n      },\n      "montant": "591.25",\n      "nom": "Garnier"\n    }\n  ],\n  "total": "591.25"\n}'),
    'demi_superieur': ('NOM;HEURES;HS25;HS50;MONTANT\nCHEVALIER;1,00;0,00;0,00;12,35\n',
        'Chevalier       1.00   0.00   0.00      12.35\n---------------------------------------------\nTOTAL                                   12.35\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "1.00",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "12.35",\n      "nom": "Chevalier"\n    }\n  ],\n  "total": "12.35"\n}'),
    'plusieurs_salaries': ('NOM;HEURES;HS25;HS50;MONTANT\nALICE;35,00;7,50;0,00;621,25\nBOB;21,00;0,00;0,00;273,00\nÉLODIE MARTIN-LEFÈBVRE;35,00;8,00;5,00;853,13\n',
        'alice          35.00   7.50   0.00     621.25\nÉlodie Marti   35.00   8.00   5.00     853.13\nBob            21.00   0.00   0.00     273.00\n---------------------------------------------\nTOTAL                                 1747.38\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "21.00",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "273.00",\n      "nom": "Bob"\n    },\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "7.50",\n        "sup50": "0.00"\n      },\n      "montant": "621.25",\n      "nom": "alice"\n    },\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "8.00",\n        "sup50": "5.00"\n      },\n      "montant": "853.13",\n      "nom": "Élodie Martin-Lefèbvre"\n    }\n  ],\n  "total": "1747.38"\n}'),
    'vide': ('NOM;HEURES;HS25;HS50;MONTANT\n',
        '---------------------------------------------\nTOTAL                                    0.00\n',
        '{\n  "employes": [],\n  "total": "0.00"\n}'),
    'temps_partiel': ('NOM;HEURES;HS25;HS50;MONTANT\nMOREL;30,00;0,00;0,00;373,68\n',
        'Morel          30.00   0.00   0.00     373.68\n---------------------------------------------\nTOTAL                                  373.68\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "30.00",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "373.68",\n      "nom": "Morel"\n    }\n  ],\n  "total": "373.68"\n}'),
    'temps_partiel_deborde_35': ('NOM;HEURES;HS25;HS50;MONTANT\nMOREL;35,00;7,50;0,00;561,18\n',
        'Morel          35.00   7.50   0.00     561.18\n---------------------------------------------\nTOTAL                                  561.18\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "7.50",\n        "sup50": "0.00"\n      },\n      "montant": "561.18",\n      "nom": "Morel"\n    }\n  ],\n  "total": "561.18"\n}'),
    'temps_partiel_33h': ('NOM;HEURES;HS25;HS50;MONTANT\nLUCAS;35,00;1,50;0,00;411,53\n',
        'Lucas          35.00   1.50   0.00     411.53\n---------------------------------------------\nTOTAL                                  411.53\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "1.50",\n        "sup50": "0.00"\n      },\n      "montant": "411.53",\n      "nom": "Lucas"\n    }\n  ],\n  "total": "411.53"\n}'),
    'temps_partiel_decimal': ('NOM;HEURES;HS25;HS50;MONTANT\nNOËL;19,75;0,00;0,00;268,07\n',
        'Noël           19.75   0.00   0.00     268.07\n---------------------------------------------\nTOTAL                                  268.07\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "19.75",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "268.07",\n      "nom": "Noël"\n    }\n  ],\n  "total": "268.07"\n}'),
    'dimanche': ('NOM;HEURES;HS25;HS50;MONTANT\nPERRIN;16,00;0,00;0,00;200,00\n',
        'Perrin         16.00   0.00   0.00     200.00\n---------------------------------------------\nTOTAL                                  200.00\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "16.00",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "200.00",\n      "nom": "Perrin"\n    }\n  ],\n  "total": "200.00"\n}'),
    'ferie_et_dimanche_ferie': ('NOM;HEURES;HS25;HS50;MONTANT\nROBIN;18,00;0,00;0,00;310,00\n',
        'Robin          18.00   0.00   0.00     310.00\n---------------------------------------------\nTOTAL                                  310.00\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "18.00",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "310.00",\n      "nom": "Robin"\n    }\n  ],\n  "total": "310.00"\n}'),
    'ferie_semaine_a_cheval': ('NOM;HEURES;HS25;HS50;MONTANT\nFONTAINE;35,00;8,00;2,50;842,06\n',
        'Fontaine       35.00   8.00   2.50     842.06\n---------------------------------------------\nTOTAL                                  842.06\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "8.00",\n        "sup50": "2.50"\n      },\n      "montant": "842.06",\n      "nom": "Fontaine"\n    }\n  ],\n  "total": "842.06"\n}'),
    'ferie_heures_sup': ('NOM;HEURES;HS25;HS50;MONTANT\nGAUTHIER;35,00;8,00;5,00;907,50\n',
        'Gauthier       35.00   8.00   5.00     907.50\n---------------------------------------------\nTOTAL                                  907.50\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "8.00",\n        "sup50": "5.00"\n      },\n      "montant": "907.50",\n      "nom": "Gauthier"\n    }\n  ],\n  "total": "907.50"\n}'),
    'desordre_et_semaines': ('NOM;HEURES;HS25;HS50;MONTANT\nMERCIER;68,00;8,00;3,00;804,38\n',
        'Mercier        68.00   8.00   3.00     804.38\n---------------------------------------------\nTOTAL                                  804.38\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "68.00",\n        "sup25": "8.00",\n        "sup50": "3.00"\n      },\n      "montant": "804.38",\n      "nom": "Mercier"\n    }\n  ],\n  "total": "804.38"\n}'),
    'aleatoire_00': ('NOM;HEURES;HS25;HS50;MONTANT\nINÈS;35,00;7,25;0,00;516,24\n',
        'Inès           35.00   7.25   0.00     516.24\n---------------------------------------------\nTOTAL                                  516.24\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "7.25",\n        "sup50": "0.00"\n      },\n      "montant": "516.24",\n      "nom": "Inès"\n    }\n  ],\n  "total": "516.24"\n}'),
    'aleatoire_01': ('NOM;HEURES;HS25;HS50;MONTANT\nINÈS;49,50;0,00;0,00;742,24\n',
        'Inès           49.50   0.00   0.00     742.24\n---------------------------------------------\nTOTAL                                  742.24\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "49.50",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "742.24",\n      "nom": "Inès"\n    }\n  ],\n  "total": "742.24"\n}'),
    'aleatoire_02': ('NOM;HEURES;HS25;HS50;MONTANT\nBERTRAND;94,50;14,50;3,75;1624,36\nGÉRALD;27,25;0,00;0,00;355,07\nINÈS;64,25;0,00;0,00;891,23\nÉMILE;68,25;1,25;0,00;2052,22\n',
        'Inès           64.25   0.00   0.00     891.23\nGérald         27.25   0.00   0.00     355.07\nbertrand       94.50  14.50   3.75    1624.36\nÉmile          68.25   1.25   0.00    2052.22\n---------------------------------------------\nTOTAL                                 4922.88\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "27.25",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "355.07",\n      "nom": "Gérald"\n    },\n    {\n      "heures": {\n        "normales": "64.25",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "891.23",\n      "nom": "Inès"\n    },\n    {\n      "heures": {\n        "normales": "94.50",\n        "sup25": "14.50",\n        "sup50": "3.75"\n      },\n      "montant": "1624.36",\n      "nom": "bertrand"\n    },\n    {\n      "heures": {\n        "normales": "68.25",\n        "sup25": "1.25",\n        "sup50": "0.00"\n      },\n      "montant": "2052.22",\n      "nom": "Émile"\n    }\n  ],\n  "total": "4922.88"\n}'),
    'aleatoire_03': ('NOM;HEURES;HS25;HS50;MONTANT\nDENIS;48,00;8,00;12,00;1864,70\nGÉRALD;44,75;0,00;0,00;672,96\n',
        'Gérald         44.75   0.00   0.00     672.96\ndenis          48.00   8.00  12.00    1864.70\n---------------------------------------------\nTOTAL                                 2537.66\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "44.75",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "672.96",\n      "nom": "Gérald"\n    },\n    {\n      "heures": {\n        "normales": "48.00",\n        "sup25": "8.00",\n        "sup50": "12.00"\n      },\n      "montant": "1864.70",\n      "nom": "denis"\n    }\n  ],\n  "total": "2537.66"\n}'),
    'aleatoire_04': ('NOM;HEURES;HS25;HS50;MONTANT\nADAM;45,00;0,25;0,00;537,63\nCÉLINE;68,00;8,00;1,75;1631,38\nDENIS;35,00;4,50;0,00;486,25\nGÉRALD;35,00;0,75;0,00;560,91\n',
        'Adam           45.00   0.25   0.00     537.63\nGérald         35.00   0.75   0.00     560.91\ndenis          35.00   4.50   0.00     486.25\nCéline         68.00   8.00   1.75    1631.38\n---------------------------------------------\nTOTAL                                 3216.17\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "45.00",\n        "sup25": "0.25",\n        "sup50": "0.00"\n      },\n      "montant": "537.63",\n      "nom": "Adam"\n    },\n    {\n      "heures": {\n        "normales": "68.00",\n        "sup25": "8.00",\n        "sup50": "1.75"\n      },\n      "montant": "1631.38",\n      "nom": "Céline"\n    },\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "0.75",\n        "sup50": "0.00"\n      },\n      "montant": "560.91",\n      "nom": "Gérald"\n    },\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "4.50",\n        "sup50": "0.00"\n      },\n      "montant": "486.25",\n      "nom": "denis"\n    }\n  ],\n  "total": "3216.17"\n}'),
    'aleatoire_05': ('NOM;HEURES;HS25;HS50;MONTANT\nADAM;24,25;0,00;0,00;510,95\n',
        'Adam           24.25   0.00   0.00     510.95\n---------------------------------------------\nTOTAL                                  510.95\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "24.25",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "510.95",\n      "nom": "Adam"\n    }\n  ],\n  "total": "510.95"\n}'),
    'aleatoire_06': ('NOM;HEURES;HS25;HS50;MONTANT\nGÉRALD;101,00;9,25;0,00;1862,13\n',
        'Gérald        101.00   9.25   0.00    1862.13\n---------------------------------------------\nTOTAL                                 1862.13\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "101.00",\n        "sup25": "9.25",\n        "sup50": "0.00"\n      },\n      "montant": "1862.13",\n      "nom": "Gérald"\n    }\n  ],\n  "total": "1862.13"\n}'),
    'aleatoire_07': ('NOM;HEURES;HS25;HS50;MONTANT\nBERTRAND;14,25;0,00;0,00;142,50\nGÉRALD;21,25;0,00;0,00;212,50\n',
        'bertrand       14.25   0.00   0.00     142.50\nGérald         21.25   0.00   0.00     212.50\n---------------------------------------------\nTOTAL                                  355.00\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "21.25",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "212.50",\n      "nom": "Gérald"\n    },\n    {\n      "heures": {\n        "normales": "14.25",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "142.50",\n      "nom": "bertrand"\n    }\n  ],\n  "total": "355.00"\n}'),
    'aleatoire_08': ('NOM;HEURES;HS25;HS50;MONTANT\nCÉLINE;21,25;0,00;0,00;329,38\nJULES-ÉDOUARD LAMBERTIN;92,50;8,00;1,75;1720,50\n',
        'Céline         21.25   0.00   0.00     329.38\nJules-Édouar   92.50   8.00   1.75    1720.50\n---------------------------------------------\nTOTAL                                 2049.88\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "21.25",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "329.38",\n      "nom": "Céline"\n    },\n    {\n      "heures": {\n        "normales": "92.50",\n        "sup25": "8.00",\n        "sup50": "1.75"\n      },\n      "montant": "1720.50",\n      "nom": "Jules-Édouard Lambertin"\n    }\n  ],\n  "total": "2049.88"\n}'),
    'aleatoire_09': ('NOM;HEURES;HS25;HS50;MONTANT\nADAM;105,00;15,25;2,25;1733,70\nGÉRALD;35,00;8,00;0,00;792,05\n',
        'Adam          105.00  15.25   2.25    1733.70\nGérald         35.00   8.00   0.00     792.05\n---------------------------------------------\nTOTAL                                 2525.75\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "105.00",\n        "sup25": "15.25",\n        "sup50": "2.25"\n      },\n      "montant": "1733.70",\n      "nom": "Adam"\n    },\n    {\n      "heures": {\n        "normales": "35.00",\n        "sup25": "8.00",\n        "sup50": "0.00"\n      },\n      "montant": "792.05",\n      "nom": "Gérald"\n    }\n  ],\n  "total": "2525.75"\n}'),
    'aleatoire_10': ('NOM;HEURES;HS25;HS50;MONTANT\nADAM;10,50;0,00;0,00;129,62\nBERTRAND;66,50;6,00;0,00;974,64\nINÈS;66,75;1,00;0,00;1251,24\n',
        'bertrand       66.50   6.00   0.00     974.64\nAdam           10.50   0.00   0.00     129.62\nInès           66.75   1.00   0.00    1251.24\n---------------------------------------------\nTOTAL                                 2355.50\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "10.50",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "129.62",\n      "nom": "Adam"\n    },\n    {\n      "heures": {\n        "normales": "66.75",\n        "sup25": "1.00",\n        "sup50": "0.00"\n      },\n      "montant": "1251.24",\n      "nom": "Inès"\n    },\n    {\n      "heures": {\n        "normales": "66.50",\n        "sup25": "6.00",\n        "sup50": "0.00"\n      },\n      "montant": "974.64",\n      "nom": "bertrand"\n    }\n  ],\n  "total": "2355.50"\n}'),
    'aleatoire_11': ('NOM;HEURES;HS25;HS50;MONTANT\nADAM;48,25;1,75;0,00;941,90\nBERTRAND;23,50;0,00;0,00;364,25\nFANNY;56,50;8,00;3,25;1172,28\nGÉRALD;70,00;9,25;0,00;1863,90\n',
        'Gérald         70.00   9.25   0.00    1863.90\nbertrand       23.50   0.00   0.00     364.25\nfanny          56.50   8.00   3.25    1172.28\nAdam           48.25   1.75   0.00     941.90\n---------------------------------------------\nTOTAL                                 4342.33\n',
        '{\n  "employes": [\n    {\n      "heures": {\n        "normales": "48.25",\n        "sup25": "1.75",\n        "sup50": "0.00"\n      },\n      "montant": "941.90",\n      "nom": "Adam"\n    },\n    {\n      "heures": {\n        "normales": "70.00",\n        "sup25": "9.25",\n        "sup50": "0.00"\n      },\n      "montant": "1863.90",\n      "nom": "Gérald"\n    },\n    {\n      "heures": {\n        "normales": "23.50",\n        "sup25": "0.00",\n        "sup50": "0.00"\n      },\n      "montant": "364.25",\n      "nom": "bertrand"\n    },\n    {\n      "heures": {\n        "normales": "56.50",\n        "sup25": "8.00",\n        "sup50": "3.25"\n      },\n      "montant": "1172.28",\n      "nom": "fanny"\n    }\n  ],\n  "total": "4342.33"\n}'),
}


class TestExports(unittest.TestCase):
    def test_semaine_45h(self):
        self.verifier('semaine_45h')

    def test_chevauchement_annee(self):
        self.verifier('chevauchement_annee')

    def test_meme_numero_annees_differentes(self):
        self.verifier('meme_numero_annees_differentes')

    def test_date_en_double(self):
        self.verifier('date_en_double')

    def test_arrondi_unique(self):
        self.verifier('arrondi_unique')

    def test_dimanche_semaine_precedente(self):
        self.verifier('dimanche_semaine_precedente')

    def test_demi_superieur(self):
        self.verifier('demi_superieur')

    def test_plusieurs_salaries(self):
        self.verifier('plusieurs_salaries')

    def test_vide(self):
        self.verifier('vide')

    def test_temps_partiel(self):
        self.verifier('temps_partiel')

    def test_temps_partiel_deborde_35(self):
        self.verifier('temps_partiel_deborde_35')

    def test_temps_partiel_33h(self):
        self.verifier('temps_partiel_33h')

    def test_temps_partiel_decimal(self):
        self.verifier('temps_partiel_decimal')

    def test_dimanche(self):
        self.verifier('dimanche')

    def test_ferie_et_dimanche_ferie(self):
        self.verifier('ferie_et_dimanche_ferie')

    def test_ferie_semaine_a_cheval(self):
        self.verifier('ferie_semaine_a_cheval')

    def test_ferie_heures_sup(self):
        self.verifier('ferie_heures_sup')

    def test_desordre_et_semaines(self):
        self.verifier('desordre_et_semaines')

    def test_aleatoire_00(self):
        self.verifier('aleatoire_00')

    def test_aleatoire_01(self):
        self.verifier('aleatoire_01')

    def test_aleatoire_02(self):
        self.verifier('aleatoire_02')

    def test_aleatoire_03(self):
        self.verifier('aleatoire_03')

    def test_aleatoire_04(self):
        self.verifier('aleatoire_04')

    def test_aleatoire_05(self):
        self.verifier('aleatoire_05')

    def test_aleatoire_06(self):
        self.verifier('aleatoire_06')

    def test_aleatoire_07(self):
        self.verifier('aleatoire_07')

    def test_aleatoire_08(self):
        self.verifier('aleatoire_08')

    def test_aleatoire_09(self):
        self.verifier('aleatoire_09')

    def test_aleatoire_10(self):
        self.verifier('aleatoire_10')

    def test_aleatoire_11(self):
        self.verifier('aleatoire_11')

    def verifier(self, nom):
        csv, texte, json_ = ATTENDU[nom]
        with self.subTest(format="csv"):
            self.assertEqual(export_csv(CAS[nom]), csv)
        with self.subTest(format="texte"):
            self.assertEqual(export_texte(CAS[nom]), texte)
        with self.subTest(format="json"):
            self.assertEqual(export_json(CAS[nom]), json_)

    def test_contrat_invalide(self):
        for contrat in ("36", "0", "-5"):
            f = [{"nom": "X", "taux": "10", "contrat": contrat, "jours": [("2027-03-01", "7")]}]
            for export in (export_csv, export_texte, export_json):
                with self.subTest(contrat=contrat, export=export.__name__), self.assertRaises(ValueError):
                    export(f)

    def test_entree_intacte(self):
        import copy
        f = copy.deepcopy(CAS["plusieurs_salaries"])
        export_csv(f)
        export_texte(f)
        export_json(f)
        self.assertEqual(f, CAS["plusieurs_salaries"])


if __name__ == "__main__":
    unittest.main()
