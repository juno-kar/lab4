import asyncio
from email.mime import text
import googletrans as gt
import sys

_shared_translator = gt.Translator() 

def check_python_version():
    version = sys.version_info
    if version.major <= 3 and version.minor < 13:
        print(f"[ПОМИЛКА] Виявлено несумісну версію.")
        print(f"Поточна версія: {version.major}.{version.minor}.{version.micro}")
        print("googletrans 4.0.2 вимагає версії Python, вищої за 3.13 або рівної їй.")
        print("Будь ласка, застосуйте версію Python 3.13 або новішу, або оберіть інший модуль.")
        return False
    return True

if not check_python_version():
   exit(1)

async def TransLate(text: str, scr: str, dest: str) -> str:
    """
        Перекладає текст з мови оригіналу на мову призначення.
        Параметри:
            text: Текст для перекладу.
            scr: Код мови оригіналу (наприклад, «en» для англійської, «auto» для автоматичного визначення).
            dest: Код мови призначення (наприклад, «fr» для французької).
        Повертає: Перекладений текст або рядок повідомлення про помилку.
    """
    if not text or not scr or not dest:
        return "ПОМИЛКА: Параметри не заповнені."

    try:
        # 1. Нормалізація коду: перетворюємо назву або 3-літерний код у валідний код API
        target = dest.lower().strip()
        
        # Спроба знайти короткий код через вбудований словник (напр. abkhaz -> ab)
        if target not in gt.LANGUAGES:
            for code, name in gt.LANGUAGES.items():
                if name.lower() == target or (len(target) == 3 and target[:2] == code):
                    target = code
                    break

        if scr.lower() == 'auto':
            detection = await _shared_translator.detect(text)
            scr = detection.lang if detection and detection.lang else 'auto'

        # 2. Переклад
        trans = await _shared_translator.translate(text, src=scr, dest=target)
        
        if trans and hasattr(trans, 'text'):
            # Перевірка на "тихий збій": якщо Google повернув оригінал
            if trans.text.strip().lower() == text.strip().lower() and scr != target:
                return f"УВАГА: API повернуло оригінал для '{dest}'"
            return trans.text
        
        return "ПОМИЛКА: Результат порожній."
    except Exception as e:
        return f"Помилка: {str(e)}"


async def LangDetect(text: str, set: str = "all") -> str:
    """
        Визначає мову тексту.
        Параметри:
            text: Текст для аналізу.
            set: "lang" (лише назва мови), "confidence" (лише коефіцієнт довіри), "all" (за замовчуванням).
        Повертає: Відформатований рядок на основі параметра 'set'.
    """
    if not text:
        return "ПОМИЛКА: Текст не наданий."

    try:
        translator = gt.Translator()
        detection = await translator.detect(text)
        
        if not detection:
            return "ПОМИЛКА: Не вдалося визначити мову тексту."

        lang_code = detection.lang
        confidence = detection.confidence

        conf_val = float(confidence) if confidence else None

        if set == "lang":
            try:
                name = CodeLang(lang_code)
                return name if name else lang_code
            except:
                return f"Код мови: {lang_code}"
        elif set == "confidence":
            return f"{conf_val:.4f}" if conf_val is not None else "N/A"
        else: # "all"
            try:
                lang_name = CodeLang(lang_code)
                return f"Мова: {lang_name} (Код: {lang_code}), Коефіцієнт довіри: {conf_val:.4f}"
            except:
                return f"Код мови: {lang_code}, Коефіцієнт довіри: {conf_val:.4f}"

    except Exception as e:
        return f"Помилка під час визначення мови: {str(e)}"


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

async def LanguageList(out: str = "screen", text: str = None) -> str:
    """
        Відображає таблицю всіх підтримуваних мов з додатковим перекладом.
        Параметри:
        out: "screen" (друк) або "file" (зберегти в supported_languages.txt)
        text: Додатковий текст для перекладу.
        Забезпечує вирівнювання всіх рядків з фіксованою шириною стовпців.
    """
    print("\nСписок підтримуваних мов: завантажується...")
    try:
            translator = gt.Translator()
            sorted_codes = sorted(gt.LANGUAGES.keys())
            
            table_header = ["#", "Мова", "ISO-639 код", "Перекладений текст"]
            rows = []
            display_idx = 1

            for lang_code in sorted_codes:
                lang_name = gt.LANGUAGES[lang_code]
                translation_col = ""
                
                if text:
                    try:
                        await asyncio.sleep(0.05)
                        res = await translator.translate(text, dest=lang_code)

                        if res.text.strip().lower() == text.strip().lower() and lang_code != 'en':
                            continue

                        detected = await translator.detect(res.text)
                        if detected and detected.lang:
                            result_lang = detected.lang.lower().split('-')[0]  # підтримка випадків як 'zh-CN'
                            target_lang = lang_code.lower().split('-')[0]
                            if result_lang == 'en' and target_lang != 'en':
                                continue

                        translation_col = res.text
                    except Exception:
                        continue

                # Додаємо лише ті мови, де переклад реально відбувся
                rows.append([str(display_idx), lang_name, lang_code, translation_col])
                display_idx += 1

            if not rows:
                return "ПОМИЛКА: Не вдалося отримати жодного валідного перекладу."

            max_len_idx = max(len(r[0]) for r in rows)
            max_len_name = max(len(r[1]) for r in rows)
            max_len_code = max(len(r[2]) for r in rows)

            header = f"{table_header[0].ljust(max_len_idx)} | {table_header[1].ljust(max_len_name)} | {table_header[2].ljust(max_len_code)} | {table_header[3]}"
            separator = "-" * len(header)
            table_lines = [header, separator]

            for r in rows:
                line = f"{r[0].ljust(max_len_idx)} | {r[1].ljust(max_len_name)} | {r[2].ljust(max_len_code)} | {r[3]}"
                table_lines.append(line)
            
            full_table = "\n".join(table_lines)
            
            if out == "screen":
                print(full_table)
                return "ОК"
            else:
                with open("translation_languages.txt", "w", encoding="utf-8") as f:
                    f.write(full_table)
                print("ОК. Файл 'translation_languages.txt' успішно створено.")
                return "ОК"
    except Exception as e:
        return f"ПОМИЛКА: {str(e)}"