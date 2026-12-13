# SMS, Email, and URL Threat Detector

A Flask project that combines:

- SMS spam classification with a scikit-learn TF-IDF model.
- Email spam/phishing classification with a separate TF-IDF model.
- Google Web Risk checks for URLs found in messages.
- SQLite history for completed checks.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and add your Google Web Risk API key.
4. Train both models:

   ```powershell
   python -m ml_models.sms.train
   python -m ml_models.email.train
   ```

5. Start the application:

   ```powershell
   python app.py
   ```

Open `http://127.0.0.1:5000`.

## Google Web Risk

Enable the Google Web Risk API in your Google Cloud project, create an API key,
and set `WEB_RISK_API_KEY` in `.env`. The application reports a configuration
error instead of claiming a URL is safe when the API key is missing.

The Web Risk check is used only for URLs. A URL that has no threat result is
reported as safe by the API, while a request failure is reported as an error.

## Project structure

- `app.py`: Flask routes and application setup.
- `detection/`: SMS, email, and URL detection orchestration.
- `ml_models/`: model training and prediction code.
- `services/`: Google Web Risk and email parsing services.
- `utils/`: text cleaning and URL extraction.
- `database/`: SQLite schema and data access.
- `templates/` and `static/`: browser UI.
- `tests/`: focused unit tests.

## Tests

```powershell
python -m pytest -q
```

## API examples

```powershell
curl -X POST http://127.0.0.1:5000/api/detect/sms `
  -H "Content-Type: application/json" `
  -d "{\"text\":\"Congratulations, you won a prize\"}"
```

Email and URL endpoints are available at `/api/detect/email` and
`/api/detect/url`.