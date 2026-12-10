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
#joueur = "0x804f8e8aE99D4a160dcdB8933E969d7BeebbAa10"

#R
joueur = "0xB47811f71E4BcA51A140d439718fEDcaE9d437B7"

#A
#adresse_contrat = ""

#R
adresse_contrat = "0xF66784F22843180d8a8983c82A74d565D34401ef"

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
        'name': 'resetJeu',
        'type': 'function',
        'inputs': [
            {'name': '_nombreSecret', 'type': 'uint256'},
            {'name': '_tentativesMax', 'type': 'uint256'}
        ],
        'outputs': [],
        'stateMutability': 'payable'
    },
    {
        'name': 'getEtat',
        'type': 'function',
        'inputs': [],
        'outputs': [
            {'name': 'tentativesUtilisees', 'type': 'uint256'},
            {'name': 'tentativesRestantes', 'type': 'uint256'},
            {'name': 'termine', 'type': 'bool'},
            {'name': 'victoireJoueurB', 'type': 'bool'},
            {'name': 'miseTotale', 'type': 'uint256'}
        ],
        'stateMutability': 'view'
    },
    {
        'name': 'miser',
        'type': 'function',
        'inputs': [],
        'outputs': [],
        'stateMutability': 'payable'
    },
    {
        'name': 'transferMise',
        'type': 'function',
        'inputs': [],
        'outputs': [],
        'stateMutability': 'nonpayable'
    },
    {
        'name': 'transferGains',
        'type': 'function',
        'inputs': [],
        'outputs': [],
        'stateMutability': 'nonpayable'
    },
    {
        'name': 'miseJoueurB',
        'type': 'function',
        'inputs': [],
        'outputs': [
            {'name': '', 'type': 'uint256'}
        ],
        'stateMutability': 'view'
    },
    {
        'name': 'paiementEffectue',
        'type': 'function',
        'inputs': [],
        'outputs': [
            {'name': '', 'type': 'bool'}
        ],
        'stateMutability': 'view'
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

print("Adresse du joueur :", joueur)



if not contrat.functions.paiementEffectue().call():
    while True:
        print("\n=== TRANSFERT DES MISES ===")
        tx = contrat.functions.transferMise().build_transaction({
            'chainId': w3.eth.chain_id,
            'gas': 500000,
            'nonce': w3.eth.get_transaction_count(joueur),
            'maxPriorityFeePerGas': w3.to_wei('10', 'gwei'),
            'maxFeePerGas': w3.to_wei('30', 'gwei')
        })

        stx = w3.eth.account.sign_transaction(tx, key)
        htx = w3.eth.send_raw_transaction(stx.raw_transaction)

        receipt = w3.eth.wait_for_transaction_receipt(htx)

        if receipt.status != 1:
            print("Transaction échouée.")
            reessayez = ""
            while reessayez.lower() not in ['oui', 'o', 'non', 'n']:
                print("Voulez-vous réessayer ? (o/n)")
                reessayez = input()
            if reessayez.lower() in ['non', 'n']:
                print("Transfert des mises annulé.")
                break
            if reessayez.lower() in ['oui', 'o']:
                print("Réessai de la transaction.")
                continue
        else:
            print("Mises transférées avec succès.")
            break
else:
    print("Les mises ont déjà été transférées.")

try:
    print("\n=== TRANSFERT DES GAINS ===")
    while True:

        test = contrat.functions.transferGains().call({
            'from': joueur
        })

        tx = contrat.functions.transferGains().build_transaction({
            'chainId': w3.eth.chain_id,
            'gas': 500000,
            'nonce': w3.eth.get_transaction_count(joueur),
            'maxPriorityFeePerGas': w3.to_wei('10', 'gwei'),
            'maxFeePerGas': w3.to_wei('30', 'gwei')
        })

        stx = w3.eth.account.sign_transaction(tx, key)
        htx = w3.eth.send_raw_transaction(stx.raw_transaction)

        receipt = w3.eth.wait_for_transaction_receipt(htx)

        if receipt.status != 1:
            print("Transaction échouée.")
            reessayez = ""
            while reessayez.lower() not in ['oui', 'o', 'non', 'n']:
                print("Voulez-vous réessayer ? (o/n)")
                reessayez = input()
                if reessayez.lower() in ['non', 'n']:
                    print("Transfert des gains annulé.")
                    break
                if reessayez.lower() in ['oui', 'o']:
                    print("Réessai de la transaction.")
                    continue
        else:
            print("Gains transférés avec succès.")
            break
except Exception as e:
        if "Aucun gain a transferer" in str(e):
            print("Aucun gain à transférer.")