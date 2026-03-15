import multitranslator.module_dt as mt

if __name__ == "__main__":
    text_to_translate = "One more language check"
    target_language = "id"
    translated_text = mt.TransLate(text=text_to_translate, scr='auto', dest=target_language)
    print(f"Переклад тексту '{text_to_translate}' на {mt.CodeLang(target_language)}: {translated_text}")

    list = mt.LanguageList("screen")

    code = "pl"
    print(f"Назва мови за кодом '{code}' : {mt.CodeLang(code)}")

    text = "detekcija jezika u modulu"
    print(f"Виявлено мову для '{text}': {mt.LangDetect(text, "all")}")