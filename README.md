# BookSwipe

„Tinder dla książek” – projekt na kurs ASP.NET Core (realizowany w Pythonie + Django) i zalążek pracy licencjackiej.

## Uruchomienie (Windows, PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

- API: <http://127.0.0.1:8000/api/>
- Swagger UI: <http://127.0.0.1:8000/api/docs/>
- Ręczne żądania: [requests.http](requests.http)

## Testy

```powershell
pytest            # wszystkie testy
pytest tests/application -v   # Lab 2 – walidacja karty
pytest tests/catalog -v       # Lab 1 – modele i API
```
