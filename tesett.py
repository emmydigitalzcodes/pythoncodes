import turtle as t
import colorsys


t.bgcolor('green')
t.hideturtle()
t.speed(0)
h = 0
for i in range (360):
    c = colorsys.hsv_to_rgb(h, 1, 1)
    h += 0.01
    t.color(c)
    t.left(1)
    t.forward(1)
    for j in range(2):
        t.left(2)
        t.circle(100)
t.done()
