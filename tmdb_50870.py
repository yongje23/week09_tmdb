import os
import threading
import requests
import tkinter as tk

# 讀取環境變數 TMDB_API_KEY，沒有設定則為空字串
api_key = os.getenv('TMDB_API_KEY', '')

root = tk.Tk()
root.title ('The Movie DataBase')
root.geometry ('500x500')

label_movie = tk.Label(root, text='Movie ID (TMDB)')
label_movie.pack(pady=(15,5))
entry_movie = tk.Entry(root, width = 25)
entry_movie.pack()

show_variable = tk.StringVar()
show_area = tk.Label(root, 
     textvariable = show_variable,
     font = ('Helvetica', 12),
     bg = 'lightyellow',
     wraplength = 380,
     justify = 'left')
show_area.pack(pady=20, padx=10, fill='both', expand=True)

def print_movie():
    movie_id = entry_movie.get()
    print('Movie ID =', movie_id)
    print('-' * 30)

button_print = tk.Button(root, text='Print', command=print_movie)
button_print.pack(pady=15)

def _fetch_revenue(job_movie_id):
    """工作執行緒：呼叫 TMDb API 並回傳要顯示的字串。"""
    url = f'https://api.themoviedb.org/3/movie/{job_movie_id}?api_key={api_key}'
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        return f'網路或 API 錯誤：{e}'

    try:
        data = resp.json()
    except ValueError:
        return 'API 回傳非 JSON 格式'

    # 取必要欄位並格式化
    title = data.get('title') or '未知標題'
    release_date = data.get('release_date') or ''
    year = release_date.split('-')[0] if release_date else ''
    revenue_value = data.get('revenue')

    if revenue_value is None:
        revenue_str = '票房資料無法取得'
    else:
        try:
            revenue_str = f'${int(revenue_value):,}'
        except Exception:
            revenue_str = str(revenue_value)

    return f"{title} {f'({year})' if year else ''}\nRevenue: {revenue_str}"


def print_revenue():
    """在主執行緒中檢查輸入與 API key，然後啟動背景執行緒去查詢。"""
    movie_id = entry_movie.get().strip()
    if not movie_id:
        show_variable.set('請輸入電影 ID')
        return

    if not api_key:
        show_variable.set('未設定 TMDB API key，請設定環境變數 TMDB_API_KEY')
        return

    # 在背景執行緒中呼叫 API
    def worker(mid):
        try:
            # disable 按鈕避免重複按下
            button_revenue.config(state='disabled')
            show_variable.set('查詢中...')
            result = _fetch_revenue(mid)
            show_variable.set(result)
        finally:
            button_revenue.config(state='normal')

    threading.Thread(target=worker, args=(movie_id,), daemon=True).start()


button_revenue = tk.Button(root, text='Revenue', command=print_revenue)
button_revenue.pack(pady=15)

root.mainloop()
