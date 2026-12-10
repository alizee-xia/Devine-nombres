#Pour Joueur A

from web3 import Web3
import os
from dotenv import load_dotenv

env_path = os.path.join("..", ".env")
load_dotenv(dotenv_path=env_path)

#A
#url = 'https://eth-sepolia.g.alchemy.com/v2/alch_McCWKwz3sod-bJDOc0dui'

#R
url = 'https://eth-sepolia.g.alchemy.com/v2/alch_pKXyx2JLOkRr-lDH6CmQZ'

w3 = Web3(Web3.HTTPProvider(url))

print(w3.is_connected())

#A
#joueurA = "0x804f8e8aE99D4a160dcdB8933E969d7BeebbAa10"

#R
joueurA = "0xB47811f71E4BcA51A140d439718fEDcaE9d437B7"

#A
#adresse_contrat = "0x4038a2561b4F46367BEA0E0DdB597635CaE57f31"

#R
adresse_contrat = "0x40B2E6C814321C360866eCD5741A3b017B331bfE"

contract_abi = [
    {
        'name': 'deviner',
        'type': 'function',
        'inputs': [
            {'name': '_proposition', 'type': 'uint256'}
        ],
        'outputs': [
            {'name': '', 'type': 'uint8'}
        ],
        'stateMutability': 'nonpayable'
    },
    {
        'name': 'getEtat',
        'type': 'function',
        'inputs': [],
        'outputs': [
            {'name': 'tentativesUtilisees', 'type': 'uint256'},
            {'name': 'tentativesRestantes', 'type': 'uint256'},
            {'name': 'termine', 'type': 'bool'},
            {'name': 'victoireJoueurB', 'type': 'bool'}
        ],
        'stateMutability': 'view'
    },
    {
        'name': 'resetJeu',
        'type': 'function',
        'inputs': [
            {'name': '_nombreSecret', 'type': 'uint256'},
            {'name': '_tentativesMax', 'type': 'uint256'}
        ],
        'outputs': [],
        'stateMutability': 'nonpayable'
    },
    {
        'anonymous': False,
        'name': 'Proposition',
        'type': 'event',
        'inputs': [
            {'name': 'joueur', 'type': 'address', 'indexed': False},
            {'name': 'nombre', 'type': 'uint256', 'indexed': False},
            {'name': 'resultat', 'type': 'uint8', 'indexed': False},
            {'name': 'nbTentativesRestantes', 'type': 'uint256', 'indexed': False}
        ]
    }
]

contrat = w3.eth.contract(address=adresse_contrat, abi=contract_abi)

key = os.getenv("PRIVATE_KEY")

tentatives_utilisees, tentatives_restantes, termine, victoireJoueurB = (
    contrat.functions.getEtat().call()
)

if termine:
    try:
        while termine:
            nb = int(input("Proposez un nombre (1-100) : "))
            if nb < 1 or nb > 100:
                print("Veuillez choisir un nombre entre 1 et 100.")
                continue

            nbTentatives = int(input("Proposez un nombre de tentatives maximum (> 0) : "))
            if nbTentatives <= 0 :
                print("Veuillez choisir un nombre de tentatives maximum (> 0).")
                continue

            mise=int(input("Proposez une mise (en eth) : "))
            if mise <= 0 :
                print("Veuillez choisir une mise (en eth) (> 0).")
                continue
        
            tx = contrat.functions.resetJeu(nb,nbTentatives,mise).build_transaction({
                'chainId': w3.eth.chain_id,
                'gas': 500000,
                'nonce': w3.eth.get_transaction_count(joueurA),
                'maxPriorityFeePerGas': w3.to_wei('10', 'gwei'),
                'maxFeePerGas': w3.to_wei('30', 'gwei')
            })

            stx = w3.eth.account.sign_transaction(tx, key)
            htx = w3.eth.send_raw_transaction(stx.raw_transaction)

            receipt = w3.eth.wait_for_transaction_receipt(htx)

            if receipt.status != 1:
                print("Transaction échouée.")
                continue


            tentatives_utilisees, tentatives_restantes, termine, victoireJoueurB = (
                contrat.functions.getEtat().call()
            )

        print("Le jeu a été réinitialisé avec succès.")
    
    except Exception as e:
        print("Erreur :", e)
else:
    print("Le jeu n'est pas terminé. La réinitialisation n'est pas possible.")
