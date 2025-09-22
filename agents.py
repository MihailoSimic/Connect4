import random
import time
import math
from state import State
import config
#from TranspositionTable import TranspositionTable
from collections import deque

class TranspositionTable:
    def __init__(self):
        self.table = {}

    def reset(self):
        self.table = {}

    def put(self, key, value, depth, best_move):
        self.table[key] = {'value': value, 'depth': depth, 'best_move': best_move}

    def get(self, key):
        return self.table.get(key, None)

    def log_table(self):
        print("[INFO] Popunjeni unosi transpozicione tabele:")
        for key, entry in self.table.items():
            print(f"State:\n{key}")
            print(f"Value: {entry['value']}, Depth: {entry['depth']}, Best Move: {entry['best_move']}")
matrix = [
    [3, 4, 5, 7, 5, 4, 3],  # Red 0
    [4, 6, 8, 10, 8, 6, 4],  # Red 1
    [5, 8, 11, 13, 11, 8, 5],  # Red 2
    [5, 8, 11, 13, 11, 8, 5],  # Red 3
    [4, 6, 8, 10, 8, 6, 4],  # Red 4
    [3, 4, 5, 7, 5, 4, 3]  # Red 5
]

transposed_matrix = [
    [3, 4, 5, 5, 4, 3],  # Kolona 0
    [4, 6, 8, 8, 6, 4],  # Kolona 1
    [5, 8, 11, 11, 8, 5],  # Kolona 2
    [7, 10, 13, 13, 10, 7],  # Kolona 3
    [5, 8, 11, 11, 8, 5],  # Kolona 4
    [4, 6, 8, 8, 6, 4],  # Kolona 5
    [3, 4, 5, 5, 4, 3]  # Kolona 6
]

def evaluate_horizontals(state, player, opponent):
   
    score = 0

    for row in range(7):  # Prolazimo kroz 6 redova
        for col in range(3):  # Samo do kolone 3 jer nam treba 4 u nizu (0-3)
            # Četvorka u horizontalnom redu
            segment = [(1 << (col + i + row * 6)) & state.get_checkers(player) for i in range(4)]
            opponent_segment = [(1 << (col + i + row * 6)) & state.get_checkers(opponent) for i in range(4)]
            
            # Pozivanje funkcije evaluate_segment da proceni ovaj segment
            score += evaluate_segment(segment, opponent_segment)

    return score

def evaluate_verticals(state, player, opponent):
    
    score = 0

    for col in range(6):  # Prolazimo kroz 6 kolona (0-5)
        for row in range(4):  # Prolazimo samo kroz prva tri reda (jer nam treba 4 u nizu vertikalno)
            # Četvorka u vertikalnom redu
            segment = [(1 << (col + (row + i) * 6)) & state.get_checkers(player) for i in range(4)]
            opponent_segment = [(1 << (col + (row + i) * 6)) & state.get_checkers(opponent) for i in range(4)]
            
            # Pozivanje funkcije evaluate_segment da proceni ovaj segment
            score += evaluate_segment(segment, opponent_segment)

    return score

def evaluate_diagonal_fours_anti(state, player, opponent):
    score = 0

    for row in range(4):  # Prolazimo kroz prva tri reda (0-2), jer dijagonale idu gore
        for col in range(3, 6):  # Prolazimo kroz kolone 3 do 5, jer nam treba 4 u nizu dijagonalno
            # Četvorka u dijagonalnom redu (anti-dijagonalne linije kao "/")
            segment = [(1 << ((col - i) + (row + i) * 6)) & state.get_checkers(player) for i in range(4)]
            opponent_segment = [(1 << ((col - i) + (row + i) * 6)) & state.get_checkers(opponent) for i in range(4)]
            
            # Pozivanje funkcije evaluate_segment da proceni ovaj segment
            score += evaluate_segment(segment, opponent_segment)

    return score

def evaluate_diagonal_fours_main(state, player, opponent):
   
    score = 0

    for row in range(4):  # Prolazimo kroz prva tri reda (0-2), jer dijagonale idu gore
        for col in range(3):  # Prolazimo kroz kolone 0 do 3, jer nam treba 4 u nizu dijagonalno
            # Četvorka u dijagonalnom redu (glavne dijagonalne linije kao "\")
            segment = [(1 << ((col + i) + (row + i) * 6)) & state.get_checkers(player) for i in range(4)]
            opponent_segment = [(1 << ((col + i) + (row + i) * 6)) & state.get_checkers(opponent) for i in range(4)]
            
            # Pozivanje funkcije evaluate_segment da proceni ovaj segment
            score += evaluate_segment(segment, opponent_segment)

    return score

def evaluate_lines(state, player, opponent):
    score = 0
    
    score=evaluate_horizontals(state,player,opponent)+evaluate_verticals(state,player,opponent)+evaluate_diagonal_fours_main(state,player,opponent)+evaluate_diagonal_fours_anti(state,player,opponent)
    return score


def evaluate_segment(segment, opponent_segment):
    score = 0

    # Broji koliko žetona ima igrač i koliko protivnik u segmentu
    player_count = sum([1 for s in segment if s != 0])
    opponent_count = sum([1 for o in opponent_segment if o != 0])

    # Provera za igrača (dodela poena za 2 ili 3 žetona u segmentu)
    if opponent_count == 0:  # Protivnik nema žetona u segmentu
        if player_count == 3:  # Igrač ima 3 žetona
            score += 11
        elif player_count == 2:  # Igrač ima 2 žetona
            score += 3

    # Provera za protivnika (oduzimanje poena za 2 ili 3 žetona protivnika)
    if player_count == 0:  # Igrač nema žetona u segmentu
        if opponent_count == 3:  # Protivnik ima 3 žetona
            score -= 11
        elif opponent_count == 2:  # Protivnik ima 2 žetona
            score -= 3

    return score

class Agent:
    ident = 0

    def __init__(self):
        self.id = Agent.ident
        Agent.ident += 1

    def get_chosen_column(self, state, max_depth):
        pass


class Human(Agent):
    pass

