# Référentiel de Conformité et de Sécurité du Dépôt

Ce document formalise les garde-fous techniques et rédactionnels appliqués au projet :

## 1. Conformité Côte d'Ivoire (Loi n° 2013-450 & Loi n° 2013-546)
- **Données personnelles (Loi n° 2013-450) :** Aucune donnée personnelle réelle, identifiant direct ou information sensible ne doit figurer dans le code, les jeux de tests ou les journaux non anonymisés.
- **Cybersécurité (Loi n° 2013-546) :** Contrôle d'accès strict, absence de secrets en clair, limitation des privilèges et traçabilité des opérations critiques.

## 2. Conformité Canada — Fédéral & Nouveau-Brunswick (PIPEDA / LPRPDE & RTIPPA / LDIPVP)
- **Minimisation et rétention :** Traitement limité aux données strictement nécessaires et purge/expiration bornée (ex. rétention courte et masquage/hachage des identifiants dans les traces).
- **Transparence :** Les règles de décision et paramètres doivent être explicites et vérifiables.

## 3. Google Policy (YMYL, Fiabilité & Non-Affiliation)
- **Zéro donnée inventée :** Aucune donnée météorologique, hydrologique, routière, juridique ou de sécurité ne doit être fabriquée ou simulée comme réelle en production.
- **Autorités officielles & non-affiliation :** Les projets indépendants ou communautaires ne se substituent pas aux autorités publiques ou services d'urgence officiels et indiquent clairement l'absence d'affiliation officielle.

## 4. GitHub Policy (Secrets, Licences & Hygiène)
- **Zéro secret dans l'historique/index :** Clés API, jetons, mots de passe et clés privées sont exclus via `.gitignore` et vérifiés en CI.
- **Licences :** Respect des licences du dépôt et des dépendances tierces.
