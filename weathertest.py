#!/usr/bin/python3
import sys
import os
import signal
import tkinter as tk
import requests
import json
import time
from time import sleep
from PIL import Image, ImageDraw, ImageFont, ImageTk

# passing 'dev' as arg at runtime renders as png instead of on screen
dev = False
weather = None

if len(sys.argv) > 1:
    if sys.argv[1] == "dev":
        dev = True

if not dev:
    libdir = '/home/andrewm/eink/e-Paper/RaspberryPi_JetsonNano/python/lib'

    if os.path.exists(libdir):
        sys.path.append(libdir)

    from waveshare_epd import epd2in13_V4

    epd = epd2in13_V4.EPD()

epd_height = 250
epd_width = 122

temp_mid = ImageFont.truetype('/usr/share/fonts/truetype/agenia/Agenia-Bold.ttf', 55)
temp_big = ImageFont.truetype('/usr/share/fonts/truetype/agenia/Agenia-Bold.ttf', 90)
text_font = ImageFont.truetype('/usr/share/fonts/truetype/hack/Hack-Regular.ttf', 20)

def main():

    update = True
    last_good = None

    while update:
    
        if not dev:
            epd.init()
            epd.Clear(0xFF)

        weather = fetch_weather()

        if weather is not None:
            last_good = weather

        if weather is None and last_good is None:
        
            image = Image.new('1', (epd_height, epd_width), 255)
            draw = ImageDraw.Draw(image)
            draw.text(
                (0,0),
                "Couldn't fetch weather data",
                font=text_font,
                fill=0
            )

            if dev:
                image.show()
                update = false
                
            else:
                image = image.rotate(180)
                epd.display(epd.getbuffer(image))
                epd.sleep()
                time.sleep(60)
                print(time.strftime("%H:%M", time.localtime()) + 
                    ": Retrying request in 60s.")

        else:

            print(time.strftime("%H:%M", time.localtime()) +
                ": Weather update")
        
            image = Image.new('1', (epd_height, epd_width), 255)
            draw = ImageDraw.Draw(image)

            # current temp
            draw.text(
                (75, 5), 
                last_good["current_condition"][0]["temp_F"] + "°", 
                font=temp_big, 
                fill=0, 
                anchor="mt"
            )
            print("Current temp: " + 
                last_good["current_condition"][0]["temp_F"] + "°")

            # max temp
            draw.text(
                (245, 5), 
                last_good["weather"][0]["maxtempF"] + "°", 
                font=temp_mid, 
                fill=0, 
                anchor="rt"
            )
            print("Max temp: " + 
                last_good["weather"][0]["maxtempF"] + "°")

            # min temp
            draw.text(
                (245, 117), 
                last_good["weather"][0]["mintempF"] + "°", 
                font=temp_mid, 
                fill=0, 
                anchor="rb"
            )
            print("Min temp: " + 
                last_good["weather"][0]["mintempF"] + "°")

            # "HI | LO"
            draw.text(
                (235, 61), 
                "HI|LO", 
                font=text_font, 
                fill=0, 
                anchor="rm"
            )

            # "NOW"
            draw.text(
                (107, 68), 
                "NOW", 
                font=text_font, 
                fill=0, 
                anchor="lb"
            )

            # # weather description
            # draw.text(
            #     (87, 95), 
            #     last_good["current_condition"][0]["weatherDesc"][0]["value"], 
            #     font=text_font, 
            #     fill=0, 
            #     anchor="lm")

            # last update time
            if weather is None and last_good is not None:
                draw.text(
                    (80, 117),
                    "ERROR",
                    font=text_font,
                    fill=0,
                    anchor="lb"
                )
            else:
                draw.text(
                    (80, 117),
                    time.strftime("%H:%M", time.localtime()),
                    font=text_font,
                    fill=0,
                    anchor="lb"
                )
        
            # finds the highest percent chance of rain for the day
            biggest_chance = 0

            for hour in range(0, len(last_good["weather"][0]["hourly"])):
                chance = last_good["weather"][0]["hourly"][hour]["chanceofrain"]
                
                if int(chance) > biggest_chance:
                    biggest_chance = int(chance)

            # "RAIN"
            draw.text(
                (5, 74), 
                "RAIN", 
                font=text_font, 
                fill=0
            )

            # rain chance percent
            draw.text(
                (30, 117), 
                str(biggest_chance) + "%", 
                font=text_font, 
                fill=0, 
                anchor="mb"
            )
            print("Precip chance: " + str(biggest_chance) + "%")

            if dev:
                image.show()
                update = False
                
            else:
                image = image.rotate(180)
                epd.display(epd.getbuffer(image))
                epd.sleep()
                sleep(1800)    

def fetch_weather():
    try:
        response = requests.get(
            'https://wttr.in/stl', 
            params={"format": "j1"},
            timeout=10
        )
        return response.json()            
        
    except:
        print(time.strftime("%H:%M", time.localtime()) + 
            " ALERT: Couldn't fetch weather data.")
        return None

        

def SignalHandler_SIGINT(SignalNumber, Frame):
    epd.init()
    epd.Clear(0xFF)
    print("Screen cleared. Sleeping.")
    epd.sleep()
    print('Exiting')
    sys.exit()

# regsiter signal with handler
signal.signal(signal.SIGINT,SignalHandler_SIGINT)

if __name__ == '__main__':
    main()
