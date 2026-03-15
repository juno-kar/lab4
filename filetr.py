import asyncio
import json
import os
import re

async def run_program():
    """
    Асинхронна функція з логікою перекладу файлу.
    """
    config_path = "config.json"
    if not os.path.exists(config_path):
        print("ПОМИЛКА: Конфігураційний файл 'config.json' не знайдено.")
        return

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        print(f"ПОМИЛКА: Не вдалося прочитати конфігурацію. Перевірте конфігураційний файл на помилки. {e}")
        return

    input_file_name = config.get("input_file", "text.txt")
    target_lang = config.get("target_lang", "en")
    module_name_key = config.get("translator_module", "googletrans_v4")
    limit_sentences = config.get("limit_sentences", -1) 
    output_mode = config.get("output_mode", "screen")

    if module_name_key == "googletrans_v3":
        import multitranslator.module_gt3 as mt

    elif module_name_key == "googletrans_v4":
        import multitranslator.module_gt4 as mt

    elif module_name_key == "deep_translator":
        import multitranslator.module_dt as mt
        
    if not input_file_name or not os.path.exists(input_file_name):
        print(f"ПОМИЛКА: Файлу '{input_file_name}' не існує.")
        return

    input_path = os.path.abspath(input_file_name)
    
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"ПОМИЛКА: Не вдалося прочитати файл '{input_file_name}'. {e}")
        return

    file_size = os.path.getsize(input_path)
    char_count = len(content)
    
    sentence_count = len(re.findall(r'[^.!?]+[.!?]+', content))
    
    if target_lang:
        lang_display = target_lang

    print(f"Назва файлу: {input_file_name}")
    print(f"Розмір файлу: {file_size} байт")
    print(f"Кількість символів: {char_count}")
    print(f"Кількість речень: {sentence_count}")
    lang_display = mt.CodeLang(target_lang) if (len(mt.CodeLang(target_lang)) > len(target_lang)) else target_lang

    if (module_name_key == "deep_translator" or module_name_key=="googletrans_v3"):
        orig_lang = mt.LangDetect(content, 'lang')
    else:
        orig_lang = await mt.LangDetect(content, 'lang')
    print(f"Мова тексту до перекладу: {mt.CodeLang(orig_lang) if (len(mt.CodeLang(orig_lang)) > len(orig_lang)) else orig_lang}")

    if sentence_count == 0:
        print("ПОМИЛКА: В файлі не виявлено речень!")
        print("Завершення програми...")
        return
    
    sentence_matches = re.findall(r'[^.!?]+[.!?]+', content)
    
    if limit_sentences > 0:
        text_to_translate = " ".join(sentence_matches[:limit_sentences])
    else:
        text_to_translate = content

    try:
        print("-" * 30)
        api_target = target_lang
        if output_mode == "screen":
            print(f"Мова перекладу: {lang_display}")
            print(f"Застосовуваний модуль: {module_name_key}")
        if (module_name_key == "deep_translator" or module_name_key=="googletrans_v3"):
            translated_text = mt.TransLate(text=text_to_translate, scr='auto', dest=lang_display)
        else:
            translated_text = await mt.TransLate(text=text_to_translate, scr='auto', dest=lang_display)

        if translated_text.startswith("ПОМИЛКА"):
            print(f"Помилка перекладу: {translated_text}")
            return

        if not translated_text:
            print("ПОМИЛКА: Результат перекладу не надійшов(порожній).")
            return
        if output_mode == "screen":
            print(f"\nПерекладений текст:\n{translated_text}")
        elif output_mode == "file":
            try:
                base_path = os.path.splitext(input_path)[0]
                full_output_path = f"{base_path}_{api_target}.txt"
                
                with open(full_output_path, 'w', encoding='utf-8') as out_f:
                    out_f.write(translated_text)
                
                print("Ok")
            except Exception as write_error:
                print(f"Помилка запису в файл: {write_error}")

    except Exception as trans_error:
            print(f"Помилка перекладу: {trans_error}")
            print("Error")
            return
                
    except Exception as e:
        print(f"Помилка під час виконання перекладу: {e}")
        print("Error")

if __name__ == "__main__":
    asyncio.run(run_program())
