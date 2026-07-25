# IP Log Analyzer

A Python-based, interactive web dashboard for analyzing standard Apache/Nginx web server access logs. It automatically extracts IP addresses, geolocates them, and provides insightful metrics and visualizations.

## Features
- **Upload Log Files**: Drag and drop standard access logs.
- **Log Parsing**: Extracts IPs, timestamps, methods, endpoints, status codes, and user agents.
- **Geolocation**: Resolves IP addresses to geographical coordinates, country, and city using a free public API.
- **Visualizations**: Interactive maps and charts (Top IPs, Top Endpoints, Status Codes).
- **Data Export**: Filter and download the parsed log data as a CSV file.

## Setup Instructions

### 1. Open in VS Code
Open your terminal or command prompt and navigate to this folder, then open VS Code:
```bash
cd ip-log-analyzer
code .
```

### 2. Create a Virtual Environment (Recommended)
Inside VS Code, open the integrated terminal (`Ctrl` + `` ` ``) and run:
```bash
python -m venv venv
```
Activate the virtual environment:
- On Windows:
  ```bash
  .\venv\Scripts\activate
  ```
- On macOS/Linux:
  ```bash
  source venv/bin/activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
Run the Streamlit dashboard:
```bash
python -m streamlit run app.py
```
This will automatically open your web browser to `http://localhost:8501`. You can test it by uploading the provided `sample_access.log` file.

---

## Uploading to GitHub

To push this project to your GitHub account, run the following commands in your terminal:

```bash
# Initialize an empty git repository
git init

# Add all files (the .gitignore ensures venv/ and pycache are ignored)
git add .

# Create your first commit
git commit -m "Initial commit: IP Log Analyzer"

# Note: Create a new empty repository on GitHub first!
# Then run the commands below (replace the URL with your actual repository URL)

git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY_NAME.git
git push -u origin main
```
