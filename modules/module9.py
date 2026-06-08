import webbrowser
from pathlib import Path

pdf = Path("datas/powerbi_dashboard/logistics powerbi dashboard.pdf").resolve()

webbrowser.open(pdf.as_uri())