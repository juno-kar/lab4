import multitranslator.module_gt4 as mt
import asyncio

async def main():
    text_to_translate = "Це інший текст для перевірки"
    target_language = "id"
    translated_text = await mt.TransLate(text=text_to_translate, scr='auto', dest=target_language)
    print(f"Переклад тексту '{text_to_translate}' на {mt.CodeLang(target_language)}: {translated_text}")

    await mt.LanguageList("file", "запис у файл")

    code = "es"
    print(f"Назва мови за кодом '{code}' : {mt.CodeLang(code)}")

    text = "πώς λειτουργεί αυτή η λειτουργία"
    print(f"Виявлено мову для '{text}': {await mt.LangDetect(text, 'all')}")

    text = "мова"
    print(f"Виявлено мову для '{text}': {await mt.LangDetect(text, '')}")

if __name__ == "__main__":
    asyncio.run(main())