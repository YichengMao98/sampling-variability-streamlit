# Sampling Variability and 95% Confidence Intervals

A lightweight Streamlit app for an introductory statistics lesson on sampling variability and confidence intervals.

## Files

- `app.py`: Streamlit application entrypoint
- `requirements.txt`: Python dependencies for local use and Streamlit Community Cloud deployment
- `.streamlit/config.toml`: Optional Streamlit theme and server configuration
- `.gitignore`: Ignore common local files

## Local run

```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud

1. Create a new GitHub repository.
2. Upload all files in this folder to the repository root.
3. Go to Streamlit Community Cloud and connect your GitHub account.
4. Click **Create app**.
5. Select your repository.
6. Set the main file path to `app.py`.
7. Optionally choose a custom app URL.
8. In **Advanced settings**, select Python 3.12 unless you have a reason to change it.
9. Click **Deploy**.

## Notes

- If you change `requirements.txt`, commit and push the change to GitHub. Community Cloud will reinstall dependencies automatically.
- If the app fails to build, check the Cloud logs from the app's **Manage app** panel.
