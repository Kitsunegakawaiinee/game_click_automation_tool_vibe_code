#Version 2.5
import pyautogui as Pg
import time as T
import pynput as put
 
re_running = False
running = True
Start = False
mouse = put.mouse.Controller()
AllowToStop = True
 
def Countdown(Ti):
    while Ti and Start:
        mins, secs = divmod(Ti , 60)
        timer = '{:02d}:{:02d}'.format(mins, secs)
        print(timer, end="\r")
        T.sleep(1)
        Ti-= 1
 
def Pgcoast_choose():
    choose = input("receive or click(r/c/r2)\n photo qt and receive echo r4")
 
    if choose == 'r':
        receive_event()
    elif choose == 'c':
        click_event()
    elif choose == "r2":
        receive_event_image()
    elif choose == "r3":
        receive_event_talk()
    elif choose == "r4":
        receive_event_image_and_echo_receive()
    else:
        print("r or c or r2 only")
        Pgcoast_choose()
 
 
 
def click_event():
    CT = int(input("CD(sec) :"))
    print("press 1 to start")
    global AllowToStop
    AllowToStop = True
 
    while running:
        X = [289,812,949,879,1768]
        Y = [1047,820,639,692,33]
 
        if Start:
            Pg.moveTo(X[0],Y[0], duration = 0.2)
            Pg.click()
 
            Pg.moveTo(X[1],Y[1], duration=0.2)
 
            Click_count = (CT/60)+2
 
            while not Click_count <0:
                if Start == False:
                    break
                Pg.click()
                T.sleep(0.5)
                Click_count -= 1
               
            T.sleep(2)
 
            Count = 2
            while Count < 5:
                if Start == False:
                    break
                Pg.moveTo(X[Count],Y[Count], duration = 0.2)
                Pg.click()
                T.sleep(1)
                Count += 1
 
            if Start:
                Countdown(CT-1)

def receive_event_talk():
   
    global re_running, AllowToStop
    AllowToStop = True
    re_running = True
    CT= int(input("CD(sec) :"))
    print("press 1 to start")
 
    while running:
        X=[298,955,725,1105,951,951,717,1790]
        Y=[1058,605,732,803,731,908,973,27]
        LenX= len(X)
 
        if Start:
            for i in range(LenX):
                if Start == False:
                    break
 
                Pg.moveTo(X[i],Y[i],duration = 0.2)
                Pg.click(X[i],Y[i])
                T.sleep(2)
            if Start:
                Countdown(CT-1)

def receive_event_image():
   
    global re_running, AllowToStop
    AllowToStop = True
    re_running = True
    CT= int(input("CD(sec) :"))
    print("press 1 to start")
 
    while running:
        X=[298,940,741,1105,951,951,713,1786]
        Y=[1058,598,870,803,731,908,988,27]
        LenX= len(X)
 
        if Start:
            for i in range(LenX):
                if Start == False:
                    break
 
                Pg.moveTo(X[i],Y[i],duration = 0.2)
                Pg.click(X[i],Y[i])
                T.sleep(1)
            if Start:
                Countdown(CT-1)

def receive_event():
   
    global re_running, AllowToStop
    AllowToStop = True
    re_running = True
    CT= int(input("CD(sec) :"))
    print("press 1 to start")
 
    while running:
        # X=[298,923,781,1105,951,951,717,1786]
        # Y=[1058,590,822,803,731,908,973,27]
        
        X = [286, 1071, 738, 1107, 964, 941, 692, 1789]
        Y = [1053, 854, 826, 795, 716, 922, 980, 4]
        LenX= len(X)
 
        if Start:
            for i in range(LenX):
                if Start == False:
                    break
 
                Pg.moveTo(X[i],Y[i],duration = 0.2)
                Pg.click(X[i],Y[i])
                T.sleep(2)
            if Start:
                Countdown(CT-1)
                


def receive_event_image_and_echo_receive():
   
    global re_running, AllowToStop
    AllowToStop = True
    re_running = True
    CT= int(input("CD(sec) :"))
    print("press 1 to start")
 
    while running:
        X=[440, 670, 107, 770, 825, 83, 816, 298,923,781,1105,951,951,717,1786] 
        Y=[1045, 514, 248, 532, 212, 183, 32, 1058,598,870,803,731,908,988,27]
        LenX= len(X)
 
        if Start:
            for i in range(LenX):
                if Start == False:
                    break
 
                Pg.moveTo(X[i],Y[i],duration = 0.2)
                Pg.click(X[i],Y[i])
                T.sleep(2)
            if Start:
                Countdown(CT-1)
 
 
def PgsetM():
   
    CT= int(input("CD(sec) :"))
 
    # X = []
    # Y = []
    X = [292, 1071, 739, 1100, 949, 951, 701, 1792] 
    Y = [1071, 860, 831, 791, 718, 909, 984, 15] 

    while True:
        SW = input("save or enough(s/e/p)\n")
        if SW == 's':
            T.sleep(3)
            curX,curY = Pg.position()
            X.append(curX)
            Y.append(curY)
            print(X,Y)
        elif SW == 'p':
            X.pop()
            Y.pop()
            print(X,Y)
        elif SW == 'e':
            break
        else:
            print("not have this key")
 
    print("x = ",X,"and Y =",Y)
    global AllowToStop
    AllowToStop = True
    LenX = len(X)
    print("press 1 to start")
 
    while running:
        if Start:
            for i in range(LenX):
                if Start == False:
                    break
                Pg.moveTo(X[i],Y[i],duration = 0.2)
                Pg.click(X[i],Y[i])
                T.sleep(1)
            if Start:
                Countdown(CT-1)
 
 
def bot_start():
       
        global re_running, running, AllowToStop
        AllowToStop = False
        running = True
        Option = input("2.ตำแหน่งคงที่ 3.เซฟตำแหน่ง(2/3)\n")
 
        if Option == '2':
            Pgcoast_choose()
        elif Option == '3':
            PgsetM()
        else:
            print("2 and 3 only")
            bot_start()
 
       
def toggle_event(key):
    if key == put.keyboard.KeyCode(char='1'):
        global Start
        Start = not Start
        print(Start," ", end= ("\r"))
    elif key == put.keyboard.Key.esc and AllowToStop == True:
        print("stop working")
        global running
        running = False
        Start = False
        return False
    elif key == put.keyboard.KeyCode(char='4'):
        running = False
        Start = False
        bot_start()
 
 
def main():
    Li = put.keyboard.Listener (on_press=toggle_event)
    Li.start()
    
    bot_start()

if __name__ == __name__:
    main()
 

