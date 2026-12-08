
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

    constructor(uint _nombreSecret, uint _tentativesMax) {
        require(
            _nombreSecret >= 1 && _nombreSecret <= 100,
            "Nombre entre 1 et 100"
        );

        require(_tentativesMax > 0, "Nombre de tentatives invalide");

        joueurA = msg.sender;
        nombreSecret = _nombreSecret;
        nbTentativesMax = _tentativesMax;
        nbTentativesRestantes = _tentativesMax;
        jeuTermine = false;
        victoire = false;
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

        if (joueurB == address(0)) {
            joueurB = msg.sender;
        }

        require(msg.sender == joueurB, "Un seul joueur B");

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
            bool victoireJoueurB
        )
    {
        return (
            nbTentativesMax - nbTentativesRestantes,
            nbTentativesRestantes,
            jeuTermine,
            victoire
        );
    }

    function resetJeu(uint _nombreSecret, uint _tentativesMax) public {
        require(msg.sender == joueurA, "Seul le joueur A peut reset le jeu");
        require(
            _nombreSecret >= 1 && _nombreSecret <= 100,
            "Nombre entre 1 et 100"
        );
        require(_tentativesMax > 0, "Nombre de tentatives invalide");

        nombreSecret = _nombreSecret;
        nbTentativesMax = _tentativesMax;
        nbTentativesRestantes = _tentativesMax;
        jeuTermine = false;
        victoire = false;
        joueurB = address(0);
    }
}
