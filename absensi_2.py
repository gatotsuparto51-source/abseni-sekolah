import network
import socket
import time

# === 1️⃣ Buat WiFi Access Point (agar HP bisa tersambung langsung) ===
ap = network.WLAN(network.AP_IF)
ap.active(True)
ap.config(essid="ABSENSI_SMANIS", password="12345678")

while not ap.active():
    pass

print("Access Point aktif")
print(ap.ifconfig())

# === 2️⃣ Simpan data absensi ===
absensi = []

# === 3️⃣ Fungsi halaman web ===
def halaman_web():
    daftar = "".join([f"<li>{n} - {w}</li>" for n, w in absensi])
    html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Absensi Siswa</title>
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <style>
                body {{font-family: Arial; text-align:center; background:#eef;}}
                button {{font-size:24px; padding:15px; margin:10px; border-radius:10px;}}
                input {{font-size:20px; padding:8px;}}
                .data {{margin-top:20px;}}
                ul {{text-align:left; display:inline-block;}}
            </style>
        </head>
        <body>
            <h2>📘 ABSENSI SISWA</h2>
            <form action="/absen" method="get">
                <input type="text" name="nama" placeholder="Nama Siswa" required>
                <button type="submit">Absen Masuk</button>
            </form>
            <br>
            <form action="/hapus" method="get">
                <button type="submit" style="background:red;color:white;">Hapus Semua Data</button>
            </form>
            <div class="data">
                <h3>📋 Data Absensi:</h3>
                <ul>{daftar}</ul>
            </div>
        </body>
        </html>
    """
    return html

# === 4️⃣ Web server ===
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # cegah error alamat
s.bind(('0.0.0.0', 80))
s.listen(5)

print("Web server siap diakses lewat HP")

while True:
    conn, addr = s.accept()
    print("Koneksi dari", addr)
    request = conn.recv(1024).decode("utf-8")

    if "GET /absen?" in request:
        try:
            nama = request.split("nama=")[1].split(" ")[0]
            nama = nama.replace("+", " ").strip()
            waktu = time.localtime()
            waktu_str = "{:02d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(
                waktu[0] % 100, waktu[1], waktu[2], waktu[3], waktu[4], waktu[5]
            )
            absensi.append((nama, waktu_str))
            print("Absen:", nama, waktu_str)
        except Exception as e:
            print("Error absen:", e)

    elif "GET /hapus" in request:
        absensi.clear()
        print("Semua data absensi dihapus")

    response = halaman_web()
    conn.send("HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n")
    conn.sendall(response)
    conn.close()
