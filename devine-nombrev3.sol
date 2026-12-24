
//SPDX-License-Identifier: GPL-3.0
pragma solidity >= 0.8.0;

contract DevineNombreV3 {

    // Résultat d'une proposition
    enum Resultat {
        Plus,
        Moins,
        Exact
    }

    // Structure représentant une partie
    struct Game {
        address joueurA;
        address joueurB;
        uint nombreSecret;
        uint nbTentativesMax;
        uint nbTentativesRestantes;
        bool jeuTermine;
        bool victoire;
        uint miseJoueurA;
        uint miseJoueurB;
    }

    // Stockage des parties et des gains
    mapping(uint => Game) private games;
    mapping(uint => mapping(address => uint)) private gains;

    uint public nextGameId;

    // Protection contre la réentrance
    bool private retraitEnCours;

    modifier nonReentrant() {
        require(!retraitEnCours, "Retrait deja en cours");
        retraitEnCours = true;
        _;
        retraitEnCours = false;
    }

    // Événements
    event PartieCreee(
        uint indexed gameId,
        address indexed joueurA,
        uint mise
    );

    event JoueurBRejoint(
        uint indexed gameId,
        address indexed joueurB,
        uint mise
    );

    event Proposition(
        uint indexed gameId,
        address indexed joueur,
        uint nombre,
        Resultat resultat,
        uint nbTentativesRestantes
    );

    event PartieTerminee(
        uint indexed gameId,
        address indexed gagnant,
        uint gain
    );

    event PartieAnnulee(
        uint indexed gameId,
        address indexed joueurA,
        uint remboursement
    );

    event GainsTransferes(
        uint indexed gameId,
        address indexed joueur,
        uint montant
    );

    // Création d'une nouvelle partie par le joueur A
    function creerPartie(
        uint _nombreSecret,
        uint _tentativesMax
    ) public payable returns (uint) {

        require(
            _nombreSecret >= 1 && _nombreSecret <= 100,
            "Nombre entre 1 et 100"
        );

        require(_tentativesMax > 0, "Nombre de tentatives invalide");
        require(msg.value > 0, "Mise invalide");

        uint gameId = nextGameId;

        games[gameId] = Game({
            joueurA: msg.sender,
            joueurB: address(0),
            nombreSecret: _nombreSecret,
            nbTentativesMax: _tentativesMax,
            nbTentativesRestantes: _tentativesMax,
            jeuTermine: false,
            victoire: false,
            miseJoueurA: msg.value,
            miseJoueurB: 0
        });

        nextGameId++;

        emit PartieCreee(gameId, msg.sender, msg.value);

        return gameId;
    }

    // Rejoindre une partie en tant que joueur B
    function rejoindrePartie(uint _gameId) public payable {

        require(_gameId < nextGameId, "Partie inexistante");

        Game storage game = games[_gameId];

        require(!game.jeuTermine, "Partie terminee");
        require(game.joueurB == address(0), "Partie deja rejointe");
        require(msg.sender != game.joueurA, "Le joueur A ne peut pas rejoindre");
        require(msg.value == game.miseJoueurA, "La mise doit etre identique");

        game.joueurB = msg.sender;
        game.miseJoueurB = msg.value;

        emit JoueurBRejoint(_gameId, msg.sender, msg.value);
    }

    // Proposer un nombre en tant que joueur B
    function deviner(
        uint _gameId,
        uint _proposition
    ) public returns (Resultat) {

        require(_gameId < nextGameId, "Partie inexistante");

        Game storage game = games[_gameId];

        require(!game.jeuTermine, "Partie terminee");
        require(msg.sender == game.joueurB, "Seul le joueur B peut jouer");
        require(game.miseJoueurB > 0, "Le joueur B doit rejoindre la partie");

        require(
            _proposition >= 1 && _proposition <= 100,
            "Nombre entre 1 et 100"
        );

        require(game.nbTentativesRestantes > 0, "Plus de tentatives");

        game.nbTentativesRestantes--;

        Resultat resultat;

        if (_proposition < game.nombreSecret) {
            resultat = Resultat.Plus;

        } else if (_proposition > game.nombreSecret) {
            resultat = Resultat.Moins;

        } else {
            resultat = Resultat.Exact;

            game.victoire = true;
            game.jeuTermine = true;

            uint gain = game.miseJoueurA + game.miseJoueurB;

            gains[_gameId][game.joueurB] += gain;

            emit PartieTerminee(_gameId, game.joueurB, gain);
        }

        emit Proposition(
            _gameId,
            msg.sender,
            _proposition,
            resultat,
            game.nbTentativesRestantes
        );

        // Si toutes les tentatives sont utilisées, le joueur A gagne
        if (game.nbTentativesRestantes == 0 && !game.victoire) {

            game.jeuTermine = true;

            uint gain = game.miseJoueurA + game.miseJoueurB;

            gains[_gameId][game.joueurA] += gain;

            emit PartieTerminee(_gameId, game.joueurA, gain);
        }

        return resultat;
    }

    // Consulter l'état d'une partie
    function getEtat(uint _gameId) public view returns (
        address joueurA,
        address joueurB,
        uint tentativesUtilisees,
        uint tentativesRestantes,
        bool termine,
        bool victoireJoueurB,
        uint miseA,
        uint miseB
    ) {

        require(_gameId < nextGameId, "Partie inexistante");

        Game storage game = games[_gameId];

        return (
            game.joueurA,
            game.joueurB,
            game.nbTentativesMax - game.nbTentativesRestantes,
            game.nbTentativesRestantes,
            game.jeuTermine,
            game.victoire,
            game.miseJoueurA,
            game.miseJoueurB
        );
    }

    // Consulter ses gains pour une partie
    function getGain(uint _gameId) public view returns (uint) {

        require(_gameId < nextGameId, "Partie inexistante");

        return gains[_gameId][msg.sender];
    }

    // Annuler une partie si aucun joueur B ne l'a rejointe
    function annulerPartie(uint _gameId) public {

        require(_gameId < nextGameId, "Partie inexistante");

        Game storage game = games[_gameId];

        require(msg.sender == game.joueurA, "Seul le joueur A peut annuler");
        require(!game.jeuTermine, "Partie terminee");
        require(game.joueurB == address(0), "Partie deja rejointe");

        uint remboursement = game.miseJoueurA;

        // Effets avant le retrait
        game.miseJoueurA = 0;
        game.jeuTermine = true;

        gains[_gameId][msg.sender] += remboursement;

        emit PartieAnnulee(_gameId, msg.sender, remboursement);
    }

    // Retirer ses gains
    function transferGains(uint _gameId) public nonReentrant {

        require(_gameId < nextGameId, "Partie inexistante");

        uint gain = gains[_gameId][msg.sender];

        require(gain > 0, "Aucun gain a transferer");

        // Checks-Effects-Interactions
        gains[_gameId][msg.sender] = 0;

        (bool succes, ) = payable(msg.sender).call{value: gain}("");

        require(succes, "Transfert echoue");

        emit GainsTransferes(_gameId, msg.sender, gain);
    }
}
