from datetime import *
import time
import os
import select
import warnings
import subprocess

#we're going to pretend theres no problems until there is a problem
warnings.filterwarnings("ignore", category=DeprecationWarning)


try:
	from pynput.keyboard import Controller, Key, Listener
	use_keyboard = 0
except:
	try:
		use_keyboard = 1
		import tty
		import termios
	except:
		use_keyboard = 2

import sys

if use_keyboard == 0:
	keyboard = Controller()

#note: update all input to pynput in the future
"""
from pynput import keyboard

def on_press(key):
    try:
        if key.char == "f":
            print("f pressed")
    except AttributeError:
        pass

with keyboard.Listener(on_press=on_press) as listener:
    listener.join()
"""

global activated_ui
activated_ui = "main_menu"

settings = [False, False]

#whatever google told me to use to make sure pyinstaller doesnt fuck up file reading post compilation
def resource_path(relative_path):
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

if use_keyboard == 1:
	def get_key():
		if select.select([sys.stdin], [], [], 0) == ([sys.stdin], [], []):
			return sys.stdin.read(1)
		return None

	def ios_input(prompt=""):
		sys.stdout.write(prompt)
		sys.stdout.flush()
		chars = []

		while True:
			key = get_key()
			if not key:
				time.sleep(0.02)
				continue
			if key in ('\r', '\n'):        # Enter pressed
				sys.stdout.write('\r\n')
				sys.stdout.flush()
				return ''.join(chars)
			elif key in ('\x7f', '\x08'):  # Backspace / Delete pressed
				if chars:
					chars.pop()
					sys.stdout.write('\b \b')
					sys.stdout.flush()
			elif key.isprintable():        # Normal character
				chars.append(key)
				sys.stdout.write(key)
				sys.stdout.flush()

if use_keyboard == 1:
	old_settings = termios.tcgetattr(sys.stdin)


today = date.today()
start_of_year = date(today.year, 1, 1)
days_elapsed = (today - start_of_year).days
now = datetime.now()
readable = now.strftime("%I:%M:%S %p")
midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
elapsed = now - midnight
seconds_elapsed = elapsed.total_seconds()
running = True
day_of_year = datetime.now().timetuple().tm_yday
readable_current_date = now.strftime("%m/%d")

taking_input = False

global day_over
day_over = False

def addDay(s, c):
	return (date.today() + timedelta(days=c)).strftime("%m/%d")

def findNextDayOff(dy, dyo):
	i = 1
	while dy not in dyo:
		dy = addDay(dy, i)
		
	return dy

def returnSecondsAt(hour, minute, second):
	return ((hour*60)*60) + (minute*60) + second

def returnSecondsSince(hour, minute, second):
	now = datetime.now()
	readable = now.strftime("%H %M %S")
	readablespl = readable.split(" ")
	seconds = returnSecondsAt(int(readablespl[0]), int(readablespl[1]), int(readablespl[2]))
	seconds2 = returnSecondsAt(hour, minute, second)
	return seconds-seconds2

with open(resource_path('daystoignore.txt'), 'r') as file:
	daysoff = file.readlines()

	for i in range(len(daysoff)):
		daysoff[i] = daysoff[i].strip("\n")

def setMenu():
	global activated_ui

	activated_ui = "modify_schedule_menu"
	print("Loading...")

with open(resource_path('daydate.txt'), 'r') as file:
	day = file.readlines()
	for i in range(len(day)):
		day[i] = day[i].strip()

daytoset = addDay(day[1], 1)
daylettertoset = day[0].strip()

if seconds_elapsed < int(returnSecondsAt(7, 40, 0)):
	day_over = True

