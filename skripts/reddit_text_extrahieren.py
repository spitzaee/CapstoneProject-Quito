#!/usr/bin/env python3
"""
Extrahiert den Rohtext aus einer gespeicherten Reddit-HTML-Seite.

Installation:
    pip install beautifulsoup4

Nutzung (Kommandozeile):
    python reddit_text_extrahieren.py seite.html              # Ausgabe im Terminal
    python reddit_text_extrahieren.py seite.html -o text.txt  # Ausgabe in Datei

Nutzung (als Modul, zur Weiterverarbeitung):
    from reddit_text_extrahieren import extrahiere_reddit_text
    daten = extrahiere_reddit_text("seite.html")
    print(daten["titel"])
    print(daten["beitrag"])
    for kommentar in daten["kommentare"]:
        print(kommentar)
"""

import argparse
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup


def _bereinige(text: str) -> str:
    """Entfernt überflüssige Leerzeichen und Leerzeilen."""
    text = text.replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()


BLOCK_TAGS = ["p", "div", "nav", "section", "article", "header", "footer", "main", "aside", "td", "th", "li", "ul", "ol", "blockquote", "pre", "h1", "h2", "h3", "h4", "h5", "h6", "tr"]


def _text_von(element) -> str:
    """Text eines Elements; Zeilenumbrüche nur an Absätzen, nicht an Inline-Tags."""
    if not element:
        return ""
    for br in element.find_all("br"):
        br.replace_with("\n")
    for block in element.find_all(BLOCK_TAGS):
        block.append("\n")
    return _bereinige(element.get_text())


def _lade_soup(pfad: str) -> BeautifulSoup:
    html = Path(pfad).read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(html, "html.parser")
    # Alles entfernen, was kein sichtbarer Inhalt ist
    for tag in soup(["script", "style", "noscript", "svg", "template", "iframe"]):
        tag.decompose()
    return soup


def _extrahiere_neues_reddit(soup: BeautifulSoup) -> dict:
    """Aktuelles Reddit-Layout (Web-Components wie <shreddit-post>)."""
    titel = ""
    beitrag = ""

    post = soup.find("shreddit-post")
    if post:
        titel_el = post.find(attrs={"slot": "title"})
        titel = _text_von(titel_el) or post.get("post-title", "")
        body_el = post.find(attrs={"slot": "text-body"})
        beitrag = _text_von(body_el)

    kommentare = []
    for k in soup.find_all("shreddit-comment"):
        body = k.find(attrs={"slot": "comment"})
        text = _text_von(body)
        if text:
            kommentare.append(
                {
                    "autor": k.get("author", ""),
                    "ebene": int(k.get("depth", 0) or 0),
                    "text": text,
                }
            )

    return {"titel": titel, "beitrag": beitrag, "kommentare": kommentare}


def _extrahiere_altes_reddit(soup: BeautifulSoup) -> dict:
    """Altes Layout (old.reddit.com)."""
    titel_el = soup.select_one("a.title") or soup.find("title")
    titel = _text_von(titel_el)

    beitrag = ""
    post_body = soup.select_one("div.expando div.usertext-body")
    if post_body:
        beitrag = _text_von(post_body)

    kommentare = []
    for k in soup.select("div.comment"):
        body = k.select_one("div.usertext-body")
        text = _text_von(body)
        if text:
            autor_el = k.select_one("a.author")
            kommentare.append(
                {
                    "autor": _text_von(autor_el),
                    "ebene": len(k.find_parents("div", class_="comment")),
                    "text": text,
                }
            )

    return {"titel": titel, "beitrag": beitrag, "kommentare": kommentare}


def extrahiere_reddit_text(pfad: str) -> dict:
    """
    Liest eine Reddit-HTML-Datei und gibt ein Dict zurück:
        {
          "titel": str,
          "beitrag": str,
          "kommentare": [{"autor": str, "ebene": int, "text": str}, ...],
          "volltext": str   # alles zusammen als ein String
        }
    Falls keine Reddit-Struktur erkannt wird, wird der gesamte sichtbare
    Text der Seite als "volltext" geliefert.
    """
    soup = _lade_soup(pfad)

    daten = _extrahiere_neues_reddit(soup)
    if not (daten["titel"] or daten["beitrag"] or daten["kommentare"]):
        daten = _extrahiere_altes_reddit(soup)

    if daten["titel"] or daten["beitrag"] or daten["kommentare"]:
        teile = []
        if daten["titel"]:
            teile.append(daten["titel"])
        if daten["beitrag"]:
            teile.append(daten["beitrag"])
        for k in daten["kommentare"]:
            einzug = "  " * k["ebene"]
            kopf = f"{einzug}[{k['autor']}]" if k["autor"] else f"{einzug}[Kommentar]"
            text = k["text"].replace("\n", "\n" + einzug)
            teile.append(f"{kopf}\n{einzug}{text}")
        daten["volltext"] = "\n\n".join(teile)
    else:
        # Fallback: gesamter sichtbarer Text
        daten["volltext"] = _text_von(soup.body or soup)

    return daten


def main():
    parser = argparse.ArgumentParser(
        description="Rohtext aus einer Reddit-HTML-Datei extrahieren."
    )
    parser.add_argument("eingabe", help="Pfad zur HTML-Datei")
    parser.add_argument("-o", "--ausgabe", help="Textdatei zum Speichern (optional)")
    args = parser.parse_args()

    daten = extrahiere_reddit_text(args.eingabe)

    if args.ausgabe:
        Path(args.ausgabe).write_text(daten["volltext"], encoding="utf-8")
        print(
            f"Gespeichert: {args.ausgabe} "
            f"({len(daten['kommentare'])} Kommentare, "
            f"{len(daten['volltext'])} Zeichen)"
        )
    else:
        sys.stdout.write(daten["volltext"] + "\n")


if __name__ == "__main__":
    main()
