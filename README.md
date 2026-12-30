# Przed meczem

Szybki przegląd meczu piłkarskiego: forma, gole, szanse na wynik i porównanie kursu ze średnią rynkową.
Ligi: Anglia, Hiszpania, Włochy, Niemcy, do tego Liga Mistrzów i reprezentacje.

- `index.html` – aplikacja, czyta `dane.json`
- `silnik/pobierz.py` – pobiera wyniki i kursy, `silnik/eksport.py` – liczy i zapisuje `dane.json`
- `status.txt` – kiedy i skąd odświeżono dane
- `silnik/analizy/` – testy modelu na historycznych meczach
- `.github/workflows/odswiez.yml` – odświeżanie dwa razy dziennie i publikacja strony

Wymaga sekretu `FOOTBALL_DATA_KEY` (Settings → Secrets and variables → Actions) oraz GitHub Pages ze źródłem „GitHub Actions”.
Bez klucza działa wszystko poza bieżącą Ligą Mistrzów i dokładnymi godzinami meczów.

W teście na 4966 meczach ligowych (2023–2026) kursy bukmacherów były dokładniejsze od modelu, dlatego tam, gdzie są kursy, szanse pochodzą z nich.