if (seconds_elapsed > 52000 or seconds_elapsed < 27600) or datetime.strptime(day[1], "%m/%d") < datetime.strptime(readable_current_date, "%m/%d"):
	#works if its the day before the day off,  does not work otherwise.  will fix later
	day_over = True
	next_day_found = False
	i = 1
	if day[1] == readable_current_date or datetime.strptime(daytoset, "%m/%d") < datetime.strptime(readable_current_date, "%m/%d"):
		while next_day_found != True or datetime.strptime(daytoset, "%m/%d") <= datetime.strptime(findNextDayOff(readable_current_date, daysoff), "%m/%d"):
			daytoset = addDay(day[1], i)
			i += 1
			if daytoset not in daysoff:
				if daylettertoset.strip("\n") == "A":
					daylettertoset = "B"
				elif daylettertoset.strip("\n") == "B":
					daylettertoset = "C"
				elif daylettertoset.strip("\n") == "C":
					daylettertoset = "D"
				elif daylettertoset.strip("\n") == "D":
					daylettertoset = "A"

				next_day_found = True
			print(f"{daytoset} | {daylettertoset}")

	with open(resource_path('daydate.txt'), 'w') as f:
		f.write(f"{daylettertoset}\n")
		f.write(daytoset)


input()



with open(resource_path('daydate.txt'), 'r') as file:
	day = file.readlines()
	for i in range(len(day)):
		day[i] = day[i].strip()

with open(resource_path('schedule.txt'), 'r') as file:
	schedule = file.readlines()

	for i in range(len(schedule)):
		schedule[i] = schedule[i].strip()

def load_schedule():
	global taking_input
	if taking_input == False:	
		clear_screen()

		print("═"*40)
		print(f"Period 1: {schedule[0]}")
		print(f"Period 2: {schedule[1]}")
		print(f"Period 3: {schedule[2]}")
		print(f"Period 4: {schedule[3]}")
		print(f"Period 5: {schedule[4]}")
		print(f"Period 6: {schedule[5]}")
		print(f"Period 7: {schedule[6]}")
		print(f"Period 8: {schedule[7]}")
		print(f"A Day Lunch: {schedule[8]}")
		print(f"B Day Lunch: {schedule[9]}")
		print(f"C Day Lunch: {schedule[10]}")
		print(f"D Day Lunch: {schedule[11]}")
		print("═"*40)
		print("E: Create Schedule")
		print("T: Write Current Schedule")
		print("R: Main Menu")
		print("═"*40)

def write_schedule():
	global activated_ui

	if activated_ui == "schedule_menu":
		with open(resource_path('schedule.txt'), 'w') as file:
			for item in schedule:
				file.write(f"{item}\n")

	print("Schedule Successfully Written!")

