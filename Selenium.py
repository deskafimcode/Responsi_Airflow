from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json
from datetime import datetime

# 1. Inisialisasi Driver
driver = webdriver.Chrome() 
page = 1
counter = 1

# 2. Akses Target
driver.get(f"https://www.wired.com/category/security/?page={page}")

# 3. Logika Pengambilan Data (Looping sampai 50)
data_artikel = []
target_data = 50

# Tunggu sampai elemen artikel muncul (Handling Wait) 
wait = WebDriverWait(driver, 15)

while len(data_artikel) < target_data:
    # Ambil semua elemen kartu artikel
    # Selector ini menargetkan komponen summary yang umum di Wired
    items = driver.find_elements(By.CSS_SELECTOR, 'div[class*="SummaryItemContent"]')

    for item in items:
        if len(data_artikel) >= target_data:
            break
            
        try:
            # Ekstrak detail sesuai instruksi [cite: 25, 26, 27, 28]
            title = item.find_element(By.TAG_NAME, "h3").text
            url = item.find_element(By.TAG_NAME, "a").get_attribute("href")
            
            # Author biasanya ada di span khusus, kita ambil raw dulu ("By...") [cite: 28]
            try:
                author = item.find_element(By.CSS_SELECTOR, 'span[class*="byline"]').text
            except:
                author = "Anonymous"

            # Deskripsi (jika ada) [cite: 27]
            try:
                description = item.find_element(By.TAG_NAME, "p").text
            except:
                description = ""

            # Cek duplikat berdasarkan URL
            if not any(d['url'] == url for d in data_artikel):
                data_artikel.append({
                    "title": title,
                    "url": url,
                    "description": description,
                    "author": str(f"By {author}"),
                    "scraped_at": datetime.now().isoformat(), # Format ISO untuk DB [cite: 29]
                    "source": "Wired.com"
                })
                print(f"{counter}. Mengambil Artikel : {title},{data_artikel[len(data_artikel)-1]["author"]}")
                counter += 1
        except:
            continue

    # Scroll ke bawah agar artikel baru muncul (Lazy Loading)
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    page +=1
    driver.get(f"https://www.wired.com/category/security/?page={page}")
    driver.refresh()
    import time
    time.sleep(2) # Beri waktu render sebentar

print(f"Berhasil mengambil {len(data_artikel)} data!")
# [Gunakan Selector CSS atau XPath untuk mengambil elemen judul, link, dll]

# 4. Simpan ke JSON
hasil_akhir = {
    "session_id": f"wired_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
    "articles": data_artikel
}

with open('hasil_scrape.json', 'w') as f:
    json.dump(hasil_akhir, f, indent=4)