class AlphaBetaAgent(Agent):
    def __init__(self):
        super().__init__()  # Pozivanje konstruktora Agent klase
        self.state_count = 0  # Brojač stanja kroz koja je agent prošao

    def get_chosen_column(self, state, max_depth):
        """
        Funkcija za izbor kolone, uzimajući u obzir vreme i dubinu pretrage.
        Takođe ispisuje broj stanja i vreme potrebno za donošenje odluke.
        """
        start_time = time.time()  # Zabeleži početno vreme
        best_move = None
        self.state_count = 0  # Resetuj brojač pre početka pretrage

        best_move, _ = self.alpha_beta(state, max_depth, -math.inf, math.inf, True)  # Agent je minimizing player
            

        # Izračunaj proteklo vreme
        end_time = time.time()
        time_taken = end_time - start_time  # Vreme u sekundama

        # Ispiši broj stanja kroz koja je agent prošao i vreme
        print(f"Agent je prošao kroz {self.state_count} stanja do dubine {max_depth}.")
        print(f"Vreme potrebno za donošenje odluke: {time_taken:.4f} sekundi.")
        
        return best_move

    def alpha_beta(self, state, depth, alpha, beta, maximizing_player):
        """
        Alfa-beta pretraga, sa brojačem stanja kroz koja agent prolazi.
        """
        # Povećaj broj stanja svaki put kada se funkcija pozove
        self.state_count += 1

        # Proveri terminalno stanje
        game_status = State.get_state_status(state)

        if depth == 0 or game_status is not None:
            return None, self.evaluate_state(state)

        valid_moves = State.get_possible_columns(state)
        if maximizing_player:  # Protivnik igra, pokušava da maksimizuje
            value = -math.inf
            best_move = random.choice(valid_moves)
            for col in valid_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, False)  # Agentov potez sledeći
                if new_score > value:
                    value = new_score
                    best_move = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value
        else:  # Agent igra, pokušava da minimizuje
            value = math.inf
            best_move = random.choice(valid_moves)
            for col in valid_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, True)  # Protivnikov potez sledeći
                if new_score < value:
                    value = new_score
                    best_move = col
                beta = min(beta, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value

    def evaluate_state(self, state):
        """
        Funkcija za procenu stanja igre.
        Agent uvek igra kao drugi (žuti), pa se prilagođavamo tome.
        """
        game_status = State.get_state_status(state)

        # Provera terminalnog stanja
        if game_status == State.RED:
            return 10000  # Pobeda za crvene (protivnik)
        elif game_status == State.YEL:
            return -10000  # Pobeda za žute (agenta)
        elif game_status == State.DRAW:
            return 0  # Nerešeno

        # Ako nije terminalno stanje, koristi heurističku evaluaciju
        return self.heuristic_evaluation(state)
    

    def heuristic_evaluation(self, state):
        """
        Heuristička evaluacija koja ocenjuje sve linije (horizontalne, vertikalne, dijagonalne) za igrača i protivnika.
        Nagrađuje pravljenje novih linija i blokiranje protivničkih.
        """
        score = 0

        player = State.RED  # Agent je crveni
        opponent = State.YEL  # Protivnik je žuti

        for row in range(config.N):
            for col in range(config.M):
                if state.get_checkers(player) & (1 << (col + row * config.M)):
                    # Ako agent postavlja žeton - dodaj vrednost polja
                    score += transposed_matrix[row][col]
                elif state.get_checkers(opponent) & (1 << (col + row * config.M)):
                    # Ako protivnik postavlja žeton - oduzmi vrednost polja
                    score -= transposed_matrix[row][col]

        return 0
    

class MinimaxAgent(Agent):
    def __init__(self):
        super().__init__()
        self.state_count = 0  # Brojač stanja kroz koja je agent prošao

    def get_chosen_column(self, state, max_depth):
        """
        Funkcija za izbor kolone koristeći Minimax algoritam do zadate dubine.
        Takođe ispisuje broj stanja i vreme potrebno za donošenje odluke.
        """
        start_time = time.time()  # Zabeleži početno vreme
        self.state_count = 0  # Resetuj brojač pre početka pretrage

        # Pokreni Minimax pretragu samo jednom sa zadatom dubinom
        best_move, _ = self.minimax(state, max_depth, False)  # Agent je minimizing player

        # Izračunaj proteklo vreme
        end_time = time.time()
        time_taken = end_time - start_time  # Vreme u sekundama

        # Ispiši broj stanja kroz koja je agent prošao i vreme
        print(f"Minimax agent je prošao kroz {self.state_count} stanja do dubine {max_depth}.")
        print(f"Vreme potrebno za donošenje odluke: {time_taken:.4f} sekundi.")

        return best_move

    def minimax(self, state, depth, maximizing_player):
        """
        Minimax pretraga bez odsecanja kroz moguća stanja igre.
        """
        # Povećaj broj stanja svaki put kada se funkcija pozove
        self.state_count += 1

        # Proveri terminalno stanje
        game_status = State.get_state_status(state)

        if depth == 0 or game_status is not None:
            return None, self.evaluate_state(state)

        valid_moves = State.get_possible_columns(state)
        if maximizing_player:  # Protivnik igra, pokušava da maksimizuje
            value = -math.inf
            best_move = random.choice(valid_moves)
            for col in valid_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.minimax(new_state, depth - 1, False)  # Agentov potez sledeći
                if new_score > value:
                    value = new_score
                    best_move = col
            return best_move, value
        else:  # Agent igra, pokušava da minimizuje
            value = math.inf
            best_move = random.choice(valid_moves)
            for col in valid_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.minimax(new_state, depth - 1, True)  # Protivnikov potez sledeći
                if new_score < value:
                    value = new_score
                    best_move = col
            return best_move, value

    def evaluate_state(self, state):
        """
        Funkcija za procenu stanja igre.
        Agent uvek igra kao drugi (žuti), pa se prilagođavamo tome.
        """
        game_status = State.get_state_status(state)

        # Provera terminalnog stanja
        if game_status == State.RED:
            return math.inf  # Pobeda za crvene (protivnik)
        elif game_status == State.YEL:
            return -math.inf  # Pobeda za žute (agenta)
        elif game_status == State.DRAW:
            return 0  # Nerešeno

        # Ako nije terminalno stanje, koristi heurističku evaluaciju
        return self.heuristic_evaluation(state)

    def heuristic_evaluation(self, state):
            """
            Heuristička evaluacija koja ocenjuje sve linije (horizontalne, vertikalne, dijagonalne) za igrača i protivnika.
            Nagrađuje pravljenje novih linija i blokiranje protivničkih.
            """
            score = 0

            player = State.RED  # Agent je crveni
            opponent = State.YEL  # Protivnik je žuti

            # Oceni horizontalne linije za igrača i protivnika
            score += evaluate_lines(state, player, opponent)

            return score
        
   
class AlphaBetaOptimizedAgent(Agent):
    def __init__(self):
        super().__init__()
        self.state_count = 0  # Brojač stanja kroz koja je agent prošao

    def get_chosen_column(self, state, max_depth):
        """
        Funkcija za izbor kolone, uzimajući u obzir vreme i dubinu pretrage.
        Takođe ispisuje broj stanja i vreme potrebno za donošenje odluke.
        """
        start_time = time.time()  # Zabeleži početno vreme
        best_move = None
        self.state_count = 0  # Resetuj brojač pre početka pretrage

        best_move, _ = self.alpha_beta(state, max_depth, -math.inf, math.inf, True)
        # Izračunaj proteklo vreme
        end_time = time.time()
        time_taken = end_time - start_time  # Vreme u sekundama

        # Ispiši broj stanja kroz koja je agent prošao i vreme
        print(f"Agent je prošao kroz {self.state_count} stanja do dubine {max_depth}.")
        print(f"Vreme potrebno za donošenje odluke: {time_taken:.4f} sekundi.")
        
        return best_move

    def alpha_beta(self, state, depth, alpha, beta, maximizing_player):
        """
        Alfa-beta pretraga, sa brojačem stanja kroz koja agent prolazi i preferiranjem centralnih poteza.
        """
        # Povećaj broj stanja svaki put kada se funkcija pozove
        self.state_count += 1

        # Proveri terminalno stanje
        game_status = State.get_state_status(state)

        if depth == 0 or game_status is not None:
            return None, self.evaluate_state(state)

        # Preferirani redosled kolona: 4-3-5-2-6-1-7 (indeksi počinju od 0)
        preferred_order = [3, 2, 4, 1, 5, 0, 6]

        # Filtriraj validne poteze prema preferiranom redosledu
        valid_moves = State.get_possible_columns(state)

        ordered_moves = [col for col in preferred_order if col in valid_moves]

        if maximizing_player:  # Protivnik igra, pokušava da maksimizuje
            value = -math.inf
            best_move = random.choice(ordered_moves)
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, False)  # Agentov potez sledeći
                if new_score > value:
                    value = new_score
                    best_move = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value
        else:  # Agent igra, pokušava da minimizuje
            value = math.inf
            best_move = random.choice(ordered_moves)
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, True)  # Protivnikov potez sledeći
                if new_score < value:
                    value = new_score
                    best_move = col
                beta = min(beta, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value

    def evaluate_state(self, state):
        """
        Funkcija za procenu stanja igre.
        Agent uvek igra kao drugi (žuti), pa se prilagođavamo tome.
        """
        game_status = State.get_state_status(state)

        # Provera terminalnog stanja
        if game_status == State.RED:
            return +math.inf  # Pobeda za crvene (protivnik)
        elif game_status == State.YEL:
            return -math.inf  # Pobeda za žute (agenta)
        elif game_status == State.DRAW:
            return 0  # Nerešeno

        # Ako nije terminalno stanje, koristi heurističku evaluaciju
        return self.heuristic_evaluation(state)

    def heuristic_evaluation(self, state):
        """
        Heuristička evaluacija koja ocenjuje sve linije (horizontalne, vertikalne, dijagonalne) za igrača i protivnika.
        Nagrađuje pravljenje novih linija i blokiranje protivničkih.
        """
        score = 0

        player = State.RED  # Agent je crveni
        opponent = State.YEL  # Protivnik je žuti

        # Oceni horizontalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='horizontal')

        # Oceni vertikalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='vertical')

        # Oceni dijagonalne linije za igrača i protivnika (glavna dijagonala)
        score += evaluate_lines(state, player, opponent, line_type='main_diagonal')

        # Oceni anti-dijagonalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='anti_diagonal')

        return score

    
    
class AlphaBetaMaxAgent(Agent):
    def __init__(self):
        super().__init__()
        self.state_count = 0  # Brojač stanja kroz koja je agent prošao

    def get_chosen_column(self, state, max_depth=6):
        """
        Funkcija za izbor kolone, uzimajući u obzir vreme i dubinu pretrage.
        Takođe ispisuje broj stanja i vreme potrebno za donošenje odluke.
        """
        start_time = time.time()  # Zabeleži početno vreme
        best_move = None
        self.state_count = 0  # Resetuj brojač pre početka pretrage

        
        best_move, _ = self.alpha_beta(state, max_depth, -math.inf, math.inf, True) 

        # Izračunaj proteklo vreme
        end_time = time.time()
        time_taken = end_time - start_time  # Vreme u sekundama

        # Ispiši broj stanja kroz koja je agent prošao i vreme
        print(f"Max agent je prošao kroz {self.state_count} stanja do dubine {max_depth}.")
        print(f"Vreme potrebno za donošenje odluke: {time_taken:.4f} sekundi.")
        
        return best_move

    def alpha_beta(self, state, depth, alpha, beta, maximizing_player):
        """
        Alfa-beta pretraga, sa brojačem stanja kroz koja agent prolazi.
        """
        # Povećaj broj stanja svaki put kada se funkcija pozove
        self.state_count += 1

        # Proveri terminalno stanje
        game_status = State.get_state_status(state)

        if depth == 0 or game_status is not None:
            return None, self.evaluate_state(state)

        valid_moves = State.get_possible_columns(state)
        if maximizing_player:  # Agent igra, pokušava da maksimizuje
            value = -math.inf
            best_move = random.choice(valid_moves)
            for col in valid_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, False)  # Protivnikov potez sledeći
                if new_score > value:
                    value = new_score
                    best_move = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value
        else:  # Protivnik igra, pokušava da minimizuje
            value = math.inf
            best_move = random.choice(valid_moves)
            for col in valid_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, True)  # Agentov potez sledeći
                if new_score < value:
                    value = new_score
                    best_move = col
                beta = min(beta, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value

    def evaluate_state(self, state):
        """
        Funkcija za procenu stanja igre.
        Agent uvek igra kao prvi (crveni), pa se prilagođavamo tome.
        """
        game_status = State.get_state_status(state)

        # Provera terminalnog stanja
        if game_status == State.RED:
            return math.inf  # Pobeda za crvene (agenta)
        elif game_status == State.YEL:
            return -math.inf  # Pobeda za žute (protivnika)
        elif game_status == State.DRAW:
            return 0  # Nerešeno

        # Ako nije terminalno stanje, koristi heurističku evaluaciju
        return self.heuristic_evaluation(state)

    def heuristic_evaluation(self, state):
        """
        Heuristička evaluacija koja daje bodove na osnovu pozicija na tabli.
        Agent igra kao crveni (prvi igrač), koristi matricu težina da oceni vrednost polja.
        """
        score = 0

        player = State.RED  # Agent je crveni
        opponent = State.YEL  # Protivnik je žuti


        for row in range(config.N):
            for col in range(config.M):
                if state.get_checkers(player) & (1 << (col + row * config.M)):
                    # Ako agent postavlja žeton - dodaj vrednost polja
                    score += transposed_matrix[row][col]
                elif state.get_checkers(opponent) & (1 << (col + row * config.M)):
                    # Ako protivnik postavlja žeton - oduzmi vrednost polja
                    score -= transposed_matrix[row][col]
        # Oceni horizontalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='horizontal')

        # Oceni vertikalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='vertical')

        # Oceni dijagonalne linije za igrača i protivnika (glavna dijagonala)
        score += evaluate_lines(state, player, opponent, line_type='main_diagonal')

        # Oceni anti-dijagonalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='anti_diagonal')

        return score
    
class NegascoutAgentBEST(Agent):
    def __init__(self):
        super().__init__()
        self.state_count = 0  # Brojač stanja kroz koja je agent prošao

    def get_chosen_column(self, state, max_depth):

        start_time = time.time()  # Zabeleži početno vreme
        best_move = None
        self.state_count = 0  # Resetuj brojač pre početka pretrage
        self.full_search_count = 0  # Resetuj brojač punih pretraga

        # Pokreni Negascout pretragu sa zadatom maksimalnom dubinom
        print(state)
        # Poziv funkcije
        print(evaluate_lines(state, State.RED, State.YEL))
        best_move, _ = self.negascout(state, max_depth, -math.inf, math.inf, True)  # Agent je maximizing player

        # Izračunaj proteklo vreme
        end_time = time.time()
        time_taken = end_time - start_time  # Vreme u sekundama

        # Ispiši broj stanja, vreme i broj punih pretraga
        print(f"Negascout agent je prošao kroz {self.state_count} stanja do dubine {max_depth}.")
        print(f"Puna pretraga je izvršena {self.full_search_count} puta.")
        print(f"Vreme potrebno za donošenje odluke: {time_taken:.4f} sekundi.")

        return best_move
    
    def negascout(self, state, depth, alpha, beta, maximizing_player):
        
        self.state_count += 1  # Brojač stanja kroz koja prolazimo
        if not hasattr(self, 'full_search_count'):
            self.full_search_count = 0  # Inicijalizuj brojač punih pretraga

        # Proveri terminalno stanje ili maksimalnu dubinu
        game_status = state.get_state_status()
        if depth == 0 or game_status is not None:
            return None, self.evaluate_state(state)  # Kada je terminalno stanje ili dostignuta dubina

        best_move = None
        score = -math.inf if maximizing_player else math.inf  # Postavi početni score

        valid_moves = state.get_possible_columns()  # Svi validni potezi

        preferred_order = [3, 2, 4, 1, 5, 0, 6]

        # Filtriraj validne poteze prema preferiranom redosledu
        valid_moves = State.get_possible_columns(state)

        ordered_moves = [col for col in preferred_order if col in valid_moves]

        for i, col in enumerate(ordered_moves):
            new_state = state.generate_successor_state(col)  # Generiši sledeće stanje igre

            if i == 0:
                # Prvi potez koristi puni prozor kao u alfa-beta pretrazi
                _, new_score = self.negascout(new_state, depth - 1, alpha, beta, not maximizing_player)
            else:
                # Svi ostali potezi koriste null window pretragu (uski prozor)
                _, new_score = self.negascout(new_state, depth - 1, alpha, alpha + 1, not maximizing_player)

                # Ako pretraga sa uskim prozorom ne uspe (fail-high), pokreni punu pretragu
                if alpha < new_score < beta:
                    self.full_search_count += 1  # Povećaj brojač punih pretraga
                    _, new_score = self.negascout(new_state, depth - 1, alpha, beta, not maximizing_player)

            # Ažuriraj rezultat na osnovu toga da li agent maksimizuje ili minimizuje
            if maximizing_player:
                if new_score > score:
                    score = new_score
                    best_move = col
                alpha = max(alpha, score)  # Ažuriraj alpha vrednost
            else:
                if new_score < score:
                    score = new_score
                    best_move = col
                beta = min(beta, score)  # Ažuriraj beta vrednost

            # Alfa-beta orezivanje
            if alpha >= beta:
                break  # Ako se dostigne orezivanje, prekini pretragu

        if best_move is None:
            raise Exception('Negascout nije pronašao validan potez!')

        return best_move, score

    def evaluate_state(self, state):
        
        game_status = state.get_state_status()

        # Provera terminalnog stanja
        if game_status == State.RED:
            return 10000  # Pobeda za crvene (protivnik)
        elif game_status == State.YEL:
            return -10000  # Pobeda za žute (agenta)
        elif game_status == State.DRAW:
            return 0  # Nerešeno

        # Ako nije terminalno stanje, koristi heurističku evaluaciju
        return self.heuristic_evaluation(state)
    
    def heuristic_evaluation(self, state):
        
        score = 0

        player = State.RED  # Agent je crveni
        opponent = State.YEL  # Protivnik je žuti

        score += evaluate_lines(state, player, opponent)

        return score


class AlphaBetaTransposeAgent(Agent):
    def __init__(self):
        super().__init__()
        self.state_count = 0  # Brojač stanja kroz koja je agent prošao
        self.transposition_table = TranspositionTable()  # Inicijalizuj transpozicionu tabelu

    def get_chosen_column(self, state, max_depth):
        """
        Funkcija za izbor kolone, uzimajući u obzir vreme i dubinu pretrage.
        Takođe ispisuje broj stanja i vreme potrebno za donošenje odluke.
        """
        start_time = time.time()  # Zabeleži početno vreme
        best_move = None
        self.state_count = 0  # Resetuj brojač pre početka pretrage

        best_move, _ = self.alpha_beta(state, max_depth, -math.inf, math.inf, True)  # Agent je minimizing player

        # Izračunaj proteklo vreme
        end_time = time.time()
        time_taken = end_time - start_time  # Vreme u sekundama

        # Ispiši broj stanja kroz koja je agent prošao i vreme
        print(f"Agent je prošao kroz {self.state_count} stanja do dubine {max_depth}.")
        print(f"Vreme potrebno za donošenje odluke: {time_taken:.4f} sekundi.")
        #self.log_transposition_table()
        return best_move

    def alpha_beta(self, state, depth, alpha, beta, maximizing_player):
        """
        Alfa-beta pretraga sa transpozicionom tabelom. Ako stanje već postoji u transpozicionoj tabeli
        i pretraženo je do dovoljne dubine, koristi sačuvane vrednosti.
        """
        # Povećaj broj stanja svaki put kada se funkcija pozove
        self.state_count += 1

        # Proveri terminalno stanje
        game_status = State.get_state_status(state)

        if depth == 0 or game_status is not None:
            value = self.evaluate_state(state)
            # Vraća None za best_move jer smo na terminalnom čvoru ili dostignutoj dubini
            return None, value

        # Proveri transpozicionu tabelu pre pretrage
        transposition_entry = self.transposition_table.get(state)
        if transposition_entry is not None:
            saved_value, saved_depth, saved_best_move = transposition_entry
            # Ako je stanje već pretraženo do dovoljne dubine, koristi sačuvane vrednosti
            if saved_depth >= depth:
                return saved_best_move, saved_value

        # Preferirani redosled kolona: 4-3-5-2-6-1-7 (indeksi počinju od 0)
        preferred_order = [3, 2, 4, 1, 5, 0, 6]

        # Filtriraj validne poteze prema preferiranom redosledu
        valid_moves = State.get_possible_columns(state)
        ordered_moves = [col for col in preferred_order if col in valid_moves]

        best_move = None
        cutoff_occurred = False  # Zastavica za odsecanje

        if maximizing_player:  # Protivnik igra, pokušava da maksimizuje
            value = -math.inf
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, False)  # Agentov potez sledeći
                if new_score > value:
                    value = new_score
                    best_move = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    cutoff_occurred = True  # Oznaka da je došlo do alfa-beta odsecanja
                    break  # Alfa-beta odsecanje
        else:  # Agent igra, pokušava da minimizuje
            value = math.inf
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, True)  # Protivnikov potez sledeći
                if new_score < value:
                    value = new_score
                    best_move = col
                beta = min(beta, value)
                if alpha >= beta:
                    cutoff_occurred = True  # Oznaka da je došlo do alfa-beta odsecanja
                    break  # Alfa-beta odsecanje

        # Sačuvaj vrednost, dubinu i najbolji potez u transpozicionu tabelu
        # Sačuvaj samo ako NIJE došlo do odsecanja
        if not cutoff_occurred:
            self.transposition_table.put(state, value, depth, best_move)

        return best_move, value

    def evaluate_state(self, state):
        """
        Funkcija za procenu stanja igre.
        Agent uvek igra kao drugi (žuti), pa se prilagođavamo tome.
        """
        game_status = State.get_state_status(state)

        # Provera terminalnog stanja
        if game_status == State.RED:
            return 100000  # Pobeda za crvene (protivnik)
        elif game_status == State.YEL:
            return -100000  # Pobeda za žute (agenta)
        elif game_status == State.DRAW:
            return 0  # Nerešeno

        # Ako nije terminalno stanje, koristi heurističku evaluaciju
        return self.heuristic_evaluation(state)

    def heuristic_evaluation(self, state):
        """
        Heuristička evaluacija koja daje bodove na osnovu pozicija na tabli.
        Agent igra kao crveni (prvi igrač), koristi matricu težina da oceni vrednost polja.
        """
        score = 0

        player = State.RED  # Agent je crveni
        opponent = State.YEL  # Protivnik je žuti

        # Prođi kroz sva polja i oceni ih na osnovu matrice težina
        for row in range(config.N):
            for col in range(config.M):
                if state.get_checkers(player) & (1 << (col + row * config.M)):
                    # Ako agent postavlja žeton - dodaj vrednost polja
                    score += transposed_matrix[row][col]
                elif state.get_checkers(opponent) & (1 << (col + row * config.M)):
                    # Ako protivnik postavlja žeton - oduzmi vrednost polja
                    score -= transposed_matrix[row][col]
        # Oceni horizontalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='horizontal')

        # Oceni vertikalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='vertical')

        # Oceni dijagonalne linije za igrača i protivnika (glavna dijagonala)
        score += evaluate_lines(state, player, opponent, line_type='main_diagonal')

        # Oceni anti-dijagonalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='anti_diagonal')

        return score

