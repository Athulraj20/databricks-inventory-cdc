def apply(state, revision, quantity):
    if state is None or revision > state[0]:
        return revision, quantity
    return state

deleted = apply(apply(None, 2, 8), 4, None)
assert apply(None, 3, 12) == (3, 12)
assert apply(deleted, 3, 12) == (4, None)
assert apply(deleted, 4, None) == deleted
assert apply(deleted, 5, 7) == (5, 7)
print("Replay ignored. A newer reinstatement succeeds.")
