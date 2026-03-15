from deep_translator import GoogleTranslator
import langdetect
from langdetect import detect_langs

def TransLate(text: str, scr: str, dest: str) -> str:
    """
        Перекладає текст з мови оригіналу на мову призначення.
        Параметри:
            text: Текст для перекладу.
            scr: Код мови оригіналу (наприклад, «en» для англійської, «auto» для автоматичного визначення).
            dest: Код мови призначення (наприклад, «fr» для французької).
        Повертає: Перекладений текст або рядок повідомлення про помилку.
    """
    if not text:
        return "ПОМИЛКА: Текст порожній."
    
    try:
        translator = GoogleTranslator(source=scr, target=dest.lower())
        translated = translator.translate(text)
        return translated
    except ValueError as e:
        return "ПОМИЛКА: Невідомий код або назва мови. Перевірте правильність введення."
    except Exception as e:
        return f"ПОМИЛКА під час перекладу: {str(e)}"

def LangDetect(text: str, set: str = "all") -> str:
    """
        Визначає мову тексту.
        Параметри:
            text: Текст для аналізу.
            set: "lang" (лише назва мови), "confidence" (лише коефіцієнт довіри), "all" (за замовчуванням).
        Повертає: Відформатований рядок на основі параметра 'set'.
    """
    if not text:
        return "ПОМИЛКА: Файл порожній."
    
    try:
        langs = detect_langs(text)
        if not langs:
            return "ПОМИЛКА: Не вдалося визначити мову."
            
        primary = langs[0]
        
        if set == "lang":
            return primary.lang
        elif set == "confidence":
            return round(primary.prob, 2)
        elif set == "all":
            return f"{primary.lang} (Коефіцієнт довіри: {round(primary.prob * 100, 2)}%)"
        else:
            return f"ПОМИЛКА: Невідомий параметр 'set' '{set}'. Використовуйте 'lang', 'confidence', або 'all'."
            
    except langdetect.LangDetectException as e:
        return "ПОМИЛКА: Не вдалося визначити мову. Вхідний текст, ймовірно, занадто короткий або не містить розпізнаваних символів."
    except Exception as e:
        return f"Error: {str(e)}"

def CodeLang(lang: str) -> str:
    """
        Перетворює назву мови на код або код на назву.
        Параметри:
            lang: Назва мови або код для перетворення.
        Повертає: Перетворене значення або повідомлення про помилку.
    """
    if not lang:
        return "ПОМИЛКА: Параметр мови порожній."
    
    langs_dict = GoogleTranslator().get_supported_languages(as_dict=True)

    if lang.lower() in langs_dict:
        return langs_dict[lang.lower()]

    clean_lang = lang.upper() 
    for name, code in langs_dict.items():
        if code.upper() == clean_lang:
            return name
            
    return f"ПОМИЛКА: назву '{lang}' не знайдено в списку підтримуваних."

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
        langs_dict = GoogleTranslator().get_supported_languages(as_dict=True)
    except Exception as e:
        result = f"ПОМИЛКА отримання списку доступних мов: {str(e)}"
        if out == "file":
            try:
                with open("supported_languages_error.txt", "w", encoding="utf-8") as f:
                    f.write(result)
                return "Звіт про помилки збережено."
            except Exception as f_err:
                return f"ПОМИЛКА збереження: {str(f_err)}"
        else:
            print(result)
            return result

    rows = []
    has_text_col = text is not None
    count = 1

    for name, code in langs_dict.items():
        row = [str(count), name, code]
        
        if has_text_col:
            try:
                translator = GoogleTranslator(source='auto', target=code)
                translated_text = translator.translate(text)
                row.append(translated_text)
            except Exception:
                row.append("-")
        else:
            row.append("")
        
        rows.append(row)
        count += 1
    
    if not rows:
        return "ПОМИЛКА: Не отримано даних про мови."

    col_widths = []
    for i, item in enumerate(rows[0]):
        col_widths.append(len(str(item)))

    if has_text_col:
        if col_widths[3] < 25:
            col_widths[3] = 25

    def pad(s, w):
        s_str = str(s) if s is not None else ""
        return s_str.ljust(w)
    
    out_lines = []

    max_widths = [
        len("#"),       
        len("Мова"),   
        len("ISO-639 код"),       
        25            
    ]
    if not text:
        max_widths = [len("#"), len("Мова"), len("ISO-639 код  ")]

    for r in rows:
        for i in range(len(max_widths)):
            if i >= len(r):
                continue
            
            val = r[i]
            length = len(str(val)) if val is not None else 0
            
            if length > max_widths[i]:
                max_widths[i] = length

    def pad(s, w):
        s_str = str(s) if s is not None else ""
        return s_str.ljust(w)

    def join_with_spaces(parts, separator=' '):
        """Об'єднує частини рядка з заданим роздільником, забезпечуючи рівномірні відступи."""
        return separator.join(parts)

    header_parts = []
    header_parts.append(pad("#", max_widths[0]))
    header_parts.append(pad("Мова", max_widths[1]))
    header_parts.append(pad("ISO-639 код", max_widths[2]))
    
    if text:
        header_parts.append(pad("Перекладений текст", max_widths[3]))

    header_line = join_with_spaces(header_parts)
    out_lines.append(header_line)

    num_cols = len(max_widths)
    total_header_width = sum(max_widths) + (num_cols - 1)
    separator_line = "-" * total_header_width
    out_lines.append(separator_line)

    for r in rows:
        line_parts = []
        for i in range(num_cols):
            val = r[i] if i < len(r) else ""
            padded_val = pad(val, max_widths[i])
            line_parts.append(padded_val)
        
        line = join_with_spaces(line_parts)
        out_lines.append(line)

    result = "\n".join(out_lines)

    if out == "file":
        try:
            with open("translation_languages.txt", "w", encoding="utf-8") as f:
                f.write(result)
            print("ОК. Файл 'translation_languages.txt' успішно створено.")
            return "ОК"
        except Exception as e:
            return f"ПОМИЛКА запису в файл: {str(e)}"
            
    elif out == "screen":           
        print(result)
        return result