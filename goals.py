def funding(state):
    # Priorità all'ordine di inserimento, nessun doppio conteggio.
    available = max(0, state.cash + sum(state.assets) - state.reserve - state.unpaid)
    rows = []
    for name, cost, due in state.plan.goals:
        covered = min(available, cost)
        available -= covered
        rows.append((name, cost, due, covered))
    return rows
