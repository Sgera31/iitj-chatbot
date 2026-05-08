from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate


def to_roman(text: str, lang: str):
    if lang == "pan_Guru":
        return transliterate(text, sanscript.GURMUKHI, sanscript.ITRANS)

    if lang == "hin_Deva":
        return transliterate(text, sanscript.DEVANAGARI, sanscript.ITRANS)

    return text