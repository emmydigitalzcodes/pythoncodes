print("<<<<STUDENT ADMISSION PORTAL REGISTRATION>>>>")

temp = int(input("input your age: "))
if temp >= 18 and temp <= 65:
    print("You are Elligible")
    print("Wait for admission processes")
elif temp <18 and temp>10:
    print("You are not Elligible")
    print("You are still a minor go and wash plate")
elif temp > 65:
    print("YOU ARE TOO OLD GO AND TAKE CARE OF YOUR GRANDKIDS")

else:
    print("Leave this site right now")

print('Done')