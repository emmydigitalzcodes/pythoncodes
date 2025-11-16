a = []
b = []
c = []

for i in range(1, 13):
    a.append(i)
    b.append(i**2)
for i, j in zip(a, b):
    c.append(i*j)
print("Test 1\t Test 2\t Final score")
for i , j , k in zip(a, b, c):
    print(f"{i}\t {j}\t {k}")