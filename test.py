
for x in range(1, 76574):
  if x % 3 == 0 and x % 5 == 0:
    print("FizzBuzz")
  elif x % 3 == 0:
    print("Fizz")
  elif x % 5 == 0:
    print("Buzz")
  elif x % 7 == 0:
    print("Gbam")
  else:
    print(x)


