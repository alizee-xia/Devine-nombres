
from web3 import Web3
import os
from dotenv import load_dotenv
from decimal import Decimal, InvalidOperation
from web3.logs import DISCARD


#CONNEXION ETHEREUM
env_path = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    ".env"
)

print("Fichier .env utilisé :", env_path)
print("Fichier existant :", os.path.exists(env_path))

load_dotenv(dotenv_path=env_path, override=True)

#A
url = 'https://eth-sepolia.g.alchemy.com/v2/alch_McCWKwz3sod-bJDOc0dui'

#R
#url = 'https://eth-sepolia.g.alchemy.com/v2/alch_pKXyx2JLOkRr-lDH6CmQZ'


#A
adresse_contrat = "0x19A8F828c2d8b872962C478bFef662DD2A23143B"

#R
#adresse_contrat = ""

key = os.getenv("PRIVATE_KEY")

w3 = Web3(Web3.HTTPProvider(url))

print("Connexion Ethereum :", w3.is_connected())

if not w3.is_connected():
    raise Exception("Connexion à Ethereum impossible.")

compte = w3.eth.account.from_key(key)
joueur = compte.address

print("Adresse du joueur :", joueur)

 
#ABI DU SMART CONTRACT V3
contract_abi = [
    {
        'name': 'nextGameId',
        'type': 'function',
        'inputs': [],
        'outputs': [{'name': '', 'type': 'uint256'}],
        'stateMutability': 'view'
    },
    {
        'name': 'creerPartie',
        'type': 'function',
        'inputs': [
            {'name': '_nombreSecret', 'type': 'uint256'},
            {'name': '_nbTentatives', 'type': 'uint256'}
        ],
        'outputs': [{'name': '', 'type': 'uint256'}],
        'stateMutability': 'payable'
    },
    {
        'name': 'rejoindrePartie',
        'type': 'function',
        'inputs': [
            {'name': '_gameId', 'type': 'uint256'}
        ],
        'outputs': [],
        'stateMutability': 'payable'
    },
    {
        'name': 'deviner',
        'type': 'function',
        'inputs': [
            {'name': '_gameId', 'type': 'uint256'},
            {'name': '_proposition', 'type': 'uint256'}
        ],
        'outputs': [{'name': '', 'type': 'uint8'}],
        'stateMutability': 'nonpayable'
    },
    {
        'name': 'getEtat',
        'type': 'function',
        'inputs': [
            {'name': '_gameId', 'type': 'uint256'}
        ],
        'outputs': [
            {'name': 'joueurA', 'type': 'address'},
            {'name': 'joueurB', 'type': 'address'},
            {'name': 'tentativesUtilisees', 'type': 'uint256'},
            {'name': 'tentativesRestantes', 'type': 'uint256'},
            {'name': 'termine', 'type': 'bool'},
            {'name': 'victoireJoueurB', 'type': 'bool'},
            {'name': 'miseA', 'type': 'uint256'},
            {'name': 'miseB', 'type': 'uint256'}
        ],
        'stateMutability': 'view'
    },
    {
        'name': 'getGain',
        'type': 'function',
        'inputs': [
            {'name': '_gameId', 'type': 'uint256'}
        ],
        'outputs': [{'name': '', 'type': 'uint256'}],
        'stateMutability': 'view'
    },
    {
        'name': 'transferGains',
        'type': 'function',
        'inputs': [
            {'name': '_gameId', 'type': 'uint256'}
        ],
        'outputs': [],
        'stateMutability': 'nonpayable'
    },
    {
        'anonymous': False,
        'name': 'PartieCreee',
        'type': 'event',
        'inputs': [
            {'name': 'gameId', 'type': 'uint256', 'indexed': True},
            {'name': 'joueurA', 'type': 'address', 'indexed': True},
            {'name': 'mise', 'type': 'uint256', 'indexed': False}
        ]
    },
    {
        'anonymous': False,
        'name': 'Proposition',
        'type': 'event',
        'inputs': [
            {'name': 'gameId', 'type': 'uint256', 'indexed': True},
            {'name': 'joueur', 'type': 'address', 'indexed': True},
            {'name': 'nombre', 'type': 'uint256', 'indexed': False},
            {'name': 'resultat', 'type': 'uint8', 'indexed': False},
            {'name': 'nbTentativesRestantes', 'type': 'uint256', 'indexed': False}
        ]
    }
]

contrat = w3.eth.contract(
    address=Web3.to_checksum_address(adresse_contrat),
    abi=contract_abi
)


