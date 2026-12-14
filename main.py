"""
main.py  -  DiscreteLab main menu  (Team Leader: Ahmed Abdelbaky Ibrahim Abdelrahim)

DiscreteLab: A Discrete Structures Toolkit with a Smart Exam Scheduler
Team: Ahmed Abdelbaky (leader) - Mohanad Abdelaziz - Eslam Akram -
      Ibrahim Gaber - Nour Eldin Ahmed

Run:  python main.py      (console version)
      python app.py       (graphical interface)
Tip:  in every input, just press Enter to use the demo values.
"""
import sets_module
import logic_module
import relations_module
import graph_module
import scheduler
from utils import header, cyan, green, yellow, bold, red, ask

MENU = [
    ("Set Operations", sets_module.run),
    ("Boolean Logic & Truth Tables", logic_module.run),
    ("Relations & Their Properties", relations_module.run),
    ("Graph Coloring", graph_module.run),
    ("Smart Exam Scheduler (uses all concepts)", scheduler.run),
]

BANNER = r"""
  ____  _                   _       _          _
 |  _ \(_)___  ___ _ __ ___| |_ ___| |    __ _| |__
 | | | | / __|/ __| '__/ _ \ __/ _ \ |   / _` | '_ \
 | |_| | \__ \ (__| | |  __/ ||  __/ |__| (_| | |_) |
 |____/|_|___/\___|_|  \___|\__\___|_____\__,_|_.__/
"""


def main():
    print(cyan(BANNER))
    print(bold("   Discrete Structures Toolkit + Smart Exam Scheduler"))
    print(yellow("   Team: Ahmed (Leader) | Mohanad | Eslam | Ibrahim | Nour Eldin"))
    while True:
        header("MAIN MENU")
        for i, (name, _) in enumerate(MENU, 1):
            print(f"   {green(str(i))}. {name}")
        print(f"   {red('0')}. Exit")
        choice = ask("Choose an option")
        if choice == "0":
            print(green("\nThank you for using DiscreteLab. Goodbye!\n"))
            break
        if choice.isdigit() and 1 <= int(choice) <= len(MENU):
            try:
                MENU[int(choice) - 1][1]()
            except KeyboardInterrupt:
                print(red("\n  Cancelled. Back to menu."))
            except Exception as err:            # keep the program alive on bad input
                print(red(f"\n  Error: {err}. Please check your input and try again."))
        else:
            print(red("  Invalid choice, please enter a number from the menu."))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBye!")
