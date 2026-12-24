"""Write a short, targeted wordlist: names from the engagement, with
the years and endings people add to make a "strong" password.

Usage: python3 words.py name [name ...] > words.txt
"""
import sys

YEARS = [str(y) for y in range(2015, 2028)]
for name in sys.argv[1:]:
    forms = [name.lower(), name.capitalize(), name.upper()]
    for base in dict.fromkeys(forms):     # in order, no repeats
        for year in [""] + YEARS:
            for end in ["", "!"]:
                print(base + year + end)
