# AI Founder Toolkit

Statyczna, responsywna strona z materiałami dla uczestników inQUBE Idea Stage. Działa na GitHub Pages bez serwera i bez bazy danych.

## Edycja treści

- `content.md` jest głównym plikiem materiałów: zawiera 21 rozdziałów, komplet promptów, katalog narzędzi i API, książki, podcasty oraz kartę pracy.
- `content.json` przechowuje katalog kart i wersję HTML rozdziałów wyświetlaną na stronie. Po edycji `content.md` odśwież go skryptem `python3 build_content.py`.
- Edytuj `content.md` jak zwykły dokument Markdown. Potem uruchom `python3 build_content.py`, aby odświeżyć wyświetlaną wersję treści.
- W `content.json` możesz edytować karty narzędzi, API, książek, podcastów i checklistę; zachowaj poprawną składnię JSON.
- `index.html` zawiera strukturę strony, `styles.css` jej wygląd, a `app.js` wyszukiwarkę, filtry, kopiowanie promptów i checklistę.
- Po zapisaniu zmian GitHub Pages opublikuje je automatycznie po krótkiej chwili.

## Publikacja

Repozytorium jest przeznaczone do publicznego GitHub Pages. W ustawieniach repozytorium wybierz **Settings → Pages → Deploy from a branch → main → /(root) → Save**. Publiczny adres będzie miał postać `https://navir8.github.io/ai-founder-toolkit/`.

Przed dodaniem nowych materiałów sprawdź, czy nie zawierają sekretów, kluczy API, prywatnych danych ani treści, których nie można udostępnić publicznie. Nie umieszczaj kluczy API w plikach strony.

## Lokalny podgląd

Możesz otworzyć `index.html` bezpośrednio w przeglądarce. Jeżeli przeglądarka blokuje pobieranie `content.json` z pliku lokalnego, uruchom prosty serwer statyczny w katalogu repozytorium, np. `python3 -m http.server 8000`, a następnie otwórz `http://localhost:8000`.
