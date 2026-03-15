import multitranslator.module_gt3 as mt

if __name__ == "__main__":
    text_to_translate = "Привіт, як справи?"
    target_language = "id"
    translated_text = mt.TransLate(text=text_to_translate, scr='auto', dest=target_language)
    print(f"Переклад тексту '{text_to_translate}' на {mt.CodeLang(target_language)}: {translated_text}")

    mt.LanguageList("screen", "приклад перекладу з googletrans_v3")

    code = "fi"
    print(f"Назва мови за кодом '{code}' : {mt.CodeLang(code)}")

    text = "Bu bir iş kontrolü"
    print(f"Виявлено мову для '{text}': {mt.LangDetect(text, "all")}")