def modify_schedule():
	global activated_ui
	clear_screen()

	if activated_ui == "modify_schedule_menu":
		print("═"*40)
		print(f"(1) Period 1: {schedule[0]}")
		print(f"(2) Period 2: {schedule[1]}")
		print(f"(3) Period 3: {schedule[2]}")
		print(f"(4) Period 4: {schedule[3]}")
		print(f"(5) Period 5: {schedule[4]}")
		print(f"(6) Period 6: {schedule[5]}")
		print(f"(7) Period 7: {schedule[6]}")
		print(f"(8) Period 8: {schedule[7]}")
		print(f"(9) A Day Lunch: {schedule[8]}")
		print(f"(10) B Day Lunch: {schedule[9]}")
		print(f"(11) C Day Lunch: {schedule[10]}")
		print(f"(12) D Day Lunch: {schedule[11]}")
		print("═"*40)
		print("R: Main Menu")
		print("═"*40)

		taking_input = True
		if use_keyboard == 0:
			selected = input(">> ")
		else:
			selected = ios_input(">> ")

		if selected == '1':
			print("═"*40)
			print("What would you like to change it to (Period 1)?")
			print("═"*40)

			if use_keyboard == 0:
				change = input(">> ")
			else:
				change = ios_input(">> ")

			schedule[0] = change
		elif selected == '2':
			print("═"*40)
			print("What would you like to change it to (Period 2)?")
			print("═"*40)

			if use_keyboard == 0:
				change = input(">> ")
			else:
				change = ios_input(">> ")

			schedule[1] = change
		elif selected == '3':
			print("═"*40)
			print("What would you like to change it to (Period 3)?")
			print("═"*40)
			if use_keyboard == 0:
				change = input(">> ")
			else:
				change = ios_input(">> ")

			schedule[2] = change
		elif selected == '4':
			print("═"*40)
			print("What would you like to change it to (Period 4)?")
			print("═"*40)

			if use_keyboard == 0:
				change = input(">> ")
			else:
				change = ios_input(">> ")

			schedule[3] = change
		elif selected == '5':
			print("═"*40)
			print("What would you like to change it to (Period 5)?")
			print("═"*40)

			if use_keyboard == 0:
				change = input(">> ")
			else:
				change = ios_input(">> ")

			schedule[4] = change
		elif selected == '6':
			print("═"*40)
			print("What would you like to change it to (Period 6)?")
			print("═"*40)

			if use_keyboard == 0:
				change = input(">> ")
			else:
				change = ios_input(">> ")

			schedule[5] = change
		elif selected == '7':
			print("═"*40)
			print("What would you like to change it to (Period 7)?")
			print("═"*40)

			if use_keyboard == 0:
				change = input(">> ")
			else:
				change = ios_input(">> ")

			schedule[6] = change
		elif selected == '8':
			print("═"*40)
			print("What would you like to change it to (Period 8)?")
			print("═"*40)

			if use_keyboard == 0:
				change = input(">> ")
			else:
				change = ios_input(">> ")

			schedule[7] = change
		elif selected == '9':
			print("═"*40)
			print("What would you like to change it to (Lunch A Day)?")
			print("═"*40)

			if use_keyboard == 0:
				change = input(">> ")
			else:
				change = ios_input(">> ")

			schedule[8] = change
		elif selected == '10':
			print("═"*40)
			print("What would you like to change it to (Lunch B Day)?")
			print("═"*40)

			if use_keyboard == 0:
				change = input(">> ")
			else:
				change = ios_input(">> ")

			schedule[9] = change
		elif selected == '11':
			print("═"*40)
			print("What would you like to change it to (Lunch C Day)?")
			print("═"*40)

			if use_keyboard == 0:
				change = input(">> ")
			else:
				change = ios_input(">> ")

			schedule[10] = change
		elif selected == '12':
			print("═"*40)
			print("What would you like to change it to (Lunch D Day)?")
			print("═"*40)

			if use_keyboard == 0:
				change = input(">> ")
			else:
				change = ios_input(">> ")

			schedule[11] = change
		elif selected == 'R':
			taking_input = False
			activated_ui = "main_menu"
		elif selected == 'r':
			taking_input = False
			activated_ui = "main_menu"

		activated_ui = "main_menu"

def clear_screen():
	os.system('cls' if os.name == 'nt' else 'clear')

current_date = now.strftime("%m/%d/%Y")

