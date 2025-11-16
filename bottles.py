
for x in range(99, 0, -1):
  if x == 1 :
    print(f"{x} bottles of beer on the wall, {x} bottles of beer.")
    print("Take one down, pass it around, no more bottles of beer on the wall!")
  else:

    print(f"{x} bottles of beer on the wall, {x} bottles of beer.")
    print(f"Take one down, pass it around, {x - 1} bottle{'s' if x - 1 != 1 else ''} of beer on the wall!")
  print()