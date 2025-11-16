#y = 2*x**2 + 4 
x = []
y = []

for i in range(1, 11):
        x.append(i)
        y.append((2*i**2)+4)

print("Values\tResults")
for i , j in zip(x,y):
    print(f"{i}\t {j}")