def main_menu():
	global taking_input
	global activated_ui

	if taking_input == False:
		clear_screen()

		global now
		global readable
		global readable_current_date
		global current_date
		global midnight
		global elapsed
		global seconds_elapsed
		global listener
		global day


		print("═"*40)
		print(f"Date: {current_date}")
		print(f"Time: {readable}")
		if day_over:
			print(f"Next Day: {day[0]}")
			if readable_current_date == day[1].strip("\n"):
				print("═"*40)
				print(f"Time until first bell (7:40am) : {timedelta(seconds=int((returnSecondsAt(7, 40, 0) - seconds_elapsed)))}")
				print("═"*40)
			else:
				print("═"*40)
				print(f"Time until first bell (7:40am) : {timedelta(seconds=int((returnSecondsAt(24, 0, 0) - seconds_elapsed)+returnSecondsAt(7, 40, 0)))}")
				print("═"*40)
		else:
			print(f"Day: {day[0]}")
			if seconds_elapsed > returnSecondsAt(7, 40, 0) and seconds_elapsed < returnSecondsAt(8, 38, 0):
				print("═"*40)
				if day[0] == "A":
					print(f"Block 1 ({schedule[0]}): {timedelta(seconds=int(returnSecondsAt(8, 38, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "B":
					print(f"Block 1 ({schedule[3]}): {timedelta(seconds=int(returnSecondsAt(8, 38, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "C":
					print(f"Block 1 ({schedule[2]}): {timedelta(seconds=int(returnSecondsAt(8, 38, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "D":
					print(f"Block 1 ({schedule[2]}): {timedelta(seconds=int(returnSecondsAt(8, 38, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				print("═"*40)
			elif seconds_elapsed > returnSecondsAt(8, 38, 0) and seconds_elapsed < returnSecondsAt(8, 43, 0):
				print("═"*40)
				print(f"Announcements: {timedelta(seconds=int(returnSecondsAt(8, 43, 0) - returnSecondsSince(8, 38, 0)))} left in block")
				print("═"*40)
			elif seconds_elapsed > returnSecondsAt(8, 47, 0) and seconds_elapsed < returnSecondsAt(9, 45, 0):
				print("═"*40)
				if day[0].strip("\n") == "A":
					print(f"Block 2 ({schedule[1]}): {timedelta(seconds=int(returnSecondsAt(9, 45, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "B":
					print(f"Block 2 ({schedule[0]}): {timedelta(seconds=int(returnSecondsAt(9, 45, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "B":
					print(f"Block 2 ({schedule[3]}): {timedelta(seconds=int(returnSecondsAt(9, 45, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "D":
					print(f"Block 2 ({schedule[2]}): {timedelta(seconds=int(returnSecondsAt(9, 45, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				print("═"*40)
			elif seconds_elapsed > returnSecondsAt(9, 49, 0) and seconds_elapsed < returnSecondsAt(10, 47, 0):
				print("═"*40)
				if day[0] == "A":
					print(f"Block 3 ({schedule[2]}): {timedelta(seconds=int(returnSecondsAt(10, 47, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "B":
					print(f"Block 3 ({schedule[1]}): {timedelta(seconds=int(returnSecondsAt(10, 47, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				if day[0] == "C":
					print(f"Block 3 ({schedule[0]}): {timedelta(seconds=int(returnSecondsAt(10, 47, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				if day[0] == "C":
					print(f"Block 3 ({schedule[3]}): {timedelta(seconds=int(returnSecondsAt(10, 47, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				print("═"*40)
			elif seconds_elapsed > returnSecondsAt(9, 49, 0) and seconds_elapsed < returnSecondsAt(10, 47, 0):
				if day[0] == "A":
					if schedule[8] == "1" and returnSecondsSince(11, 23, 0) < 0:
						print("═"*40)
						print(f"Lunch 1: {timedelta(seconds=int(returnSecondsAt(11, 23, 0) - returnSecondsSince(10, 51, 0)))} left in block")
						print("═"*40)
					elif schedule[8] == "1" and returnSecondsSince(11, 23, 0) > 0:
						print("═"*40)
						print(f"Block 4 ({schedule[4]}): {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[8] == "2" and returnSecondsSince(11, 27, 0) < 0:
						print("═"*40)
						print(f"Block 4 ({schedule[4]}): {timedelta(seconds=int(returnSecondsAt(11, 23, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[8] == "2" and returnSecondsSince(11, 55, 0) > 0:
						print("═"*40)
						print(f"Block 4 ({schedule[4]}): {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[8] == "2" and returnSecondsSince(11, 23, 0) > 0 and returnSecondsSince(11, 55, 0) < 0:
						print("═"*40)
						print(f"Lunch 2: {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(11, 27, 0)))} left in block")
						print("═"*40)
					elif schedule[8] == "3" and returnSecondsSince(11, 55, 0) < 0:
						print("═"*40)
						print(f"Block 4 ({schedule[4]}): {timedelta(seconds=int(returnSecondsAt(11, 55, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[8] == "3" and returnSecondsSince(11, 55, 0) > 0:
						print("═"*40)
						print(f"Lunch 3: {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
				elif day[0] == "B":
					if schedule[9] == "1" and returnSecondsSince(11, 23, 0) < 0:
						print("═"*40)
						print(f"Lunch 1: {timedelta(seconds=int(returnSecondsAt(11, 23, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[9] == "1" and returnSecondsSince(11, 23, 0) > 0:
						print("═"*40)
						print(f"Block 4 ({schedule[7]}): {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[9] == "2" and returnSecondsSince(11, 27, 0) < 0:
						print("═"*40)
						print(f"Block 4 ({schedule[7]}): {timedelta(seconds=int(returnSecondsAt(11, 23, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[9] == "2" and returnSecondsSince(11, 55, 0) > 0:
						print("═"*40)
						print(f"Block 4 ({schedule[7]}): {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[9] == "2" and returnSecondsSince(11, 23, 0) > 0 and returnSecondsSince(11, 55, 0) < 0:
						print("═"*40)
						print(f"Lunch 2: {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[9] == "3" and returnSecondsSince(11, 55, 0) < 0:
						print("═"*40)
						print(f"Block 4 ({schedule[7]}): {timedelta(seconds=int(returnSecondsAt(11, 55, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[9] == "3" and returnSecondsSince(11, 55, 0) > 0:
						print("═"*40)
						print(f"Lunch 3: {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
				elif day[0] == "C":
					if schedule[10] == "1" and returnSecondsSince(11, 23, 0) < 0:
						print("═"*40)
						print(f"Lunch 1: {timedelta(seconds=int(returnSecondsAt(11, 23, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[10] == "1" and returnSecondsSince(11, 23, 0) > 0:
						print("═"*40)
						print(f"Block 4 ({schedule[6]}): {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[10] == "2" and returnSecondsSince(11, 27, 0) < 0:
						print("═"*40)
						print(f"Block 4 ({schedule[6]}): {timedelta(seconds=int(returnSecondsAt(11, 23, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[10] == "2" and returnSecondsSince(11, 55, 0) > 0:
						print("═"*40)
						print(f"Block 4 ({schedule[6]}): {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[10] == "2" and returnSecondsSince(11, 23, 0) > 0 and returnSecondsSince(11, 55, 0) < 0:
						print("═"*40)
						print(f"Lunch 2: {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[10] == "3" and returnSecondsSince(11, 55, 0) < 0:
						print("═"*40)
						print(f"Block 4 ({schedule[6]}): {timedelta(seconds=int(returnSecondsAt(11, 55, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[10] == "3" and returnSecondsSince(11, 55, 0) > 0:
						print("═"*40)
						print(f"Lunch 3: {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
				elif day[0] == "D":
					if schedule[11] == "1" and returnSecondsSince(11, 23, 0) < 0:
						print("═"*40)
						print(f"Lunch 1: {timedelta(seconds=int(returnSecondsAt(11, 23, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[11] == "1" and returnSecondsSince(11, 23, 0) > 0:
						print("═"*40)
						print(f"Block 4 ({schedule[5]}): {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[11] == "2" and returnSecondsSince(11, 27, 0) < 0:
						print("═"*40)
						print(f"Block 4 ({schedule[5]}): {timedelta(seconds=int(returnSecondsAt(11, 23, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[11] == "2" and returnSecondsSince(11, 55, 0) > 0:
						print("═"*40)
						print(f"Block 4 ({schedule[5]}): {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[11] == "2" and returnSecondsSince(11, 23, 0) > 0 and returnSecondsSince(11, 55, 0) < 0:
						print("═"*40)
						print(f"Lunch 2: {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[11] == "3" and returnSecondsSince(11, 55, 0) < 0:
						print("═"*40)
						print(f"Block 4 ({schedule[5]}): {timedelta(seconds=int(returnSecondsAt(11, 55, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
					elif schedule[11] == "3" and returnSecondsSince(11, 55, 0) > 0:
						print("═"*40)
						print(f"Lunch 3: {timedelta(seconds=int(returnSecondsAt(12, 27, 0) - returnSecondsSince(0, 0, 0)))} left in block")
						print("═"*40)
			elif seconds_elapsed < returnSecondsAt(13, 29, 0) and seconds_elapsed > returnSecondsAt(12, 31, 0):
				print("═"*40)
				if day[0] == "A":
					print(f"Block 5 ({schedule[5]}): {timedelta(seconds=int(returnSecondsAt(13, 29, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "B":
					print(f"Block 5 ({schedule[4]}): {timedelta(seconds=int(returnSecondsAt(13, 29, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "C":
					print(f"Block 5 ({schedule[8]}): {timedelta(seconds=int(returnSecondsAt(13, 29, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "D":
					print(f"Block 5 ({schedule[7]}): {timedelta(seconds=int(returnSecondsAt(13, 29, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				print("═"*40)
			elif seconds_elapsed > returnSecondsAt(13, 29, 0) and seconds_elapsed < returnSecondsAt(14, 31, 0):
				print("═"*40)
				if day[0] == "A":
					print(f"Block 6: {timedelta(seconds=int(returnSecondsAt(14, 31, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "B":
					print(f"Block 6: {timedelta(seconds=int(returnSecondsAt(14, 31, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "C":
					print(f"Block 6: {timedelta(seconds=int(returnSecondsAt(14, 31, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				elif day[0] == "D":
					print(f"Block 6: {timedelta(seconds=int(returnSecondsAt(14, 31, 0) - returnSecondsSince(0, 0, 0)))} left in block")
				print("═"*40)
		print("Tomorrows Agenda:")
		if day[0] == "A":
			print(f"Block 1 - {schedule[0]}")
			print(f"Block 2 - {schedule[1]}")
			print(f"Block 3 - {schedule[2]}")
			if schedule[8] == "1":
				print(f"Lunch 1")
				print(f"Block 4 - {schedule[4]}")
			elif schedule[8] == "2":
				print(f"Lunch 2")
				print(f"Block 4 - {schedule[4]}")
				print(f"Lunch 2")
			elif schedule[8] == "3":
				print(f"Block 4 - {schedule[4]}")
				print(f"Lunch 3")
			print(f"Block 5 - {schedule[5]}")
			print(f"Block 6 - {schedule[6]}")
		elif day[0] == "B":
			print(f"Block 1 - {schedule[3]}")
			print(f"Block 2 - {schedule[0]}")
			print(f"Block 3 - {schedule[1]}")
			if schedule[9] == "1":
				print(f"Lunch 1")
				print(f"Block 4 - {schedule[7]}")
			elif schedule[9] == "2":
				print(f"Lunch 2")
				print(f"Block 4 - {schedule[7]}")
				print(f"Lunch 2")
			elif schedule[9] == "3":
				print(f"Block 4 - {schedule[7]}")
				print(f"Lunch 3")
			print(f"Block 5 - {schedule[4]}")
			print(f"Block 6 - {schedule[5]}")
		elif day[0] == "C":
			print(f"Block 1 - {schedule[2]}")
			print(f"Block 2 - {schedule[3]}")
			print(f"Block 3 - {schedule[0]}")
			if schedule[10] == "1":
				print(f"Lunch 1")
				print(f"Block 4 - {schedule[6]}")
			elif schedule[10] == "2":
				print(f"Lunch 2")
				print(f"Block 4 - {schedule[6]}")
				print(f"Lunch 2")
			elif schedule[10] == "3":
				print(f"Block 4 - {schedule[6]}")
				print(f"Lunch 3")
			print(f"Block 5 - {schedule[7]}")
			print(f"Block 6 - {schedule[4]}")
		elif day[0] == "D":
			print(f"Block 1 - {schedule[1]}")
			print(f"Block 2 - {schedule[2]}")
			print(f"Block 3 - {schedule[3]}")
			if schedule[11] == "1":
				print(f"Lunch 1")
				print(f"Block 4 - {schedule[5]}")
			elif schedule[11] == "2":
				print(f"Lunch 2")
				print(f"Block 4 - {schedule[5]}")
				print(f"Lunch 2")
			elif schedule[11] == "3":
				print(f"Block 4 - {schedule[5]}")
				print(f"Lunch 3")
			print(f"Block 5 - {schedule[6]}")
			print(f"Block 6 - {schedule[7]}")
		print("═"*40)	
		print("F: Schedule Menu")
		print("Q: Exit Program")
		print("═"*40)

def exit_program():
	global running
	running = False

def on_press(key):
	global activated_ui
	global running
	global listener

	try:
		if key.char == 'q':
			running = False
			return False
		elif key.char == 'f' and activated_ui == "main_menu":
			activated_ui = "schedule_menu"
		elif key.char == 's' and activated_ui == "main_menu":
			activated_ui = "settings_menu"
		elif key.char == 'r' and (activated_ui == "schedule_menu" or activated_ui == "settings_menu"):
			activated_ui = "main_menu"
		elif key.char == 'e' and activated_ui == "schedule_menu":
			activated_ui = "modify_schedule_menu"
		elif key.char == 't' and activated_ui == "schedule_menu":
			write_schedule()

		elif key.char == 'f' and activated_ui == "settings_menu":
			pass
		elif key.char == 'g' and activated_ui == "settings_menu":
			import subprocess

			# Run 'git pull' inside the target directory
			result = subprocess.run(
			["git", "pull"],
				capture_output=True,
				text=True,
				check=True
			)

			print(result.stdout)
	except AttributeError:
		pass

def settings_menu():
	print("═"*40)
	print(f"F: Activate Debug Mode ({"ACTIVATED" if settings[0] == True else "DEACTIVATED"})")
	print(f"G: Attempt Update ({"ACTIVATED" if settings[1] == True else "DEACTIVATED"})")
	print("R: Main Menu")
	print("═"*40)
	
if use_keyboard == 0:
	listener = Listener(on_press=on_press)
	listener.start()

if use_keyboard == 0:
	while running:
		now = datetime.now()
		readable = now.strftime("%I:%M:%S %p")
		readable_current_date = now.strftime("%m/%d")
		midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
		elapsed = now - midnight
		seconds_elapsed = elapsed.total_seconds()

		if activated_ui == "main_menu":
			main_menu()
		elif activated_ui == "schedule_menu":
			load_schedule()
		elif activated_ui == "modify_schedule_menu":
			modify_schedule()
		elif activated_ui == "settings_menu":
			settings_menu()

		time.sleep(0.25)
		clear_screen()
else:
	try:
		tty.setcbreak(sys.stdin.fileno())
		while running:
			now = datetime.now()
			readable = now.strftime("%I:%M:%S %p")
			readable_current_date = now.strftime("%m/%d")
			midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
			elapsed = now - midnight
			seconds_elapsed = elapsed.total_seconds()

			if activated_ui == "main_menu":
				main_menu()
			elif activated_ui == "schedule_menu":
				load_schedule()
			elif activated_ui == "modify_schedule_menu":
				modify_schedule()
			elif activated_ui == "settings_menu":
				settings_menu()

			key = get_key()

			try:
				if key == 'q':
					running = False
				elif key == 'f' and activated_ui == "main_menu" == True and taking_input == False:
					load_schedule()
				elif key == 's'and activated_ui == "main_menu" == True and taking_input == False:
					settings_menu()
				elif key == 'r' and (activated_ui == "schedule_menu" or activated_ui == "settings_menu") and taking_input == False:
					main_menu()
				elif key == 'e' and activated_ui == "schedule_menu"and taking_input == False:
					modify_schedule()
				elif key == 't' and activated_ui == "schedule_menu" and taking_input == False:
					write_schedule()

				elif key == 'f' and activated_ui == "settings_menu":
					pass
				elif key == 'g' and activated_ui == "settings_menu":
					import subprocess

					# Run 'git pull' inside the target directory
					result = subprocess.run(
					["git", "pull"],
						capture_output=True,
						text=True,
						check=True
					)

			except AttributeError:
				pass

			time.sleep(0.25)
			clear_screen()
	finally:
		if use_keyboard == 1:
			termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)