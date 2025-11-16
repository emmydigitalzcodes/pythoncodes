import math
list_1 = [2, 3, 5, 8, 9]
list_2 = [7, 8, 9,23,65]
print("List 1\tList 2\tList 3")
for i, j in zip(list_1, list_2):
    print(f"{i}\t{j}\t{i*j}")

