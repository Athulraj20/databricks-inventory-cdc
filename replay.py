"""Python 3.10+ | synthetic inventory experiment | no network or files."""
def accepted(age, revision, policy):
    marker_kept = age < 24 if policy == "at" else age <= 24
    floor = 8 if marker_kept or policy == "floor" else -1
    return revision > floor


def sweep():
    for policy, expected in [("at", 25), ("after", 24), ("floor", 0)]:
        unsafe = [h for h in range(49) if accepted(h, 7, policy)]
        if len(unsafe) != expected or not all(accepted(h, 9, policy) for h in range(49)):
            raise AssertionError(policy)
        if policy == "floor" and accepted(48, 8, policy):
            raise AssertionError("Equal revision must not change state")
        print(policy, "first unsafe hour", unsafe[0] if unsafe else "none",
              "unsafe cases", len(unsafe), "of 49")


if __name__ == "__main__":
    sweep()
