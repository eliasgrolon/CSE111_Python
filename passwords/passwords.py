"""
Author: Elias Gabriel Rolon
Purpose: I develop a verifying strenght password program and added a random password generator, who provides random and secure passwords. 
"""
import random

LOWER=["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z"]
UPPER=["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z"]
DIGITS=["0","1","2","3","4","5","6","7","8","9"]
SPECIAL=["!", "@", "#", "$", "%", "^", "&", "*", "(", ")", "-", "_", "=", "+", "[", "]", "{", "}", "|", ";", ":", "'", "\"", ",", ".", "<", ">", "?", "/", "\\","`", "~"]

def word_in_file(word, filename, case_sensitive = False):
    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            clean_line = line.strip()
            if not case_sensitive :
                if clean_line.lower() == word.lower():
                    return True    
            else:
                if clean_line == word:
                    return True
    return False
    
def word_has_character(word, character_list):
    for char in word:
        if char in character_list:
            return True
    return False

def word_complexity(word):
    complexity = 0
    if word_has_character (word, LOWER):
        complexity += 1
    if word_has_character (word, UPPER):
        complexity += 1
    if word_has_character (word, DIGITS):
        complexity += 1
    if word_has_character (word, SPECIAL):
        complexity += 1
    return complexity

def password_strength(password, min_length=10, strong_length=16):
    if word_in_file (password, "wordlist.txt", case_sensitive = False) == True:
        print("Password is a dictionary word and is not secure.")
        return 0
    if word_in_file (password, "toppasswords.txt", case_sensitive = True) == True:
        print("Password is a commonly used password and is not secure.")
        return 0
    if len(password) < min_length:
        print("Password is too short and is not secure.")
        return 1
    if len(password) >= strong_length:
        print ("Password is long, length trumps complexity this is a good password.")
        return 5
            
    return 1 + word_complexity(password)    
    
def main():
    while True:
        password = input("Enter a password (or 'g' to generate a password, 'q' to quit): ")
        if password == 'q' or password == 'Q':
            break
            
        elif password.lower() == 'g':
            all_chars = LOWER + UPPER + DIGITS + SPECIAL
            generated_password = "".join(random.choice(all_chars) for _ in range(12))
            print(f"\nGenerated Password: {generated_password}")
            
            strength = password_strength(generated_password)
            print(f"Password strenght: {strength}\n")
            
        else:
            strength = password_strength(password)
            print(f"Password strength: {strength}\n")
            
if __name__ == "__main__":
    main()