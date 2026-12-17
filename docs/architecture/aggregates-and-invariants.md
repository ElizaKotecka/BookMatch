# Obiekty wartości, identyfikatory i niezmienniki - BookMatch

Na podstawie tablicy Event Storming z Lab 1.

## Obiekty wartości

Wszystkie obiekty wartości są niemutowalne (w Pythonie `@dataclass(frozen=True)`) i sprawdzają dane przy tworzeniu.

| Nazwa | Atrybuty | Co jest odrzucane | Operacja |
| --- | --- | --- | --- |
| `Money` | `amount: Decimal`, `currency: str` | kwota ujemna, więcej niż 2 miejsca po przecinku, nieznana waluta | `add(other)` zwraca nową kwotę (tylko ta sama waluta) |
| `SubscriptionPeriod` | `starts_at: datetime`, `ends_at: datetime` | koniec przed początkiem lub równy początkowi | `next()` zwraca kolejny okres, który zaczyna się w chwili końca obecnego |
| `DailySwipeQuota` | `day: date`, `used: int`, `limit: int` | `used` ujemne, `limit` <= 0, `used` większe niż `limit` | `register_decision()` zwraca nowy licznik z `used` większym o 1 |
| `Isbn` | `value: str` | długość inna niż 10 lub 13 cyfr, zła cyfra kontrolna | `to_isbn13()` zwraca ISBN w wersji 13-cyfrowej |

Dla czytelnika Premium dzienny limit (`DailySwipeQuota`) nie jest sprawdzany.

Skąd się wzięły:
- `Money`- cena Premium i kwota płatności (*Oferta Premium*, *Opłać subskrypcję Premium*).
- `SubscriptionPeriod`- *Upłynął okres subskrypcji*, *Odnowiono subskrypcję Premium*.
- `DailySwipeQuota`- *Wyczerpano dzienny limit przeglądania propozycji*.
- `Isbn`- import książek z Open Library. W obecnym kodzie (`catalog/entities.py`) `Book.isbn` to zwykły `str`.

## Silnie typowane identyfikatory

- `BookId`- książka
- `ReaderId`- czytelnik
- `SubscriptionId`- subskrypcja
- `PaymentId`- płatność
- `ReadingListId`- lista lektur


Każdy identyfikator to osobna mała klasa z jednym polem UUID (`@dataclass(frozen=True) class BookId: value: UUID`). Dzięki temu nie da się pomylić np. identyfikatora książki z identyfikatorem czytelnika.

## Niezmienniki - Pula propozycji

Agregat `RecommendationPool` (Przeglądanie i rekomendacje z tablicy Event Storming).

| Agregat | Reguła | Wyjątek |
| --- | --- | --- |
| `RecommendationPool` | Czytelnik bez Premium nie może polubić ani odrzucić więcej książek w ciągu dnia, niż pozwala dzienny limit | `DailySwipeLimitExceededException` |
| `RecommendationPool` | Cofnąć można tylko ostatnią decyzję, a gdy nie ma żadnej decyzji, nie ma czego cofać | `NothingToUndoException` |
| `RecommendationPool` | Odrzucona książka nie wraca do puli przez 6 miesięcy od odrzucenia | `BookRecentlyRejectedException` |
