# Funkcje przystosowania (Fitness Functions) - BookMatch

Funkcja przystosowania to reguła architektury sprawdzana przez automatyczny test. Gdy ktoś złamie regułę, test nie przechodzi.

Projekt jest w Pythonie. Warstwa to folder w serwisie, np. `services/recommendations/domain/`. Zapis `services.*.domain` oznacza folder `domain` w każdym serwisie.

Mikroserwisy (z mapy kontekstów):
- `services.recommendations` - Przeglądanie i rekomendacje (Core)
- `services.catalog` - Katalog książek (Supporting). Moduł `catalog/` zostanie przeniesiony do `services/catalog/`.
- `services.reading_list` - Lista lektur (Supporting)
- `services.subscriptions` - Subskrypcje i płatności (Generic)

Narzędzia:
- `import-linter` - sprawdza importy (jak NetArchTest). Reguły są w `pyproject.toml`.
- `pytest` - pozostałe testy w `tests/architecture/test_clean_architecture_guard.py` (jak `CleanArchitectureGuardTests`).

Python nie ma `internal`. Zamiast tego nazwa modułu zaczyna się od `_` (np. `_dto.py`) i importujemy go tylko w tym samym folderze.

## 1. Strażnicy wewnątrz mikroserwisu (FF-01 - FF-04)

| ID | Nazwa strażnika | Zakres (warstwa / przestrzeń nazw) | Reguła weryfikowalna | Jaki błąd zatrzymuje? | Narzędzie weryfikacji |
| --- | --- | --- | --- | --- | --- |
| `FF-01` | Czysta domena | `services.*.domain` | `domain` nie importuje innych warstw (`application`, `infrastructure`, `presentation`) ani `django`, `rest_framework`, `httpx`, `confluent_kafka`. | Ktoś robi z `RecommendationPool` model Django. | `import-linter` |
| `FF-02` | Brak setterów w domenie | `services.*.domain` | Obiekty wartości (`DailySwipeQuota`, `SwipeDecision`, `Money`, `SubscriptionPeriod`, `Isbn`) mają `@dataclass(frozen=True)`. Agregaty (`RecommendationPool`, `Subscription`, `ReadingList`) nie mają setterów. Chroni to m.in. `DailySwipeLimitExceededException`, `NothingToUndoException`, `SubscriptionNotActiveException`. | Ktoś wpisuje `pool.liked_books = [...]` i omija `like_book()`, więc limit dzienny nie działa. | `pytest` |
| `FF-03` | Izolacja warstwy `application` | `services.*.application` | `application` nie importuje `infrastructure`, `presentation` ani `django`. Handlery (`*CommandHandler`, `*QueryHandler`) mają `@final` i leżą w `_handlers.py`. | Widok sam tworzy repozytorium i omija usługę. | `import-linter` + `pytest` |
| `FF-04` | Szczelny ACL Open Library | `services.catalog.infrastructure.acl` | `OpenLibraryEditionDto` (w `_dto.py`), `OpenLibraryHttpAdapter` i `OpenLibraryTranslator` są używane tylko w `infrastructure`. Port `BookSourcePort` zwraca nasz obiekt `ImportedBook`. | Do aplikacji trafia surowy JSON z Open Library. | `import-linter` + `pytest` |

## 2. Strażnik między mikroserwisami (FF-05)

| ID | Nazwa strażnika | Zakres (warstwa / przestrzeń nazw) | Reguła weryfikowalna | Jaki błąd zatrzymuje? | Narzędzie weryfikacji |
| --- | --- | --- | --- | --- | --- |
| `FF-05` | Niezależne mikroserwisy | `services.recommendations`, `services.catalog`, `services.reading_list`, `services.subscriptions` | Serwis nie importuje kodu innego serwisu. Każdy ma własne tabele, bez wspólnych tabel, `ForeignKey` i `JOIN` do tabel innego serwisu. | Przeglądanie importuje `Book` z Katalogu, zamiast pobrać dane przez API. | `import-linter` + `pytest` |

## 3. Funkcje dynamiczne (FF-06 - FF-07)

Te testy sprawdzają działającą aplikację, a nie sam kod.

| ID | Nazwa strażnika | Warunek i próg (SLO) | Kiedy działa i co robi przy błędzie? | Narzędzie |
| --- | --- | --- | --- | --- |
| `FF-06` | Zgodność z kontraktem | Każda odpowiedź API Katalogu (100%) zgadza się z `docs/contracts/openapi-catalog.yaml`. | Przy każdym pushu. Gdy test nie przejdzie, wersja nie jest budowana. | `schemathesis` |
| `FF-07` | Szybkość i brak duplikatów | `GET /api/v1/books/{bookId}`: 95% odpowiedzi szybciej niż 400 ms, mniej niż 0,5% błędów serwera (`5xx`). Dwa takie same `POST /api/v1/books/imports` z tym samym `Idempotency-Key` tworzą 1 książkę. | Przy każdym pushu. Gdy próg jest przekroczony, wersja nie jest wdrażana. | `locust` + `pytest` |

## 4. Rozmieszczenie strażników

```mermaid
flowchart TB
    subgraph REC ["Przeglądanie i rekomendacje"]
        PRES["presentation<br/>FF-03"]
        APP["application<br/>FF-03"]
        DOM["domain<br/>FF-01, FF-02"]
        INFRA["infrastructure"]
        PRES --> APP
        APP --> DOM
        INFRA --> APP
    end

    subgraph CAT ["Katalog książek"]
        API["API Katalogu<br/>FF-06, FF-07"]
        INSIDE["Wnętrze Katalogu"]
        ACL["ACL Open Library<br/>FF-04"]
        API --> INSIDE
        ACL --> INSIDE
    end

    INFRA -->|"dozwolone: przez API (FF-05)"| API
    INFRA -.->|"zabronione: import, JOIN (FF-05)"| INSIDE
```

## 5. Reguły do pliku `AGENTS.md`

1. `FF-01`: W `domain` nie importuj innych warstw ani `django`, `rest_framework`, `httpx`, `confluent_kafka`.
2. `FF-02`: Obiekty wartości mają `@dataclass(frozen=True)`. Agregaty nie mają setterów.
3. `FF-03`: `application` nie importuje `infrastructure`, `presentation` ani `django`. Handlery mają `@final` i leżą w `_handlers.py`.
4. `FF-04`: `OpenLibraryEditionDto`, `OpenLibraryHttpAdapter`, `OpenLibraryTranslator` używaj tylko w `infrastructure`. `BookSourcePort` zwraca `ImportedBook`.
5. `FF-05`: Nie importuj kodu innego serwisu i nie łącz się z jego tabelami.
6. `FF-06`: Przy zmianie API Katalogu najpierw zmień `openapi-catalog.yaml`, potem kod.
7. `FF-07`: Nie dodawaj zmian, które spowalniają `GET /api/v1/books/{bookId}` ponad 400 ms. Każdy `POST` wymaga `Idempotency-Key` i nie tworzy duplikatów.
