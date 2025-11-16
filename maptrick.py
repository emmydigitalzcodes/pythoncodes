values = [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]

def starify(n: int) -> str:
    """Return a string of stars of length n."""
    return '*' * n

starified_values = list(map(starify, values))
print(starified_values)