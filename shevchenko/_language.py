"""Ukrainian language primitives shared by the declension modules."""

MASCULINE = "masculine"
FEMININE = "feminine"
GENDERS = (MASCULINE, FEMININE)

NOMINATIVE = "nominative"
GENITIVE = "genitive"
DATIVE = "dative"
ACCUSATIVE = "accusative"
ABLATIVE = "ablative"
LOCATIVE = "locative"
VOCATIVE = "vocative"
CASES = (NOMINATIVE, GENITIVE, DATIVE, ACCUSATIVE, ABLATIVE, LOCATIVE, VOCATIVE)

NOUN = "noun"
ADJECTIVE = "adjective"

# Letter -> 1-based position in the Ukrainian alphabet; 0 is reserved for
# padding/unknown characters in the classifier input encoding.
ALPHABET_ENCODING = {
    letter: index
    for index, letter in enumerate("абвгґдеєжзиіїйклмнопрстуфхцчшщьюя", start=1)
}

_VOWELS = set("аоуеиіяюєїАОУЕИІЯЮЄЇ")


def is_monosyllable(word):
    return sum(letter in _VOWELS for letter in word) == 1


def copy_letter_case(template_word, target_word):
    """Reapply the letter-case pattern of ``template_word`` onto ``target_word``.

    When the target is longer than the template, the case of the template's
    last letter is extended over the remainder.
    """
    result = []
    for index, target_letter in enumerate(target_word):
        if index < len(template_word):
            template_letter = template_word[index]
        elif template_word:
            template_letter = template_word[-1]
        else:
            template_letter = ""
        if template_letter == template_letter.lower():
            result.append(target_letter.lower())
        elif template_letter == template_letter.upper():
            result.append(target_letter.upper())
        else:
            result.append(target_letter)
    return "".join(result)
