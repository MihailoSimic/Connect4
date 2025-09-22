def evaluate_lines(state, player, opponent, line_type):
    """
    Evaluira linije (horizontalne, vertikalne, dijagonalne) za oba igrača i dodaje poene za stvaranje linija,
    dok oduzima poene za protivničke pretnje.
    """
    score = 0

    if line_type == 'horizontal':
        # Prođi kroz sve horizontalne linije
        for row in range(config.M):
            for col in range(config.N - 3):  # Samo do N-3 jer nam treba 4 u nizu
                segment = [state.get_checkers(player) & (1 << (col + i + row * config.M)) for i in range(4)]
                opponent_segment = [state.get_checkers(opponent) & (1 << (col + i + row * config.M)) for i in range(4)]
                score += evaluate_segment(segment, opponent_segment)

    elif line_type == 'vertical':
        # Prođi kroz sve vertikalne linije
        for col in range(config.N):
            for row in range(config.M - 3):  # Samo do M-3 jer nam treba 4 u nizu
                segment = [state.get_checkers(player) & (1 << (col * config.M + row + i)) for i in range(4)]
                opponent_segment = [state.get_checkers(opponent) & (1 << (col * config.M + row + i)) for i in range(4)]
                score += evaluate_segment(segment, opponent_segment)

    elif line_type == 'main_diagonal':
        # Prođi kroz sve glavne dijagonale (kao '\')
        for row in range(config.M - 3):
            for col in range(config.N - 3):
                segment = [state.get_checkers(player) & (1 << ((col + i) + (row + i) * config.M)) for i in range(4)]
                opponent_segment = [state.get_checkers(opponent) & (1 << ((col + i) + (row + i) * config.M)) for i in range(4)]
                score += evaluate_segment(segment, opponent_segment)

    elif line_type == 'anti_diagonal':
        # Prođi kroz sve anti-dijagonale (kao '/')
        for row in range(config.M - 3):
            for col in range(3, config.N):
                segment = [state.get_checkers(player) & (1 << ((col - i) + (row + i) * config.M)) for i in range(4)]
                opponent_segment = [state.get_checkers(opponent) & (1 << ((col - i) + (row + i) * config.M)) for i in range(4)]
                score += evaluate_segment(segment, opponent_segment)

    return score


def evaluate_segment(segment, opponent_segment):
    """
    Evaluira pojedinačni segment (niz od 4 polja) za igrača i protivnika.
    Dodaje poene za izgradnju linija igrača, oduzima poene za pretnje protivnika.
    """
    score = 0
    empty_spots = segment.count(0)
    opponent_empty_spots = opponent_segment.count(0)

    # Ofanzivno: Nagradi izgradnju linija
    if empty_spots == 0:  # 4 u nizu za igrača
        score += 100
    elif empty_spots == 1:  # 3 u nizu za igrača
        score += 20
    elif empty_spots == 2:  # 2 u nizu za igrača
        score += 3

    # Defanzivno: Kazni protivničke pretnje
    if opponent_empty_spots == 0:  # Protivnik već ima 4 u nizu
        score -= 100
    elif opponent_empty_spots == 1:  # Protivnik ima 3 u nizu
        score -= 20
    elif opponent_empty_spots == 2:  # Protivnik ima 2 u nizu
        score -= 3

    return score