#FONCTION D'ENVOI DES TRANSACTIONS
def envoyer_transaction(fonction, value=0):

    nonce = w3.eth.get_transaction_count(joueur, 'pending')

    dernier_bloc = w3.eth.get_block('latest')

    if dernier_bloc.get('baseFeePerGas') is not None:
        priority_fee = w3.to_wei(2, 'gwei')
        max_fee = dernier_bloc['baseFeePerGas'] * 2 + priority_fee

        tx = fonction.build_transaction({
            'from': joueur,
            'chainId': w3.eth.chain_id,
            'value': value,
            'gas': 1000000,
            'nonce': nonce,
            'maxPriorityFeePerGas': priority_fee,
            'maxFeePerGas': max_fee
        })
    else:
        tx = fonction.build_transaction({
            'from': joueur,
            'chainId': w3.eth.chain_id,
            'value': value,
            'gas': 1000000,
            'nonce': nonce,
            'gasPrice': w3.eth.gas_price
        })

    transaction_signee = w3.eth.account.sign_transaction(tx, key)

    print("Limite de gaz envoyée :", tx['gas'])

    hash_transaction = w3.eth.send_raw_transaction(
        transaction_signee.raw_transaction
    )

    print("Transaction envoyée :", hash_transaction.hex())
    print("En attente de confirmation...")

    receipt = w3.eth.wait_for_transaction_receipt(hash_transaction)

    # print("Statut :", receipt.status)
    # print("Gas utilisé :", receipt.gasUsed)
    # print("Bloc :", receipt.blockNumber)

    return receipt


#JOUEUR A : CREER UNE PARTIE
def creer_partie():

    print("\n=== CRÉER UNE PARTIE ===")

    while True:
        try:
            nombre_secret = int(input("Nombre secret (1-100) : "))

            if 1 <= nombre_secret <= 100:
                break

            print("Le nombre doit être compris entre 1 et 100.")

        except ValueError:
            print("Veuillez saisir un nombre valide.")

    while True:
        try:
            tentatives = int(input("Nombre maximum de tentatives : "))

            if tentatives > 0:
                break

            print("Le nombre de tentatives doit être positif.")

        except ValueError:
            print("Veuillez saisir un nombre valide.")

    while True:
        try:
            mise_eth = Decimal(input("Votre mise en ETH : "))

            if mise_eth > 0:
                break

            print("La mise doit être supérieure à zéro.")

        except InvalidOperation:
            print("Veuillez saisir une mise valide.")

    mise = w3.to_wei(mise_eth, 'ether')

    solde = w3.eth.get_balance(joueur)

    if solde <= mise:
        print("Solde insuffisant pour créer cette partie.")
        return

    try:
        fonction = contrat.functions.creerPartie(
            nombre_secret,
            tentatives
        )

        receipt = envoyer_transaction(fonction, value=mise)

        if receipt.status != 1:
            print("Échec de la création.")
            return

        events = contrat.events.PartieCreee().process_receipt(receipt)

        for event in events:
            game_id = event['args']['gameId']

            print("\nPartie créée avec succès !")
            print("Identifiant de la partie :", game_id)
            print("Mise :", mise_eth, "ETH")
            print("En attente du joueur B...")

    except Exception as e:
        print("Erreur lors de la création :", e)


#AFFICHER LES PARTIES DISPONIBLES
def consulter_parties():

    next_game_id = contrat.functions.nextGameId().call()

    print("\n=== PARTIES DISPONIBLES ===")

    parties_disponibles = []

    for game_id in range(next_game_id):

        try:
            etat = contrat.functions.getEtat(game_id).call()

            adresse_A = etat[0]
            adresse_B = etat[1]
            termine = etat[4]
            mise_A = etat[6]

            if (
                adresse_B == "0x0000000000000000000000000000000000000000"
                and not termine
                and adresse_A.lower() != joueur.lower()
            ):

                print("\nPartie :", game_id)
                print("Joueur A :", adresse_A)
                print("Mise demandée :", w3.from_wei(mise_A, 'ether'), "ETH")

                parties_disponibles.append(game_id)

        except Exception as e:
            print("Erreur de lecture :", e)

    if not parties_disponibles:
        print("Aucune partie disponible.")
    
    return parties_disponibles

# print("\nAdresse du joueur B :", joueur)
# print("Adresse du contrat :", contrat.address)
# print("Chain ID :", w3.eth.chain_id)

# nombre_parties = contrat.functions.nextGameId().call()
# print("Nombre total de parties :", nombre_parties)

# for game_id in range(nombre_parties):
#     etat = contrat.functions.getEtat(game_id).call()

