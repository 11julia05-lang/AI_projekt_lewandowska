from flask import Flask, render_template, request 
import urllib.request # Do wysyłania zapytań HTTP do API    
import urllib.parse  
import json 

app = Flask(__name__) 

KLUCZ_API = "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"

def zapytaj_ai(nastroj):
    url = "https://openrouter.ai/api/v1/chat/completions"

    wiadomosc = f"""Mój nastrój: {nastroj}. 
Zaproponuj mi jedną piosenkę idealną do tego nastroju.
Odpowiedz TYLKO w tym formacie, nic więcej:
TYTUŁ: [tytuł piosenki]
WYKONAWCA: [nazwa wykonawcy]
DLACZEGO: [jedno zdanie dlaczego pasuje]"""

    dane = {
        "model": "openai/gpt-oss-120b:free",
        "messages": [
            {"role": "user", "content": wiadomosc}
        ]
    }

    dane_json = json.dumps(dane).encode("utf-8")
    req = urllib.request.Request(url, data=dane_json) 
    req.add_header("Content-Type", "application/json") 
    req.add_header("Authorization", f"Bearer {KLUCZ_API}") 

    with urllib.request.urlopen(req) as odpowiedz: 
        wynik = json.loads(odpowiedz.read().decode("utf-8")) 
        return wynik["choices"][0]["message"]["content"] # Zwracamy tylko treść odpowiedzi od AI            

@app.route("/", methods=["GET", "POST"])
def strona_glowna():
    opis = None
    nastroj = None
    zapytanie_youtube = ""

    if request.method == "POST": 
        nastroj = request.form["nastroj"] 
        odpowiedz = zapytaj_ai(nastroj) 

        # Wyciągamy tytuł i wykonawcę do linku YouTube
        tytul = ""
        wykonawca = "" # Inicjalizujemy zmienne, aby uniknąć błędów jeśli format odpowiedzi będzie niepoprawny
        for linia in odpowiedz.split("\n"): 
            if linia.startswith("TYTUŁ:"): 
                tytul = linia.replace("TYTUŁ:", "").strip() 
            elif linia.startswith("WYKONAWCA:"):
                wykonawca = linia.replace("WYKONAWCA:", "").strip()

        zapytanie_youtube = urllib.parse.quote(f"{tytul} {wykonawca}")
        opis = odpowiedz

    return render_template("index.html", opis=opis, nastroj=nastroj, zapytanie_youtube=zapytanie_youtube)

if __name__ == "__main__":
    app.run(debug=True)