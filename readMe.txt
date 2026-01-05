condaPrompt 실행 후 activate 가상환경 setting
cd /d C:\Users\ignit\Desktop\web_Ver.1.1 (path)

pyinstaller --noconsole --onefile --add-data "craw_UI.ui;." main.py    (need to pyinstaller downlaod)
dist에 exe 파일 생성 / api_token 반드시 필요 (Same folder)