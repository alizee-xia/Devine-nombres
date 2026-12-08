# 🎮 Jeu Devine Nombre – DApp Blockchain

## 📌 Présentation du projet

**Jeu Devine Nombre** est une application décentralisée (DApp) développée en **Python et Solidity**, reposant sur la blockchain Ethereum.

Le jeu oppose deux joueurs :
- **Joueur A** : choisit un nombre secret compris entre 1 et 100.
- **Joueur B** : tente de deviner ce nombre en proposant des valeurs successives.

À chaque tentative, le smart contract indique si le nombre proposé est :
- Plus petit que le nombre mystère ;
- Plus grand que le nombre mystère ;
- Correct.

Afin de garantir le bon déroulement du jeu et de limiter les possibilités de triche, la logique du jeu est implémentée dans un smart contract déployé sur la blockchain Ethereum.

## Indications

Un fichier .env avec la clé privé du joueur A (pour l'exécution de reset-devine-nombre.py)/B (pour l'exécution de devine-nombrevX.py) doit être mise dans le répertoire situé juste au dessus de celui de ce git.

## 🎯 Objectifs

- Découvrir le développement de smart contracts avec Solidity.
- Interagir avec la blockchain Ethereum à l'aide de Python et de web3.py.
- Développer une application décentralisée (DApp).
- Gérer les interactions entre plusieurs joueurs à travers un smart contract.
- Explorer les mécanismes de confidentialité et de récompense sur la blockchain.

## 🛠️ Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Solidity | Développement des smart contracts |
| Python | Développement de l'application |
| web3.py | Interaction avec la blockchain Ethereum |
| Remix IDE | Compilation et déploiement des smart contracts |
| Ethereum / Sepolia | Réseau blockchain de test |

## 🎲 Versions du jeu

Le projet prévoit plusieurs versions successives, permettant d'améliorer progressivement les fonctionnalités et le niveau de sécurité du jeu.

### Version 1 – Jeu de base

- Le joueur A choisit un nombre secret entre 1 et 100.
- Le joueur B dispose d'un maximum de 10 tentatives pour le deviner.
- Le smart contract indique si chaque proposition est trop petite, trop grande ou correcte.
- Le jeu se termine lorsque le nombre est trouvé ou lorsque toutes les tentatives sont épuisées.

### Version 2 – Jeu avec récompenses

Ajout d'un système de mise en ETH pour introduire une dimension économique.

- Les deux joueurs déposent une mise en ETH.
- Si le joueur B trouve le nombre mystère, il récupère la totalité des mises.
- Si le joueur B échoue après le nombre maximal de tentatives, le joueur A conserve les mises.

### Version 3 – Smart contract générique

Évolution vers un contrat intelligent générique permettant à plusieurs paires de joueurs (A, B) de créer et de participer à leurs propres parties, sans nécessiter un déploiement spécifique pour chaque partie.

### Version 4 – Jeu avec confidentialité

Introduction d'un mécanisme permettant de protéger le nombre mystère choisi par le joueur A.

Le nombre est masqué avant d'être soumis au smart contract. Le joueur B peut ainsi effectuer ses tentatives sans accéder directement à la valeur secrète.

## 🏗️ Architecture générale

Le projet repose sur deux composants principaux :

- **Smart contract (Solidity)** : gère les règles du jeu, les tentatives, les résultats et éventuellement les récompenses.
- **Application Python** : communique avec le smart contract grâce à la bibliothèque web3.py et permet aux joueurs d'interagir avec le jeu.

## 🚀 Environnement de développement

### 1. Smart contracts

Les contrats Solidity sont développés, compilés et déployés avec Remix IDE.

[Remix IDE](https://remix.ethereum.org/)

### 2. Application Python

Installer la bibliothèque web3.py :

```bash
pip install web3
```

### 3. Réseau de test

Le déploiement et les interactions peuvent être réalisés sur le réseau de test Ethereum Sepolia.

Ressources utiles :
- [Sepolia Faucet](https://cloud.google.com/application/web3/faucet/ethereum/sepolia)
- [Sepolia Etherscan](https://sepolia.etherscan.io/)
- [Documentation web3.py](https://web3py.readthedocs.io/en/stable/)

## 🔐 Sécurité

Le projet explore notamment les problématiques suivantes :

- Empêcher la modification des règles du jeu après le déploiement du contrat.
- Contrôler le nombre de tentatives autorisées.
- Vérifier les interactions entre les deux joueurs.
- Sécuriser les transferts d'ETH dans la version avec récompenses.
- Préserver la confidentialité du nombre mystère dans la dernière version.

**Remarque :** les versions de développement sont destinées à l'apprentissage et aux tests. Elles ne doivent pas être utilisées pour gérer de véritables fonds sans audit de sécurité.

## 📚 Ressources

- [Documentation Solidity](https://docs.soliditylang.org/)
- [Documentation web3.py](https://web3py.readthedocs.io/)
- [Remix IDE](https://remix.ethereum.org/)
- [Ethereum Developer Documentation](https://ethereum.org/developers/)

## 👩‍💻 Contexte

Projet pédagogique réalisé dans le cadre de l'apprentissage du développement blockchain, des smart contracts Solidity et de l'interaction avec Ethereum à l'aide de Python.
