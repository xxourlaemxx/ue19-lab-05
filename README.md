Fonctionnalités en résumé :

- Recherche d'une ville à partir de son nom grâce à l'API de géocodage Open-Meteo.
- Affichage des conditions météorologiques actuelles :
  - état du ciel ;
  - température et température ressentie ;
  - humidité relativ ;
  - précipitations ;
  - vitesse du vent.
- Prévisions journalies sur cinq jours :
  - état météorologique ;
  - températures minimale et maximale ;
  - probabilité maximale de précipitations.
- Gestion des erreurs réseau, HTTP, des délais d'attente et des villes introuvables.
- Exécution locale ou dans un conteneur Docker.

API utilisées

`https://geocoding-api.open-meteo.com/v1/search`
`https://api.open-meteo.com/v1/forecast`
<https://open-meteo.com/en/docs>


```text
ue19-lab-05/
├── app.py
├── requirements.txt
├── Dockerfile
└── README.md
