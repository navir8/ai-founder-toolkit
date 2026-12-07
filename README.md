# AI Founder Toolkit

Publiczna, statyczna strona edukacyjna dla uczestników inQUBE Idea Stage. Działa na GitHub Pages bez serwera i bazy danych.

## Jak aktualizować materiały

- **content.md** to główny dokument: 21 rozdziałów, przykłady, prompty, źródła, książki i podcasty. Portret użyty przy podpisie i kontakcie znajduje się w `assets/kamil-nawirski.jpg`. Ilustracje rozdziałów wstawiaj składnią Markdown `![opis](assets/nazwa.svg)`; pliki SVG trzymaj w `assets/`.
- **content.json** zawiera dane katalogów oraz wyrenderowaną wersję rozdziałów. Gdy edytujesz prompty lub rozdziały w content.md, uruchom python3 build_content.py, aby odświeżyć treści na stronie. Rozdziały otwierają się po kliknięciu; przycisk nad listą rozwija lub zwija wszystkie naraz.
- W content.json edytuj osobne listy tools, prompts, sources, books, podcasts, checklist i experiment. Każda lista zawiera dane jednej części biblioteki.
- Narzędzie dodajesz jako obiekt w tools z nazwą, kategorią, opisem, przykładem użycia, adresem i identyfikatorem logo. Linki do cen i limitów umieszczaj wyłącznie w rozdziale 16 w content.md.
- Źródło dodaj w sources; pola region i type zasilają filtry obszaru i rodzaju danych.
- Książki i podcasty dodajesz odpowiednio do books i podcasts. Podcasty z `featured: false` pojawiają się w sekcji dodatkowych podcastów anglojęzycznych. Okładki podcastów podawaj w polu `artwork`; gdy grafiki nie ma, strona pokaże kartę typograficzną. Grafiki książek są typograficznymi kartami zastępczymi, dopóki nie ma jasnej zgody na wykorzystanie okładki.
- index.html określa strukturę, styles.css wygląd i responsywność, a app.js wyszukiwarkę, filtry, kopiowanie, checklistę i aktywny rozdział.
- Strona używa zewnętrznych fontów Google Fonts i ikon Simple Icons. Gdy Simple Icons nie ma znaku marki, strona pobiera ikonę z oficjalnej domeny narzędzia; inicjały pokazuje dopiero wtedy, gdy żadna z ikon się nie załaduje. Obrazy w polu `artwork` są serwowane z katalogu Apple Podcasts.

## Lokalny podgląd i kontrola

Otwórz index.html lub uruchom w katalogu repozytorium polecenie python3 -m http.server 8000, a następnie odwiedź http://localhost:8000. Przed publikacją możesz sprawdzić składnię danych poleceniem python3 -m json.tool content.json i JavaScript node --check app.js.

## Publikacja

Repozytorium publikuje stronę przez Settings → Pages → Deploy from a branch → main → /(root). Publiczny adres pozostaje https://navir8.github.io/ai-founder-toolkit/; zmiany publikują się automatycznie po zapisie na gałęzi main.

Przed publikacją sprawdź, czy treści nie zawierają sekretów, kluczy API ani prywatnych danych. Katalog narzędzi odsyła do oficjalnych stron; ceny i limity sprawdzaj w rozdziale 16 oraz bezpośrednio u dostawcy.