#     print("\nPartie :", game_id)
#     print("Joueur A :", etat[0])
#     print("Joueur B :", etat[1])
#     print("Partie terminée :", etat[4])
#     print("Mise A :", w3.from_wei(etat[6], 'ether'), "ETH")

 
#JOUEUR B : REJOINDRE UNE PARTIE
def rejoindre_partie():

    parties = consulter_parties()

    if not parties:
        return

    while True:
        try:
            game_id = int(input("\nChoisissez le numéro de la partie : "))

            if game_id in parties:
                break

            print("Identifiant invalide.")

        except ValueError:
            print("Veuillez saisir un identifiant valide.")

    etat = contrat.functions.getEtat(game_id).call()

    mise_A = etat[6]

    print("\n=== INFORMATIONS DE LA PARTIE ===")
    print("Joueur A :", etat[0])
    print("Mise demandée :", w3.from_wei(mise_A, 'ether'), "ETH")

    solde = w3.eth.get_balance(joueur)

    if solde <= mise_A:
        print("Solde insuffisant.")
        return

    confirmation = input("Voulez-vous rejoindre cette partie ? (o/n) : ")

    if confirmation.lower() != 'o':
        print("Participation annulée.")
        return

    try:
        fonction = contrat.functions.rejoindrePartie(game_id)

        receipt = envoyer_transaction(fonction, value=mise_A)

        if receipt.status != 1:
            print("Échec de la participation.")
            return

        print("Vous avez rejoint la partie avec succès !")

        jouer(game_id)

    except Exception as e:
        print("Erreur lors de la participation :", e)


#JOUEUR B : JOUER
def jouer(game_id):

    print("\n=== JEU DEVINE NOMBRE ===")

    while True:

        etat = contrat.functions.getEtat(game_id).call()

        tentatives_utilisees = etat[2]
        tentatives_restantes = etat[3]
        termine = etat[4]
        victoire = etat[5]

        if termine:
            break

        print("\nTentatives restantes :", tentatives_restantes)

        try:
            proposition = int(input("Proposez un nombre (1-100) : "))

            if proposition < 1 or proposition > 100:
                print("Veuillez choisir un nombre entre 1 et 100.")
                continue

            fonction = contrat.functions.deviner(
                game_id,
                proposition
            )

            receipt = envoyer_transaction(fonction)

            if receipt.status != 1:
                print("Transaction échouée.")
                continue

            events = contrat.events.Proposition().process_receipt(
                receipt,
                errors=DISCARD
            )

            for event in events:
                if event['args']['gameId'] == game_id:
                    resultat = event['args']['resultat']

                    if resultat == 0:
                        print("Résultat : C'est plus.")

                    elif resultat == 1:
                        print("Résultat : C'est moins.")

                    else:
                        print("Résultat : Correct !")

            etat = contrat.functions.getEtat(game_id).call()

            tentatives_utilisees = etat[2]
            tentatives_restantes = etat[3]

            print("Tentatives utilisées :", tentatives_utilisees)
            print("Tentatives restantes :", tentatives_restantes)

        except ValueError:
            print("Veuillez saisir un nombre valide.")

        except Exception as e:
            print("Erreur :", e)
            return

    print("\n=== FIN DU JEU ===")

    if victoire:
        print("Félicitations ! Vous avez gagné !")
    else:
        print("Vous avez perdu !")

    print("Nombre de tentatives :", tentatives_utilisees)

    retirer_gains(game_id)


#CONSULTER ET RETIRER LES GAINS
def retirer_gains(game_id=None):

    if game_id is None:
        try:
            game_id = int(input("Identifiant de la partie : "))
        except ValueError:
            print("Identifiant invalide.")
            return

    try:
        gain = contrat.functions.getGain(game_id).call(
            {'from': joueur}
        )

        print("Gain disponible :", w3.from_wei(gain, 'ether'), "ETH")

        if gain == 0:
            print("Aucun gain à retirer.")
            return

        confirmation = input("Voulez-vous récupérer vos gains ? (o/n) : ")

        if confirmation.lower() != 'o':
            return

        receipt = envoyer_transaction(
            contrat.functions.transferGains(game_id)
        )

        if receipt.status == 1:
            print("Gains transférés avec succès !")
        else:
            print("Échec du transfert.")

    except Exception as e:
        print("Erreur lors du retrait :", e)

 
#MENU PRINCIPAL
def menu_principal():

    while True:

        print("\n================================")
        print("         DEVINE NOMBRE V3")
        print("================================")
        print("Compte connecté :", joueur)
        print("\n1. Créer une partie")
        print("2. Rejoindre une partie")
        print("3. Retirer mes gains")
        print("0. Quitter")

        choix = input("\nVotre choix : ")

        if choix == '1':
            creer_partie()

        elif choix == '2':
            rejoindre_partie()

        elif choix == '3':
            retirer_gains()

        elif choix == '0':
            print("Au revoir !")
            break

        else:
            print("Choix invalide.")


#LANCEMENT DU PROGRAMME
print("\nAdresse du contrat :", contrat.address)
print("Nombre total de parties :", contrat.functions.nextGameId().call())

menu_principal()
