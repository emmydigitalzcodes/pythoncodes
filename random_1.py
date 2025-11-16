import random
names = ['Micheal', 'Alexander', 'Chukwuemeka', 'Demola']
x = random.choice(names), random.shuffle(names)
print(x)

values = [(1, 'b', "hello"), (2, 'a', "world"), (3, 'c', "ok")]
sorted_values = sorted(values, key = lambda x: x[2])
y = random.choice(sorted_values), random.shuffle(sorted_values)
print(y)
print(list(sorted_values))