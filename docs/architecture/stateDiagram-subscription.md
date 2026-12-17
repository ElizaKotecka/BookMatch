# Cykl życia subskrypcji Premium - BookMatch

Agregat: `Subscription` (Subskrypcje i płatności z tablicy Event Storming).

## Diagram stanów

- `PendingPayment` - czytelnik wybrał Premium i czeka na płatność
- `Active` - Premium działa i samo się odnowi
- `RenewalCancelled` - Premium działa do końca okresu, ale się nie odnowi
- `Expired` - Premium wygasło

```mermaid
stateDiagram-v2
    [*] --> PendingPayment : ChoosePremium()
    PendingPayment --> PendingPayment : Pay() [płatność odrzucona]
    PendingPayment --> Active : Activate() [płatność zaakceptowana]
    Active --> Active : Renew() [koniec okresu, płatność zaakceptowana]
    Active --> RenewalCancelled : CancelRenewal()
    Active --> Expired : Expire() [płatność za odnowienie odrzucona]
    RenewalCancelled --> Expired : Expire() [koniec okresu]
    Expired --> [*]

    note right of PendingPayment
        Zakazane: Renew(), CancelRenewal()
        -> SubscriptionNotActiveException
    end note

    note right of RenewalCancelled
        Zakazane: Renew()
        (czytelnik zrezygnował z odnawiania)
        -> RenewalCancelledException
    end note
```

## Niezmienniki

| Agregat | Reguła | Wyjątek |
| --- | --- | --- |
| `Subscription` | Czytelnik może mieć tylko jedną działającą subskrypcję | `SubscriptionAlreadyExistsException` |
| `Subscription` | Subskrypcję można odnowić lub anulować dopiero po aktywacji (nie w trakcie oczekiwania na płatność) | `SubscriptionNotActiveException` |
| `Subscription` | Nie można odnowić subskrypcji z anulowanym odnawianiem  | `RenewalCancelledException` |
| `Subscription` | Nie można aktywować ani odnowić wygasłej subskrypcji  | `SubscriptionExpiredException` |
| `ReadingList` | Można ocenić tylko zakończoną książkę | `BookNotFinishedException` |
| `RecommendationPool` | Czytelnik bez Premium nie może polubić ani odrzucić więcej książek w ciągu dnia, niż pozwala dzienny limit | `DailySwipeLimitExceededException` |
| `RecommendationPool` | Cofnąć można tylko ostatnią decyzję, a gdy nie ma żadnej decyzji, nie ma czego cofać | `NothingToUndoException` |
| `RecommendationPool` | Odrzucona książka nie wraca do puli przez 6 miesięcy od odrzucenia | `BookRecentlyRejectedException` |

## Scenariusze Given-When-Then

**1. Aktywacja (pozytywny)**
- Given: subskrypcja w stanie `PendingPayment`, cena Premium 19,99 zł
- When: `Activate()` z zaakceptowaną płatnością na 19,99 zł
- Then: stan `Active`, okres od 10.01.2027 do 10.02.2027

**2. Odnowienie (pozytywny)**
- Given: subskrypcja `Active`, okres kończy się 10.02.2027, odnawianie nie jest anulowane
- When: 10.02.2027 `Renew()` z zaakceptowaną płatnością
- Then: nadal stan `Active`, nowy okres do 10.03.2027

**3. Odnowienie po anulowaniu (negatywny)**
- Given: subskrypcja w stanie `RenewalCancelled`
- When: `Renew()`
- Then: `RenewalCancelledException`, stan się nie zmienia

**4. Zła kwota płatności (negatywny)**
- Given: subskrypcja `PendingPayment`, cena 19,99 zł
- When: `Activate()` z płatnością na 9,99 zł
- Then: `PaymentAmountMismatchException`, nadal stan `PendingPayment`

## Wzorzec projektowy: Strategy

Dzienny limit przeglądania propozycji dotyczy tylko czytelników bez Premium. Zamiast `if` w `RecommendationPool` (Pula propozycji) używamy strategii limitu: inna klasa dla czytelnika bez Premium, inna dla czytelnika z Premium.

```mermaid
classDiagram
    class RecommendationPool {
        +like_book(book_id, limit_policy)
        +reject_book(book_id, limit_policy)
    }
    class SwipeLimitPolicy {
        <<interface>>
        +daily_limit()
    }
    class FreeReaderLimit {
        +daily_limit()
    }
    class PremiumNoLimit {
        +daily_limit()
    }
    RecommendationPool ..> SwipeLimitPolicy
    FreeReaderLimit ..|> SwipeLimitPolicy
    PremiumNoLimit ..|> SwipeLimitPolicy
```