import sys
import googletrans as gt

def check_python_version():
    version = sys.version_info
    if version.major >= 3 and version.minor >= 13:
        print(f"[ПОМИЛКА] Виявлено несумісну версію.")
        print(f"Поточна версія: {version.major}.{version.minor}.{version.micro}")
        print("googletrans 3.1.0a0 вимагає версії Python, нижчої за 3.13.")
        print("Будь ласка, застосуйте версію Python, старішу за 3.13, або оберіть інший модуль.")
        return False
    return True

if not check_python_version():
    exit(1)

def TransLate(text: str, scr: str, dest: str) -> str:
    """
        Перекладає текст з мови оригіналу на мову призначення.
        Параметри:
            text: Текст для перекладу.
            scr: Код мови оригіналу (наприклад, «en» для англійської, «auto» для автоматичного визначення).
            dest: Код мови призначення (наприклад, «fr» для французької).
        Повертає: Перекладений текст або рядок повідомлення про помилку.
    """
    try:
        options = None
        if scr.lower() != 'auto':
            options = {'src': scr}

        translator = gt.Translator()
        result = translator.translate(text, dest=dest, src=scr, lang=options)
        
        if result and hasattr(result, 'text'):
            return result.text
        else:
            return "ПОМИЛКА: Результат перекладу порожній."

    except Exception as e:
        return f"Error: {str(e)}"

def LangDetect(text: str, set: str = "all") -> str:
    """
        Визначає мову тексту.
        Параметри:
            text: Текст для аналізу.
            set: "lang" (лише назва мови), "confidence" (лише коефіцієнт довіри), "all" (за замовчуванням).
        Повертає: Відформатований рядок на основі параметра 'set'.
    """
    try:
        translator = gt.Translator()
        result = translator.detect(text)
        
        if result:
            lang_name = result.lang
            confidence = result.confidence
            
            if set == "lang":
                return lang_name
            elif set == "confidence":
                return f"{confidence:.4f}"
            else:
                return f"Мова: {lang_name}, Коефіцієнт довіри: {confidence:.4f}"
        else:
            return "ПОМИЛКА: Визначення мови повернуло порожній результат."

    except Exception as e:
        return f"Error: {str(e)}"
    
def CodeLang(lang: str) -> str:
    """
        Перетворює назву мови на код або код на назву.
        Параметри:
            lang: Назва мови або код для перетворення.
        Повертає: Перетворене значення або повідомлення про помилку.
    """
    lang = lang.lower().strip()
    if lang is None:
        return "ПОМИЛКА: Неправильні вхідні дані."

    if lang in gt.LANGUAGES:
        return gt.LANGUAGES[lang]

    for code, name in gt.LANGUAGES.items():
        if name.lower() == lang:
            return code
    return "ПОМИЛКА: назву або код мови не знайдено в списку підтримуваних."

def LanguageList(out: str = "screen", text: str = None) -> str:
    """
        Відображає таблицю всіх підтримуваних мов з додатковим перекладом.
        Параметри:
            out: "screen" (друк) або "file" (зберегти в supported_languages.txt)
            text: Додатковий текст для перекладу.
        Забезпечує вирівнювання всіх рядків з фіксованою шириною стовпців.
    """
    print("\nСписок підтримуваних мов: завантажується...")
    try:
        all_langs = gt.LANGUAGES
        sorted_items = sorted(all_langs.items(), key=lambda x: x[0])

        rows = []
        
        headers = ["#", "Мова", "ISO-639 код"]
        if text:
            headers.append("Перекладений текст")

        for index, (name, code) in enumerate(sorted_items, 1):
            row_data = [
                str(index),
                name,
                code]
            
            if text:
                try:
                    trans_result = gt.Translator().translate(text, src="auto", dest=code)
                    trans_text = trans_result.text if hasattr(trans_result, 'text') else ""
                    row_data.append(trans_text)
                except Exception:
                    row_data.append(f"ПОМИЛКА")
            
            rows.append(row_data)
            
        widths = [len(str(h)) for h in headers]
        
        if rows:
            for row in rows:
                for i, cell in enumerate(row):
                    current_len = len(str(cell))
                    if current_len > widths[i]:
                        widths[i] = current_len

        separator_width = sum(w + 2 for w in widths)

        if out == "screen":
            header_str = "  ".join(h.ljust(w + 1) for h, w in zip(headers, widths))
            print(header_str)
            
            sep_line = "-" * separator_width
            print(sep_line)
            
            for row in rows:
                formatted_row = []
                for cell, width in zip(row, widths):
                    cell_str = str(cell)
                    padding = width - len(cell_str)
                    padded_cell = cell_str + (" " * padding)
                    formatted_row.append(padded_cell)
                
                print(" | ".join(formatted_row))
            return "ОК"
    
        elif out == "file":
            try:
                with open("translation_languages.txt", "w", encoding="utf-8") as f:
                    f.write(formatted_row)
                print("ОК. Файл 'translation_languages.txt' успішно створено.")
                return "ОК"
            except Exception as e:
                return f"ПОМИЛКА запису в файл: {str(e)}"
        
    except Exception as e:
        return f"ПОМИЛКА: Не вдалося отримати список мов: {str(e)}"
