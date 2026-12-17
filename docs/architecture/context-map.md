# Mapa kontekstów - BookMatch

## 1. Klasyfikacja poddomen

| Kontekst | Klasyfikacja | Główne agregaty | Uzasadnienie biznesowe | Mikroarchitektura |
| --- | --- | --- | --- | --- |
| Przeglądanie i rekomendacje (`Recommendations`) | Core | Pula propozycji (`RecommendationPool`), Profil czytelnika (`ReaderProfile`) | Główna funkcja BookMatch. Czytelnik wraca do aplikacji tylko wtedy, gdy propozycje są trafne. Reguły (dzienny limit, ilość cofań decyzji, powrót odrzuconej książki po 6 miesiącach) będą się często zmieniać. | Rich Domain Model + Clean Architecture. Dużo reguł i stanów, testowane jednostkowo bez bazy. |
| Katalog książek (`Catalog`) | Supporting | Książka (`Book`) | Dane o książkach bierzemy z Open Library, tak samo jak inne serwisy książkowe. | Transaction Script. Głównie zapis importu i dużo odczytów (brak duplikatów). |
| Lista lektur (`ReadingList`) | Supporting | Lista lektur (`ReadingList`) | Podobną listę „do przeczytania” ma każda aplikacja o książkach. Musi działać, ale nie wyróżnia. | Transaction Script. Kilka prostych stanów (do przeczytania, czytam, przeczytana, porzucona). |
| Subskrypcje i płatności (`Subscriptions`) | Generic | Subskrypcja (`Subscription`), Płatność (`Payment`) | Płatne subskrypcje i płatności kartą działają tak samo w każdej aplikacji. Obsługę płatności zostawiamy zewnętrznej bramce. | Integracja: adapter do bramki płatności za portem, mały agregat `Subscription` z maszyną stanów z Lab 2. |

## 2. Bounded Context Canvas - Przeglądanie i rekomendacje

| Pole | Opis |
| --- | --- |
| Nazwa i cel | Przeglądanie i rekomendacje (`Recommendations`) - pokazuje czytelnikowi kolejne książki dopasowane do jego gustu i zapisuje jego decyzje (polubienie lub odrzucenie). |
| Klasyfikacja strategiczna | Core. Przewaga aplikacji BookMatch - budujemy to sami. |
| Słownik (Ubiquitous Language) | **Czytelnik** (`Reader`) - osoba z kontem, która przegląda książki. **Pula propozycji** (`RecommendationPool`) - książki przygotowane do pokazania czytelnikowi. **Profil gustu** (`TasteProfile`) - ulubione gatunki i dotychczasowe decyzje czytelnika. **Polubienie / Odrzucenie** (`Like` / `Reject`) - decyzja czytelnika o jednej książce. **Dzienny limit** (`DailySwipeQuota`) - ile decyzji dziennie może podjąć czytelnik bez Premium. **Cofnięcie decyzji** (`Undo`) - wycofanie ostatniego polubienia lub odrzucenia. **Gatunek** (`Genre`) - kategoria książki, np. kryminał. |
| Reguły biznesowe | Niezmienniki `RecommendationPool` (tabela w `stateDiagram-subscription.md`): czytelnik bez Premium nie podejmie więcej decyzji, niż pozwala dzienny limit `DailySwipeQuota` (`DailySwipeLimitExceededException`). Można cofnąć tylko ostatnią decyzję (`NothingToUndoException`). Odrzucona książka nie wraca do puli przez 6 miesięcy (`BookRecentlyRejectedException`). |
| Komendy i zapytania przychodzące | Komendy: `ChooseFavouriteGenres`, `PrepareRecommendations`, `LikeBook`, `RejectBook`, `UndoLastDecision`. Zapytanie: `GetNextBook` (karta książki). |
| Zdarzenia wychodzące | `BookLiked` (słucha go Lista lektur - zawsze gdy polubiono książkę, dodaje ją do listy „Chcę przeczytać”), `BookRejected`, `DailySwipeLimitReached`. |
| Zależności | Katalog książek - dane książek (Customer-Supplier). Subskrypcje - status Premium czytelnika. Brak bezpośrednich systemów zewnętrznych. |

## 3. Mapa kontekstów

```mermaid
flowchart LR
    OL["Open Library<br/>(system zewnętrzny)"]
    PAY["Bramka płatności<br/>(system zewnętrzny)"]
    CAT["Katalog książek<br/>Supporting"]
    REC["Przeglądanie i rekomendacje<br/>Core"]
    RL["Lista lektur<br/>Supporting"]
    SUB["Subskrypcje i płatności<br/>Generic"]

    OL -->|"[U] -> [D]<br/>Anti-Corruption Layer"| CAT
    CAT -->|"[U] -> [D]<br/>Customer-Supplier"| REC
    CAT -->|"[U] -> [D]<br/>Customer-Supplier"| RL
    REC -->|"[U] -> [D]<br/>Open Host Service + Published Language<br/>zdarzenie BookLiked"| RL
    SUB -->|"[U] -> [D]<br/>Conformist<br/>status Premium"| REC
    PAY -->|"[U] -> [D]<br/>Conformist + cienki adapter"| SUB
    RL -.-|"Separate Ways"| SUB

    style REC fill:#fff0b3,stroke:#cc9900,color:#000
    style OL fill:#ffb3d9,stroke:#990066,color:#000
    style PAY fill:#ffb3d9,stroke:#990066,color:#000
```

Użyte wzorce (5): Anti-Corruption Layer, Customer-Supplier, Open Host Service + Published Language, Conformist, Separate Ways.

