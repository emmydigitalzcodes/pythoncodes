import time 

password = input("Enter password: ")
start = time.time()
chars = 'absgdiemcfjfkfjhvjhvhycjhufhjnfj'
guess = []
for val in range(5):
    a = [i for i in chars]
    for y in range(val):
        a = [x+i for i in chars for x in a]
    guess = guess+a
    if password in guess:
        break
end = time.time()
clock = str(end - start)
print("Your password is: " + password)
print("Time taken: " + clock)