class MTDFAgent(Agent):
    def __init__(self, transposition_table_size=100000):
        super().__init__()
        self.transposition_table = TranspositionTable()  # Inicijalizacija tabele
        self.state_count = 0

    def get_chosen_column(self, state, max_depth):
        """
        Glavna funkcija agenta za odabir poteza.
        """
        # Proveri da li postoji ranije pretraženo stanje u transpozicionoj tabeli
        transposition_entry = self.transposition_table.get(state)
        
        if transposition_entry is not None:
            # Ako postoji unos u tabeli, koristi vrednost iz nje
            f = transposition_entry['value']
        else:
            # Ako ne postoji, koristi heurističku procenu stanja
            f = self.evaluate_state(state)
        
        best_value = self.mtdf(state, f, max_depth)
        #self.log_transposition_table()

        # Pronađi najbolji potez iz transpozicione tabele
        transposition_entry = self.transposition_table.get(state)
        
        if transposition_entry is not None:
            best_move = transposition_entry['best_move']
        else:
            # Ako ne postoji unos u tabeli, treba nekako obraditi taj slučaj
            print("Transposition table entry not found for this state.")
            best_move = None  # Ili odaberi neki zadani potez ili se vrati na osnovu stanja

        return best_move

    def mtdf(self, state, f, depth):
        """
        MTD(f) algoritam sa transpozicionom tabelom.
        """
        g = f
        lower_bound = -math.inf
        upper_bound = math.inf

        while lower_bound < upper_bound:
            if g == lower_bound:
                beta = g + 1
            else:
                beta = g

            g = self.alpha_beta(state, depth, beta - 1, beta, True)[1]

            if g < beta:
                upper_bound = g
            else:
                lower_bound = g

        return g

    def alpha_beta(self, state, depth, alpha, beta, maximizing_player):
        """
        Alfa-beta pretraga sa transpozicionom tabelom. Ako stanje već postoji u transpozicionoj tabeli
        i pretraženo je do dovoljne dubine, koristi sačuvane vrednosti.
        """
        # Povećaj broj stanja svaki put kada se funkcija pozove
        self.state_count += 1

        # Proveri terminalno stanje
        game_status = State.get_state_status(state)

        if depth == 0 or game_status is not None:
            value = self.alpha_beta_heuristic(state, 3, -math.inf, math.inf, False)[1]
            # Vraća None za best_move jer smo na terminalnom čvoru ili dostignutoj dubini
            return None, value

         # Proveri transpozicionu tabelu pre pretrage
        transposition_entry = self.transposition_table.get(state)
        if transposition_entry is not None: 
            print(transposition_entry)
        if transposition_entry is not None:
            saved_value = transposition_entry.get('value')
            saved_depth = transposition_entry.get('depth')
            saved_best_move = transposition_entry.get('best_move')
            # Ako je stanje već pretraženo do dovoljne dubine, koristi sačuvane vrednosti
            if saved_depth >= depth:
                return saved_best_move, saved_value

        # Preferirani redosled kolona: 4-3-5-2-6-1-7 (indeksi počinju od 0)
        preferred_order = [3, 2, 4, 1, 5, 0, 6]

        # Filtriraj validne poteze prema preferiranom redosledu
        valid_moves = State.get_possible_columns(state)
        ordered_moves = [col for col in preferred_order if col in valid_moves]

        best_move = None
        cutoff_occurred = False  # Zastavica za odsecanje

        if maximizing_player:  # Protivnik igra, pokušava da maksimizuje
            value = -math.inf
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, True)  # Agentov potez sledeći
                if new_score > value:
                    value = new_score
                    best_move = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    cutoff_occurred = True  # Oznaka da je došlo do alfa-beta odsecanja
                    break  # Alfa-beta odsecanje
        else:  # Agent igra, pokušava da minimizuje
            value = math.inf
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, True)  # Protivnikov potez sledeći
                if new_score < value:
                    value = new_score
                    best_move = col
                beta = min(beta, value)
                if alpha >= beta:
                    cutoff_occurred = True  # Oznaka da je došlo do alfa-beta odsecanja
                    break  # Alfa-beta odsecanje

        # Sačuvaj vrednost, dubinu i najbolji potez u transpozicionu tabelu
        # Sačuvaj samo ako NIJE došlo do odsecanja
        if not cutoff_occurred:
            self.transposition_table.put(state, value, depth, best_move)

        return best_move, value
    
    def alpha_beta_heuristic(self, state, depth, alpha, beta, maximizing_player):
        """
        Alfa-beta pretraga, sa brojačem stanja kroz koja agent prolazi i preferiranjem centralnih poteza.
        """
        # Povećaj broj stanja svaki put kada se funkcija pozove
        self.state_count += 1

        # Proveri terminalno stanje
        game_status = State.get_state_status(state)

        if depth == 0 or game_status is not None:
            return None, self.evaluate_state(state)

        # Preferirani redosled kolona: 4-3-5-2-6-1-7 (indeksi počinju od 0)
        preferred_order = [3, 2, 4, 1, 5, 0, 6]

        # Filtriraj validne poteze prema preferiranom redosledu
        valid_moves = State.get_possible_columns(state)

        ordered_moves = [col for col in preferred_order if col in valid_moves]

        if maximizing_player:  # Protivnik igra, pokušava da maksimizuje
            value = -math.inf
            best_move = random.choice(ordered_moves)
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta_heuristic(new_state, depth - 1, alpha, beta, False)  # Agentov potez sledeći
                if new_score > value:
                    value = new_score
                    best_move = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value
        else:  # Agent igra, pokušava da minimizuje
            value = math.inf
            best_move = random.choice(ordered_moves)
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta_heuristic(new_state, depth - 1, alpha, beta, True)  # Protivnikov potez sledeći
                if new_score < value:
                    value = new_score
                    best_move = col
                beta = min(beta, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value

    def evaluate_state(self, state):
        """
        Funkcija za procenu stanja igre.
        Agent uvek igra kao drugi (žuti), pa se prilagođavamo tome.
        """
        game_status = State.get_state_status(state)

        # Provera terminalnog stanja
        if game_status == State.RED:
            return -math.inf  # Pobeda za crvene (protivnik)
        elif game_status == State.YEL:
            return +math.inf  # Pobeda za žute (agenta)
        elif game_status == State.DRAW:
            return 0  # Nerešeno

        # Ako nije terminalno stanje, koristi heurističku evaluaciju
        return self.heuristic_evaluation(state)

    def heuristic_evaluation(self, state):
        """
        Heuristička evaluacija koja ocenjuje sve linije (horizontalne, vertikalne, dijagonalne) za igrača i protivnika.
        Nagrađuje pravljenje novih linija i blokiranje protivničkih.
        """
        score = 0

        player = State.RED  # Agent je crveni
        opponent = State.YEL  # Protivnik je žuti

        # Oceni horizontalne linije za igrača i protivnika
        score -= evaluate_lines(state, player, opponent, line_type='horizontal')

        # Oceni vertikalne linije za igrača i protivnika
        score -= evaluate_lines(state, player, opponent, line_type='vertical')

        # Oceni dijagonalne linije za igrača i protivnika (glavna dijagonala)
        score -= evaluate_lines(state, player, opponent, line_type='main_diagonal')

        # Oceni anti-dijagonalne linije za igrača i protivnika
        score -= evaluate_lines(state, player, opponent, line_type='anti_diagonal')

        return score
    
    def log_transposition_table(self):
        """
        Ispisuje sadržaj transpozicione tabele u čitljivom formatu.
        """
        print("[INFO] Popunjeni unosi transpozicione tabele:")
        for key, entry in self.transposition_table.table.items():
            # Ispisivanje vizualnog prikaza stanja, koristi metodu __str__ ako postoji za klasu State
            print(f"State:\n {key}")  # Ovo će koristiti direktan prikaz stanja ako je state kao ključ
            print(f"Value: {entry['value']}, Depth: {entry['depth']}, Best Move: {entry['best_move']}")
            print("-" * 30)  # Separator između stanja za bolji pregled

class AlphaBetaNaAlphaBeta(Agent):
    def __init__(self):
        super().__init__()
        self.state_count = 0  # Brojač stanja kroz koja je agent prošao

    def get_chosen_column(self, state, max_depth):
        """
        Funkcija za izbor kolone, uzimajući u obzir vreme i dubinu pretrage.
        Takođe ispisuje broj stanja i vreme potrebno za donošenje odluke.
        """
        start_time = time.time()  # Zabeleži početno vreme
        best_move = None
        self.state_count = 0  # Resetuj brojač pre početka pretrage

        best_move, _ = self.alpha_beta(state, max_depth, -math.inf, math.inf, True)
        # Izračunaj proteklo vreme
        end_time = time.time()
        time_taken = end_time - start_time  # Vreme u sekundama

        # Ispiši broj stanja kroz koja je agent prošao i vreme
        print(f"Agent je prošao kroz {self.state_count} stanja do dubine {max_depth}.")
        print(f"Vreme potrebno za donošenje odluke: {time_taken:.4f} sekundi.")
        
        return best_move

    def alpha_beta(self, state, depth, alpha, beta, maximizing_player):
        """
        Alfa-beta pretraga, sa brojačem stanja kroz koja agent prolazi i preferiranjem centralnih poteza.
        """
        # Povećaj broj stanja svaki put kada se funkcija pozove
        self.state_count += 1

        # Proveri terminalno stanje
        game_status = State.get_state_status(state)

        if depth == 0 or game_status is not None:
            return None, self.alpha_beta_heuristic(state, 3, -math.inf, math.inf, True)[1]

        # Preferirani redosled kolona: 4-3-5-2-6-1-7 (indeksi počinju od 0)
        preferred_order = [3, 2, 4, 1, 5, 0, 6]

        # Filtriraj validne poteze prema preferiranom redosledu
        valid_moves = State.get_possible_columns(state)

        ordered_moves = [col for col in preferred_order if col in valid_moves]

        if maximizing_player:  # Protivnik igra, pokušava da maksimizuje
            value = -math.inf
            best_move = random.choice(ordered_moves)
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, False)  # Agentov potez sledeći
                if new_score > value:
                    value = new_score
                    best_move = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value
        else:  # Agent igra, pokušava da minimizuje
            value = math.inf
            best_move = random.choice(ordered_moves)
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, True)  # Protivnikov potez sledeći
                if new_score < value:
                    value = new_score
                    best_move = col
                beta = min(beta, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value
        
    def alpha_beta_heuristic(self, state, depth, alpha, beta, maximizing_player):
        """
        Alfa-beta pretraga, sa brojačem stanja kroz koja agent prolazi i preferiranjem centralnih poteza.
        """
        # Povećaj broj stanja svaki put kada se funkcija pozove
        self.state_count += 1

        # Proveri terminalno stanje
        game_status = State.get_state_status(state)

        if depth == 0 or game_status is not None:
            return None, self.evaluate_state(state)

        # Preferirani redosled kolona: 4-3-5-2-6-1-7 (indeksi počinju od 0)
        preferred_order = [3, 2, 4, 1, 5, 0, 6]

        # Filtriraj validne poteze prema preferiranom redosledu
        valid_moves = State.get_possible_columns(state)

        ordered_moves = [col for col in preferred_order if col in valid_moves]

        if maximizing_player:  # Protivnik igra, pokušava da maksimizuje
            value = -math.inf
            best_move = random.choice(ordered_moves)
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta_heuristic(new_state, depth - 1, alpha, beta, False)  # Agentov potez sledeći
                if new_score > value:
                    value = new_score
                    best_move = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value
        else:  # Agent igra, pokušava da minimizuje
            value = math.inf
            best_move = random.choice(ordered_moves)
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta_heuristic(new_state, depth - 1, alpha, beta, True)  # Protivnikov potez sledeći
                if new_score < value:
                    value = new_score
                    best_move = col
                beta = min(beta, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value

    def evaluate_state(self, state):
        """
        Funkcija za procenu stanja igre.
        Agent uvek igra kao drugi (žuti), pa se prilagođavamo tome.
        """
        game_status = State.get_state_status(state)

        # Provera terminalnog stanja
        if game_status == State.RED:
            return +math.inf  # Pobeda za crvene (protivnik)
        elif game_status == State.YEL:
            return -math.inf  # Pobeda za žute (agenta)
        elif game_status == State.DRAW:
            return 0  # Nerešeno

        # Ako nije terminalno stanje, koristi heurističku evaluaciju
        return self.heuristic_evaluation(state)

    def heuristic_evaluation(self, state):
        """
        Heuristička evaluacija koja ocenjuje sve linije (horizontalne, vertikalne, dijagonalne) za igrača i protivnika.
        Nagrađuje pravljenje novih linija i blokiranje protivničkih.
        """
        score = 0

        player = State.RED  # Agent je crveni
        opponent = State.YEL  # Protivnik je žuti


        
        # Oceni horizontalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='horizontal')

        # Oceni vertikalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='vertical')

        # Oceni dijagonalne linije za igrača i protivnika (glavna dijagonala)
        score += evaluate_lines(state, player, opponent, line_type='main_diagonal')

        # Oceni anti-dijagonalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='anti_diagonal')

        return score
    
class NegascoutNaAlphaBeta(Agent):
    def __init__(self):
        super().__init__()
        self.state_count = 0  # Brojač stanja kroz koja je agent prošao

    def get_chosen_column(self, state, max_depth):
        
        start_time = time.time()  # Zabeleži početno vreme
        best_move = None
        self.state_count = 0  # Resetuj brojač pre početka pretrage
        self.full_search_count = 0  # Resetuj brojač punih pretraga

        # Pokreni Negascout pretragu sa zadatom maksimalnom dubinom
        best_move, _ = self.negascout(state, max_depth, -math.inf, math.inf, True)  # Agent je maximizing player

        # Izračunaj proteklo vreme
        end_time = time.time()
        time_taken = end_time - start_time  # Vreme u sekundama

        # Ispiši broj stanja, vreme i broj punih pretraga
        print(f"Negascout agent je prošao kroz {self.state_count} stanja do dubine {max_depth}.")
        print(f"Puna pretraga je izvršena {self.full_search_count} puta.")
        print(f"Vreme potrebno za donošenje odluke: {time_taken:.4f} sekundi.")

        return best_move
    
    def negascout(self, state, depth, alpha, beta, maximizing_player):
        
        self.state_count += 1  # Brojač stanja kroz koja prolazimo
        if not hasattr(self, 'full_search_count'):
            self.full_search_count = 0  # Inicijalizuj brojač punih pretraga

        # Proveri terminalno stanje ili maksimalnu dubinu
        game_status = state.get_state_status()
        if depth == 0 or game_status is not None:
            return None, self.alpha_beta_heuristic(state, 3, -math.inf, math.inf, True)[1]  # Kada je terminalno stanje ili dostignuta dubina

        best_move = None
        score = -math.inf if maximizing_player else math.inf  # Postavi početni score

        valid_moves = state.get_possible_columns()  # Svi validni potezi

        preferred_order = [3, 2, 4, 1, 5, 0, 6]

        # Filtriraj validne poteze prema preferiranom redosledu
        valid_moves = State.get_possible_columns(state)

        ordered_moves = [col for col in preferred_order if col in valid_moves]

        for i, col in enumerate(ordered_moves):
            new_state = state.generate_successor_state(col)  # Generiši sledeće stanje igre

            if i == 0:
                # Prvi potez koristi puni prozor kao u alfa-beta pretrazi
                _, new_score = self.negascout(new_state, depth - 1, alpha, beta, not maximizing_player)
            else:
                # Svi ostali potezi koriste null window pretragu (uski prozor)
                _, new_score = self.negascout(new_state, depth - 1, alpha, alpha + 1, not maximizing_player)

                # Ako pretraga sa uskim prozorom ne uspe (fail-high), pokreni punu pretragu
                if alpha < new_score < beta:
                    self.full_search_count += 1  # Povećaj brojač punih pretraga
                    _, new_score = self.negascout(new_state, depth - 1, alpha, beta, not maximizing_player)

            # Ažuriraj rezultat na osnovu toga da li agent maksimizuje ili minimizuje
            if maximizing_player:
                if new_score > score:
                    score = new_score
                    best_move = col
                alpha = max(alpha, score)  # Ažuriraj alpha vrednost
            else:
                if new_score < score:
                    score = new_score
                    best_move = col
                beta = min(beta, score)  # Ažuriraj beta vrednost

            # Alfa-beta orezivanje
            if alpha >= beta:
                break  # Ako se dostigne orezivanje, prekini pretragu

        if best_move is None:
            raise Exception('Negascout nije pronašao validan potez!')

        return best_move, score
    

    def alpha_beta_heuristic(self, state, depth, alpha, beta, maximizing_player):
        """
        Alfa-beta pretraga, sa brojačem stanja kroz koja agent prolazi i preferiranjem centralnih poteza.
        """
        # Povećaj broj stanja svaki put kada se funkcija pozove
        self.state_count += 1

        # Proveri terminalno stanje
        game_status = State.get_state_status(state)

        if depth == 0 or game_status is not None:
            return None, self.evaluate_state(state)

        # Preferirani redosled kolona: 4-3-5-2-6-1-7 (indeksi počinju od 0)
        preferred_order = [3, 2, 4, 1, 5, 0, 6]

        # Filtriraj validne poteze prema preferiranom redosledu
        valid_moves = State.get_possible_columns(state)

        ordered_moves = [col for col in preferred_order if col in valid_moves]

        if maximizing_player:  # Protivnik igra, pokušava da maksimizuje
            value = -math.inf
            best_move = random.choice(ordered_moves)
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta_heuristic(new_state, depth - 1, alpha, beta, False)  # Agentov potez sledeći
                if new_score > value:
                    value = new_score
                    best_move = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value
        else:  # Agent igra, pokušava da minimizuje
            value = math.inf
            best_move = random.choice(ordered_moves)
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta_heuristic(new_state, depth - 1, alpha, beta, True)  # Protivnikov potez sledeći
                if new_score < value:
                    value = new_score
                    best_move = col
                beta = min(beta, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value

    def evaluate_state(self, state):
        """
        Funkcija za procenu stanja igre.
        Agent uvek igra kao žuti (drugi igrač), pa se prilagođavamo tome.
        """
        game_status = state.get_state_status()

        # Provera terminalnog stanja
        if game_status == State.RED:
            return 10000  # Pobeda za crvene (protivnik)
        elif game_status == State.YEL:
            return -10000  # Pobeda za žute (agenta)
        elif game_status == State.DRAW:
            return 0  # Nerešeno

        # Ako nije terminalno stanje, koristi heurističku evaluaciju
        return self.heuristic_evaluation(state)
    
    def heuristic_evaluation(self, state):
        """
        Heuristička evaluacija koja ocenjuje sve linije (horizontalne, vertikalne, dijagonalne) za igrača i protivnika.
        Nagrađuje pravljenje novih linija i blokiranje protivničkih.
        """
        score = 0

        player = State.RED  # Agent je crveni
        opponent = State.YEL  # Protivnik je žuti


        for row in range(config.N):
            for col in range(config.M):
                if state.get_checkers(player) & (1 << (col + row * config.M)):
                    # Ako agent postavlja žeton - dodaj vrednost polja
                    score += transposed_matrix[row][col]
                elif state.get_checkers(opponent) & (1 << (col + row * config.M)):
                    # Ako protivnik postavlja žeton - oduzmi vrednost polja
                    score -= transposed_matrix[row][col]
        # Oceni horizontalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='horizontal')

        # Oceni vertikalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='vertical')

        # Oceni dijagonalne linije za igrača i protivnika (glavna dijagonala)
        score += evaluate_lines(state, player, opponent, line_type='main_diagonal')

        # Oceni anti-dijagonalne linije za igrača i protivnika
        score += evaluate_lines(state, player, opponent, line_type='anti_diagonal')

        return score
    
class MTDFAgentWithTT(Agent):
    def __init__(self):
        super().__init__()
        self.transposition_table = TranspositionTable()  # Koristi transpozicionu tabelu
        self.state_count = 0

    def get_chosen_column(self, state, max_depth):
       
        transposition_entry = self.transposition_table.get(state)
        print(transposition_entry)
        if transposition_entry is not None:
            f = transposition_entry['value']  # Koristi ranije izračunatu vrednost
        else:
            f = self.alpha_beta_heuristic(state, 2, -math.inf, math.inf, False)[1]+1 #self.alpha_beta_heuristic(state, 2, -math.inf, math.inf, False)[1]#alpha_beta_heuristic(state, 2, -math.inf, math.inf, True)[1]
        
        print(f)
        start_time = time.time()  # Zabeleži početno vreme
        self.state_count = 0  # Resetuj brojač pre početka pretrage
        best_move = self.mtdf(state, f, max_depth)

        end_time = time.time()
        time_taken = end_time - start_time  # Vreme u sekundama
        # Ispiši broj stanja kroz koja je agent prošao i vreme
        print(f"Agent je prošao kroz {self.state_count} stanja do dubine {max_depth}.")
        print(f"Vreme potrebno za donošenje odluke: {time_taken:.4f} sekundi.")
        #self.transposition_table.log_table()
        return best_move
    def mtdf(self, state, f, depth):
       
        g = f
        lower_bound = -10002
        upper_bound = 10002
        best_move = g
        while lower_bound < upper_bound:
            if g == lower_bound:
                beta = g + 1
            else:
                beta = g

            best_move, g = self.alpha_beta(state, depth, beta - 1, beta, True)

            if g < beta:
                upper_bound = g
            else:
                lower_bound = g

        return best_move

    def alpha_beta(self, state, depth, alpha, beta, maximizing_player):
    
        self.state_count += 1

        # Proveri terminalno stanje
        game_status = State.get_state_status(state)
        if depth == 0 or game_status is not None:
            return None, self.negascout(state, 3, -math.inf, math.inf, False)[1]
        #negascout(state, 4, -math.inf, math.inf, True)[1]#alpha_beta_heuristic(state, 3, -math.inf, math.inf, maximizing_player)[1]

        # Proveri transpozicionu tabelu pre pretrage
        transposition_entry = self.transposition_table.get(state)
        if transposition_entry is not None:
            saved_value, saved_depth, saved_best_move = transposition_entry['value'], transposition_entry['depth'], transposition_entry['best_move']
            if saved_depth >= depth:
                return saved_best_move, saved_value

        preferred_order = [3, 2, 4, 1, 5, 0, 6]
        valid_moves = State.get_possible_columns(state)
        ordered_moves = [col for col in preferred_order if col in valid_moves]

        best_move = None
        if maximizing_player:
            value = -math.inf
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, False)
                if new_score > value:
                    value = new_score
                    best_move = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
        else:
            value = math.inf
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta(new_state, depth - 1, alpha, beta, True)
                if new_score < value:
                    value = new_score
                    best_move = col
                beta = min(beta, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje

        self.transposition_table.put(state, value, depth, best_move)
        return best_move, value
    def alpha_beta_heuristic(self, state, depth, alpha, beta, maximizing_player):
        
        # Povećaj broj stanja svaki put kada se funkcija pozove
        self.state_count += 1

        # Proveri terminalno stanje
        game_status = State.get_state_status(state)

        if depth == 0 or game_status is not None:
            return None, self.evaluate_state(state)

        # Preferirani redosled kolona: 4-3-5-2-6-1-7 (indeksi počinju od 0)
        preferred_order = [3, 2, 4, 1, 5, 0, 6]

        # Filtriraj validne poteze prema preferiranom redosledu
        valid_moves = State.get_possible_columns(state)

        ordered_moves = [col for col in preferred_order if col in valid_moves]

        if maximizing_player:  # Protivnik igra, pokušava da maksimizuje
            value = -math.inf
            best_move = random.choice(ordered_moves)
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta_heuristic(new_state, depth - 1, alpha, beta, False)  # Agentov potez sledeći
                if new_score > value:
                    value = new_score
                    best_move = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value
        else:  # Agent igra, pokušava da minimizuje
            value = math.inf
            best_move = random.choice(ordered_moves)
            for col in ordered_moves:
                new_state = State.generate_successor_state(state, col)
                _, new_score = self.alpha_beta_heuristic(new_state, depth - 1, alpha, beta, True)  # Protivnikov potez sledeći
                if new_score < value:
                    value = new_score
                    best_move = col
                beta = min(beta, value)
                if alpha >= beta:
                    break  # Alfa-beta odsecanje
            return best_move, value

    def evaluate_state(self, state):
        """
        Funkcija za procenu stanja igre.
        Agent uvek igra kao žuti (drugi igrač), pa se prilagođavamo tome.
        """
        game_status = state.get_state_status()

        # Provera terminalnog stanja
        if game_status == State.RED:
            return 10000  # Pobeda za crvene (protivnik)
        elif game_status == State.YEL:
            return -10000  # Pobeda za žute (agenta)
        elif game_status == State.DRAW:
            return 0  # Nerešeno

        # Ako nije terminalno stanje, koristi heurističku evaluaciju
        return self.heuristic_evaluation(state)
    def negascout(self, state, depth, alpha, beta, maximizing_player):
        
        self.state_count += 1  # Brojač stanja kroz koja prolazimo
        if not hasattr(self, 'full_search_count'):
            self.full_search_count = 0  # Inicijalizuj brojač punih pretraga

        # Proveri terminalno stanje ili maksimalnu dubinu
        game_status = state.get_state_status()
        if depth == 0 or game_status is not None:
            return None, self.evaluate_state(state)  # Kada je terminalno stanje ili dostignuta dubina

        best_move = None
        score = -math.inf if maximizing_player else math.inf  # Postavi početni score

        valid_moves = state.get_possible_columns()  # Svi validni potezi

        preferred_order = [3, 2, 4, 1, 5, 0, 6]

        # Filtriraj validne poteze prema preferiranom redosledu
        valid_moves = State.get_possible_columns(state)

        ordered_moves = [col for col in preferred_order if col in valid_moves]

        for i, col in enumerate(ordered_moves):
            new_state = state.generate_successor_state(col)  # Generiši sledeće stanje igre

            if i == 0:
                # Prvi potez koristi puni prozor kao u alfa-beta pretrazi
                _, new_score = self.negascout(new_state, depth - 1, alpha, beta, not maximizing_player)
            else:
                # Svi ostali potezi koriste null window pretragu (uski prozor)
                _, new_score = self.negascout(new_state, depth - 1, alpha, alpha + 1, not maximizing_player)

                # Ako pretraga sa uskim prozorom ne uspe (fail-high), pokreni punu pretragu
                if alpha < new_score < beta:
                    self.full_search_count += 1  # Povećaj brojač punih pretraga
                    _, new_score = self.negascout(new_state, depth - 1, alpha, beta, not maximizing_player)

            # Ažuriraj rezultat na osnovu toga da li agent maksimizuje ili minimizuje
            if maximizing_player:
                if new_score > score:
                    score = new_score
                    best_move = col
                alpha = max(alpha, score)  # Ažuriraj alpha vrednost
            else:
                if new_score < score:
                    score = new_score
                    best_move = col
                beta = min(beta, score)  # Ažuriraj beta vrednost

            # Alfa-beta orezivanje
            if alpha >= beta:
                break  # Ako se dostigne orezivanje, prekini pretragu

        if best_move is None:
            raise Exception('Negascout nije pronašao validan potez!')

        return best_move, score
    def heuristic_evaluation(self, state):
        
        score = 0

        player = State.RED  # Agent je crveni
        opponent = State.YEL  # Protivnik je žuti

        score = evaluate_lines(state, player, opponent)

        return score


class NegascoutAgentBEST2(Agent):
    def __init__(self):
        super().__init__()
        self.state_count = 0  # Brojač stanja kroz koja je agent prošao

    def get_chosen_column(self, state, max_depth):
        if (max_depth == 7):
            max_depth = 5
        """
        Funkcija za izbor kolone koristeći Negascout algoritam.
        Takođe ispisuje broj stanja, vreme potrebno za donošenje odluke i broj punih pretraga.
        """
        start_time = time.time()  # Zabeleži početno vreme
        best_move = None
        self.state_count = 0  # Resetuj brojač pre početka pretrage
        self.full_search_count = 0  # Resetuj brojač punih pretraga

        # Pokreni Negascout pretragu sa zadatom maksimalnom dubinom
        best_move, _ = self.negascout(state, max_depth, -math.inf, math.inf, False)  # Agent je maximizing player

        # Izračunaj proteklo vreme
        end_time = time.time()
        time_taken = end_time - start_time  # Vreme u sekundama

        # Ispiši broj stanja, vreme i broj punih pretraga
        print(f"Negascout agent je prošao kroz {self.state_count} stanja do dubine {max_depth}.")
        print(f"Puna pretraga je izvršena {self.full_search_count} puta.")
        print(f"Vreme potrebno za donošenje odluke: {time_taken:.4f} sekundi.")

        return best_move
    
    def negascout(self, state, depth, alpha, beta, maximizing_player):
        """
        Implementacija Negascout algoritma sa brojanjem stanja i koliko puta se izvršila puna pretraga.
        """
        self.state_count += 1  # Brojač stanja kroz koja prolazimo
        if not hasattr(self, 'full_search_count'):
            self.full_search_count = 0  # Inicijalizuj brojač punih pretraga

        # Proveri terminalno stanje ili maksimalnu dubinu
        game_status = state.get_state_status()
        if depth == 0 or game_status is not None:
            return None, self.evaluate_state(state)  # Kada je terminalno stanje ili dostignuta dubina

        best_move = None
        score = -math.inf if maximizing_player else math.inf  # Postavi početni score

        valid_moves = state.get_possible_columns()  # Svi validni potezi

        preferred_order = [3, 2, 4, 1, 5, 0, 6]

        # Filtriraj validne poteze prema preferiranom redosledu
        valid_moves = State.get_possible_columns(state)

        ordered_moves = [col for col in preferred_order if col in valid_moves]

        for i, col in enumerate(ordered_moves):
            new_state = state.generate_successor_state(col)  # Generiši sledeće stanje igre

            if i == 0:
                # Prvi potez koristi puni prozor kao u alfa-beta pretrazi
                _, new_score = self.negascout(new_state, depth - 1, alpha, beta, not maximizing_player)
            else:
                # Svi ostali potezi koriste null window pretragu (uski prozor)
                _, new_score = self.negascout(new_state, depth - 1, alpha, alpha + 1, not maximizing_player)

                # Ako pretraga sa uskim prozorom ne uspe (fail-high), pokreni punu pretragu
                if alpha < new_score < beta:
                    self.full_search_count += 1  # Povećaj brojač punih pretraga
                    _, new_score = self.negascout(new_state, depth - 1, alpha, beta, not maximizing_player)

            # Ažuriraj rezultat na osnovu toga da li agent maksimizuje ili minimizuje
            if maximizing_player:
                if new_score > score:
                    score = new_score
                    best_move = col
                alpha = max(alpha, score)  # Ažuriraj alpha vrednost
            else:
                if new_score < score:
                    score = new_score
                    best_move = col
                beta = min(beta, score)  # Ažuriraj beta vrednost

            # Alfa-beta orezivanje
            if alpha >= beta:
                break  # Ako se dostigne orezivanje, prekini pretragu

        if best_move is None:
            raise Exception('Negascout nije pronašao validan potez!')

        return best_move, score

    def evaluate_state(self, state):
        """
        Funkcija za procenu stanja igre.
        Agent uvek igra kao žuti (drugi igrač), pa se prilagođavamo tome.
        """
        game_status = state.get_state_status()

        # Provera terminalnog stanja
        if game_status == State.RED:
            return 10000  # Pobeda za crvene (protivnik)
        elif game_status == State.YEL:
            return -10000  # Pobeda za žute (agenta)
        elif game_status == State.DRAW:
            return 0  # Nerešeno

        # Ako nije terminalno stanje, koristi heurističku evaluaciju
        return self.heuristic_evaluation(state)
    
    def heuristic_evaluation(self, state):
        """
        Heuristička evaluacija koja ocenjuje sve linije (horizontalne, vertikalne, dijagonalne) za igrača i protivnika.
        Nagrađuje pravljenje novih linija i blokiranje protivničkih.
        """
        score = 0

        player = State.RED  # Agent je crveni
        opponent = State.YEL  # Protivnik je žuti

        for row in range(config.N):
            for col in range(config.M):
                if state.get_checkers(player) & (1 << (col + row * config.M)):
                    # Ako agent postavlja žeton - dodaj vrednost polja
                    score -= transposed_matrix[row][col]
                elif state.get_checkers(opponent) & (1 << (col + row * config.M)):
                    # Ako protivnik postavlja žeton - oduzmi vrednost polja
                    score += transposed_matrix[row][col]
        # Oceni horizontalne linije za igrača i protivnika
        score -= evaluate_lines(state, player, opponent, line_type='horizontal')

        # Oceni vertikalne linije za igrača i protivnika
        score -= evaluate_lines(state, player, opponent, line_type='vertical')

        # Oceni dijagonalne linije za igrača i protivnika (glavna dijagonala)
        score -= evaluate_lines(state, player, opponent, line_type='main_diagonal')

        # Oceni anti-dijagonalne linije za igrača i protivnika
        score -= evaluate_lines(state, player, opponent, line_type='anti_diagonal')

        return score