| Relacja | Kto dyktuje model | Dlaczego taki wzorzec | Główne ryzyko |
| --- | --- | --- | --- |
| Open Library -> Katalog | Open Library | Model Open Library jest dla nas niewygodny: ISBN jako lista napisów, data wydania jako dowolny tekst. Nie chcemy, żeby to weszło do naszego modelu, więc tłumaczymy (ACL). | Trzeba utrzymywać translator i poprawiać go, gdy Open Library zmieni format odpowiedzi. |
| Katalog -> Przeglądanie | Katalog, ale uwzględnia potrzeby Przeglądania | Przeglądanie potrzebuje gatunków i okładki książki. To jedna aplikacja, więc Przeglądanie może poprosić Katalog o potrzebne pola. | Jeśli Przeglądanie potrzebuje nowych danych, Katalog będzie problemem. |
| Katalog -> Lista lektur | Katalog, ale uwzględnia potrzeby Listy lektur | Lista lektur pokazuje tytuł i autora książki, bierze je z Katalogu. | Zmiana w Katalogu może popsuć widok listy. |
| Przeglądanie -> Lista lektur | Przeglądanie | Przeglądanie publikuje zdarzenie `BookLiked` w stałym formacie (`readerId`, `bookId`, `occurredOn`). Lista lektur dodaje na jego podstawie książkę do listy „Chcę przeczytać” (polityka „Zawsze gdy polubiono książkę → dodaj książkę do listy "Chcę przeczytać”). Później tego samego zdarzenia mogą słuchać inne konteksty. | Jeśli Przeglądanie zmieni nazwę pola w `BookLiked`, Lista lektur przestanie działać. Przy takiej zmianie trzeba przez jakiś czas wysyłać starą i nową wersję zdarzenia. |
| Subskrypcje -> Przeglądanie | Subskrypcje w 100% | Przeglądanie potrzebuje tylko informacji, czy czytelnik ma Premium. Przyjmuje status subskrypcji tak, jak go podają Subskrypcje (`Active` i `RenewalCancelled` = Premium), bez własnego tłumaczenia. | Zmiana stanów subskrypcji (np. nowy stan) wymusza zmianę w Przeglądaniu. |
| Bramka płatności -> Subskrypcje | Bramka płatności | Płatności to problem rozwiązany przez bramkę, jej model (status płatności, kwota w groszach) jest czytelny. Wystarczy mały adapter za portem, bez pełnego ACL. | Uzależnienie od jednego dostawcy. Zmiana bramki wymaga nowego adaptera. |
| Lista lektur - Subskrypcje | Nikt (brak integracji) | Lista lektur działa tak samo dla czytelnika z Premium i bez. Nie ma powodu, żeby się komunikowały. | Jeśli kiedyś lista będzie płatna, trzeba będzie dodać integrację. |

## 4. Anti-Corruption Layer - Open Library -> Katalog

Wybrałam tę relację, bo obcy model najbardziej różni się od naszego. Redaktor katalogu wyszukuje książkę w Open Library i importuje ją do katalogu.

```mermaid
flowchart LR
    SVC["CatalogService<br/>(Application)"]
    PORT["BookSourcePort<br/>(port domenowy)"]
    TR["OpenLibraryTranslator<br/>(translator)"]
    AD["OpenLibraryHttpAdapter<br/>(adapter HTTP)"]
    OL["Open Library API"]
    ERR["BookNotFoundInSourceException"]

    SVC -->|"find_by_isbn(Isbn)"| PORT
    PORT --> TR
    TR -->|"Isbn -> tekst ISBN-13"| AD
    AD -->|"GET /isbn/{isbn}.json"| OL
    OL -->|"200: JSON z isbn_13, title, subjects"| AD
    AD -->|"surowy JSON z Open Library"| TR
    TR -->|"ImportedBook"| SVC
    OL -.->|"404"| AD
    AD -.->|"404"| TR
    TR -.->|"tłumaczy 404 na"| ERR
    ERR -.->|"rzucony wyjątek"| SVC

    style PORT fill:#ccf2cc,stroke:#1f601f,color:#000
    style OL fill:#ffb3d9,stroke:#990066,color:#000
    style ERR fill:#ffcccc,stroke:#990000,color:#000
```

Port (w języku domeny):

```python
from typing import Protocol


class BookSourcePort(Protocol):
    def find_by_isbn(self, isbn: Isbn) -> ImportedBook: ...
    def search_by_title(self, title: str) -> list[ImportedBook]: ...
```

Projekt jest w Pythonie, więc zamiast interfejsu C# jest `Protocol` (odpowiednik interfejsu).

`ImportedBook` to nasz obiekt z polami `isbn`, `title`, `authors`, `genres`, `publication_year`. Pól Open Library nie widać poza adapterem i translatorem.

Mapowanie:

| Element Open Library | Nasz model | Uwagi |
| --- | --- | --- |
| `isbn_13` (lista napisów) | `Isbn` (obiekt wartości z Lab 2) | Bierzemy pierwszy poprawny numer. `Isbn` sam sprawdza format. |
| `isbn_10` (lista napisów, gdy brak `isbn_13`) | `Isbn` przez `to_isbn13()` (operacja z Lab 2) | W katalogu trzymamy tylko ISBN-13. |
| `publish_date` (dowolny tekst, np. „March 2005”) | `publication_year` (liczba) | Wyciągamy sam rok. Jeśli się nie da, pole zostaje puste. |
| `subjects` (setki tematów po angielsku) | `genres` (nasze gatunki) | Tłumaczymy tylko znane tematy, np. „Detective and mystery stories” -> kryminał. Resztę pomijamy. |
| kod HTTP `404` | `BookNotFoundInSourceException` | Nie ma takiej książki w Open Library. |
| kod HTTP `503` lub przekroczony czas | `BookSourceUnavailableException` | Open Library chwilowo nie działa, można spróbować później. |
