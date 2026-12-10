
//SPDX-License-Identifier: GPL-3.0
pragma solidity >= 0.8.0;

contract DevineNombre {

    address public joueurA;
    address public joueurB;

    uint private nombreSecret;
    uint public nbTentativesMax;
    uint public nbTentativesRestantes;

    bool public jeuTermine;
    bool public victoire;

    uint public miseJoueurA;
    uint public miseJoueurB;

    mapping(address => uint) private gains;

    bool public paiementEffectue;

    enum Resultat {
        Plus,
        Moins,
        Exact
    }

    event Proposition(
        address joueur,
        uint nombre,
        Resultat resultat,
        uint nbTentativesRestantes
    );

    constructor(uint _nombreSecret, uint _tentativesMax) payable {
        require(
            _nombreSecret >= 1 && _nombreSecret <= 100,
            "Nombre entre 1 et 100"
        );

        require(_tentativesMax > 0, "Nombre de tentatives invalide");
        require(msg.value > 0, "Mise invalide");

        joueurA = msg.sender;
        nombreSecret = _nombreSecret;
        nbTentativesMax = _tentativesMax;
        nbTentativesRestantes = _tentativesMax;
        miseJoueurA = msg.value;
        jeuTermine = false;
        victoire = false;
        paiementEffectue = false;
    }

    function deviner(uint _proposition)
        public
        returns (Resultat)
    {
        require(!jeuTermine, "Jeu termine");
        require(
            _proposition >= 1 && _proposition <= 100,
            "Nombre entre 1 et 100"
        );

        require(msg.sender == joueurB, "Un seul joueur B");
        require(miseJoueurB > 0, "Le joueur B doit miser avant de deviner");

        nbTentativesRestantes--;

        Resultat resultat;

        if (_proposition < nombreSecret) {
            resultat = Resultat.Plus;
        }
        else if (_proposition > nombreSecret) {
            resultat = Resultat.Moins;
        }
        else {
            resultat = Resultat.Exact;
            victoire = true;
            jeuTermine = true;
        }

        emit Proposition(
            msg.sender,
            _proposition,
            resultat,
            nbTentativesRestantes
        );

        if (nbTentativesRestantes == 0 && !victoire) {
            jeuTermine = true;
        }

        return resultat;
    }

    function getEtat()
        public
        view
        returns (
            uint tentativesUtilisees,
            uint tentativesRestantes,
            bool termine,
            bool victoireJoueurB,
            uint miseTotale
        )
    {
        return (
            nbTentativesMax - nbTentativesRestantes,
            nbTentativesRestantes,
            jeuTermine,
            victoire,
            miseJoueurA + miseJoueurB
        );
    }

    function resetJeu(uint _nombreSecret, uint _tentativesMax) public payable {
        require(msg.sender == joueurA, "Seul le joueur A peut reset le jeu");
        require(
            _nombreSecret >= 1 && _nombreSecret <= 100,
            "Nombre entre 1 et 100"
        );
        require(_tentativesMax > 0, "Nombre de tentatives invalide");
        require(msg.value > 0, "Mise invalide");

        nombreSecret = _nombreSecret;
        nbTentativesMax = _tentativesMax;
        nbTentativesRestantes = _tentativesMax;
        miseJoueurA = msg.value;
        miseJoueurB = 0;
        jeuTermine = false;
        victoire = false;
        joueurB = address(0);
        paiementEffectue = false;
    }

    function miser() public payable {
        if (joueurB == address(0)) {
            joueurB = msg.sender;
        }
        require(msg.sender == joueurB, "Seul le joueur B peut miser");
        require(miseJoueurB == 0, "Mise deja definie");
        require(!jeuTermine, "Jeu termine");
        require(msg.value > 0, "Mise invalide");

        miseJoueurB = msg.value;
    }

    function transferMise() public {
        require(jeuTermine, "Le jeu n'est pas termine");
        require(!paiementEffectue, "Paiement deja effectue");

        if (victoire) {
            gains[joueurB] += miseJoueurA + miseJoueurB;
        } else {
            gains[joueurA] += miseJoueurA + miseJoueurB;
        }

        paiementEffectue = true;
    }

    function transferGains() public {
        require(gains[msg.sender] > 0, "Aucun gain a transferer");

        uint gain = gains[msg.sender];
        gains[msg.sender] = 0;
        (bool succes, ) = payable(msg.sender).call{value: gain}("");
        require(succes, "Transfert echoue");
    }
}
