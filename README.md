# PhishGuard AI – Intelligent Phishing Website Detection

A Flask + SQLite + scikit-learn educational project.

## Important model limitation
The included `train_model.py` creates a **demonstration model from generated examples** so the application can run without downloading a dataset first. Its labels are synthetic/heuristic. The resulting metrics are not real-world performance and must not be presented as such in an MCA report. For a proper research evaluation, train and test on a documented, labelled real-world dataset with a leakage-resistant split.

The displayed risk score is a heuristic blend of model probability and URL indicators. It is not a calibrated probability or a guarantee that a URL is safe.

## Windows setup
1. Install Python 3.12 (recommended for package compatibility).
2. Extract this ZIP.
3. Open the extracted `PhishGuard_AI` folder in VS Code.
4. Open Terminal > New Terminal (PowerShell).

```powershell
py -3.12 -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python ml_model/train_model.py
python app.py
```

Open `http://127.0.0.1:5000`.

If `py -3.12` is unavailable, use `py -m venv venv` with your installed Python version.

## Demo administrator
- Email: `admin@phishguard.local`
- Password: `Admin@12345`

Change the demo admin password and Flask secret key before sharing the project or deploying it. The demo account is created automatically only if no admin account exists. For a classroom prototype, create a normal user account for student scans.

## Features
- Registration, login and logout
- URL normalization and structural feature extraction
- Random Forest prediction
- Explainable URL warning indicators
- Risk score
- Scan history
- Admin dashboard and chart

## QR code module
The QR upload screen is intentionally not enabled in this starter build. Add a QR decoder with strict file validation and size limits before enabling it. Never open or fetch decoded URLs automatically.

## Security limitations
- This application does not visit submitted URLs.
- HTTPS does not prove a site is legitimate.
- A low score does not prove safety.
- Do not use this prototype as a production security product.
- Use CSRF protection, rate limiting, secure cookie settings, a strong secret key, password reset controls and robust authorization before deployment.
