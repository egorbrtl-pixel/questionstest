# build_db.py
# Собирает questions.json из всех HTML-файлов в папке moodle_pages

import os
import json
import re
from bs4 import BeautifulSoup

PAGES_DIR = "moodle_pages"
OUT_FILE = "questions.json"


def clean(text):
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def detect_type(qdiv):
    classes = qdiv.get("class", [])
    for t in ("shortanswer", "multichoice", "match", "truefalse"):
        if t in classes:
            return t
    return "unknown"


def parse_question(qdiv, source, number):
    qtype = detect_type(qdiv)
    is_correct = "correct" in qdiv.get("class", []) and "incorrect" not in qdiv.get("class", [])

    qtext_el = qdiv.select_one(".qtext")
    question = clean(qtext_el.get_text(" ")) if qtext_el else ""

    answer = ""
    options = []

    if qtype == "shortanswer":
        inp = qdiv.select_one("input[type=text]")
        if inp:
            answer = inp.get("value", "").strip()

    elif qtype == "truefalse":
        for r in qdiv.select("div.answer .r0, div.answer .r1"):
            lbl = r.select_one("label")
            if not lbl:
                continue
            opt = clean(lbl.get_text())
            options.append(opt)
            if "correct" in r.get("class", []):
                answer = opt

    elif qtype == "multichoice":
        correct_opts = []
        for r in qdiv.select("div.answer > div"):
            lbl = r.select_one("label")
            if not lbl:
                continue
            opt = clean(lbl.get_text())
            options.append(opt)
            if "correct" in r.get("class", []):
                correct_opts.append(opt)
        answer = "; ".join(correct_opts)

    elif qtype == "match":
        pairs = []
        for tr in qdiv.select("table.answer tr"):
            left = tr.select_one("td.text")
            sel = tr.select_one("select")
            if not left or not sel:
                continue
            left_text = clean(left.get_text())
            chosen = sel.select_one("option[selected]")
            right_text = clean(chosen.get_text()) if chosen else ""
            pairs.append(f"{left_text} → {right_text}")
        answer = "; ".join(pairs)

    note = ""
    if not is_correct and qtype == "shortanswer":
        note = "Ответ на тесте был неверным — перепроверь."

    return {
        "question": question,
        "answer": answer,
        "correct": is_correct,
        "type": qtype,
        "options": options if options else None,
        "source": source,
        "number": number,
        "note": note,
    }


def parse_file(path):
    with open(path, "r", encoding="utf-8") as f:
        html = f.read()

    soup = BeautifulSoup(html, "html.parser")
    title = clean(soup.title.get_text()) if soup.title else ""
    source = title.replace(": просмотр попытки", "").strip()

    questions = []
    for qdiv in soup.select("div.que"):
        qid = qdiv.get("id", "")
        qno = qdiv.select_one(".qno")
        number = qno.get_text(strip=True) if qno else qid.replace("q", "")
        questions.append(parse_question(qdiv, source, number))

    return questions


def main():
    if not os.path.isdir(PAGES_DIR):
        print(f"❌ Папка {PAGES_DIR} не найдена.")
        return

    files = sorted(f for f in os.listdir(PAGES_DIR) if f.lower().endswith(".html"))
    print(f"Найдено HTML-файлов: {len(files)}")

    all_q = []
    for fn in files:
        path = os.path.join(PAGES_DIR, fn)
        try:
            qs = parse_file(path)
            print(f"  {fn}: {len(qs)} вопросов")
            all_q.extend(qs)
        except Exception as e:
            print(f"  ⚠️ Ошибка в {fn}: {e}")

    for i, q in enumerate(all_q, 1):
        q["id"] = i

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(all_q, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Сохранено {len(all_q)} вопросов в {OUT_FILE}")


if __name__ == "__main__":
    main()